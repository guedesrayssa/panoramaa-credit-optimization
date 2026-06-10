from fastapi import APIRouter, Depends, HTTPException, Request, status

from apps.backend.core.config import Settings, get_settings
from apps.backend.repositories.uploads_repository import UploadsRepository
from apps.backend.schemas.run import RunConfirmRequest, RunStartRequest, RunStatusResponse
from apps.backend.services.execution_service import ExecutionService
from apps.backend.services.uploads_service import UploadsService
from apps.algoritmo.worker import celery_app

router = APIRouter(prefix="/run", tags=["run"])


def _get_pool(request: Request):
    pool = getattr(request.app.state, "db_pool", None)
    if pool is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Banco nao configurado.",
        )
    return pool


@router.post("", response_model=RunStatusResponse, status_code=status.HTTP_201_CREATED)
async def start_run(
    payload: RunStartRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
):
    """
    Endpoint composto que unifica upload + execucao em um fluxo unico.

    **dataset = "mock"** (1 chamada):
        Cria a execucao, enfileira no Celery e retorna execucao_id.

    **dataset = "file"** (2 chamadas + upload):
        1. POST /api/v1/run → retorna presigned_url + run_id (= file_id)
        2. Upload do arquivo para a presigned_url
        3. POST /api/v1/run/confirm com run_id + parametros
    """
    pool = _get_pool(request)

    if payload.dataset == "mock":
        execucao = await _run_mock(payload, pool)
        return RunStatusResponse(
            execucao_id=execucao["execucao_id"],
            status=execucao["status"],
        )

    if payload.dataset == "file":
        return await _start_file_run(payload, settings, pool)

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="dataset deve ser 'mock' ou 'file'.")


async def _run_mock(payload: RunStartRequest, pool) -> dict:
    from apps.backend.schemas.executions import ExecutionCreate

    exec_payload = ExecutionCreate(
        usuario_id=payload.usuario_id,
        parametros=payload.parametros,
        base_origem=payload.base_origem or "mock",
        base_hash=payload.base_hash,
    )
    service = ExecutionService(pool)
    return await service.create_and_run(exec_payload)


async def _start_file_run(payload: RunStartRequest, settings: Settings, pool) -> RunStatusResponse:
    from apps.backend.repositories.execution_repository import ExecutionRepository
    from apps.backend.repositories.user_repository import UserRepository

    async with pool.acquire() as conn:
        user_repo = UserRepository(conn)
        if not await user_repo.get(payload.usuario_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario nao encontrado.")

        upload_service = UploadsService(settings, UploadsRepository(conn))
        result = await upload_service.create_presign(
            usuario_id=payload.usuario_id,
            file_name=payload.file_name or "upload.bin",
            content_type=payload.content_type or "application/octet-stream",
            size_bytes=payload.size_bytes or 0,
        )

    return RunStatusResponse(
        run_id=result["file_id"],
        status="awaiting_upload",
        presigned_url=result["upload_url"],
        storage_bucket=result["storage_bucket"],
        storage_key=result["storage_key"],
        expires_in=result["expires_in"],
    )


@router.post("/confirm", response_model=RunStatusResponse)
async def confirm_run(
    payload: RunConfirmRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
):
    """
    Confirma o upload, valida o arquivo e dispara a execucao.

    Chamado apos o cliente fazer upload do arquivo para a presigned_url
    obtida em POST /api/v1/run (dataset=file).
    """
    pool = _get_pool(request)

    async with pool.acquire() as conn:
        upload_service = UploadsService(settings, UploadsRepository(conn))
        upload = await upload_service.confirm_and_validate(payload.usuario_id, payload.run_id)

    execucao = await _create_execution_from_upload(payload, upload, pool)

    return RunStatusResponse(
        run_id=payload.run_id,
        execucao_id=execucao["execucao_id"],
        status=execucao["status"],
    )


async def _create_execution_from_upload(payload: RunConfirmRequest, upload: dict, pool) -> dict:
    from apps.backend.repositories.execution_repository import ExecutionRepository
    from apps.backend.repositories.user_repository import UserRepository

    params = payload.parametros.get("params", payload.parametros)

    async with pool.acquire() as conn:
        async with conn.transaction():
            users = UserRepository(conn)
            if not await users.get(payload.usuario_id):
                raise HTTPException(status_code=404, detail="Usuario nao encontrado.")

            executions_repo = ExecutionRepository(conn)
            if await executions_repo.has_active_for_user(payload.usuario_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Usuario ja possui execucao ativa.",
                )

            base_params = {"dataset": "file", **payload.parametros}
            if "params" not in payload.parametros:
                base_params["params"] = {}

            execution = await executions_repo.create_enqueued(
                payload.usuario_id,
                base_params,
                base_origem=payload.base_origem or upload.get("original_filename"),
                base_hash=payload.base_hash,
            )

    task_payload = {
        "execucao_id": execution["execucao_id"],
        "dataset": "file",
        "file_bucket": upload["storage_bucket"],
        "file_key": upload["storage_key"],
        "file_format": upload["file_format"],
        "params": params,
    }

    result = celery_app.send_task(
        "algoritmo.run_optimization",
        args=[task_payload],
        queue="otimizacao",
    )
    task_id = result.id

    async with pool.acquire() as conn:
        await ExecutionRepository(conn).update_task_id(execution["execucao_id"], task_id)

    return {"execucao_id": execution["execucao_id"], "task_id": task_id, "status": "em_fila"}
