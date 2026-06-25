import json
import tempfile

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status

from apps.backend.core.config import Settings, get_settings
from apps.backend.dependencies.auth import get_current_user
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
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    pool = _get_pool(request)

    if payload.dataset == "mock":
        payload.usuario_id = current_user["usuario_id"]
        execucao = await _run_mock(payload, pool)
        return RunStatusResponse(
            execucao_id=execucao["execucao_id"],
            status=execucao["status"],
        )

    if payload.dataset == "file":
        payload.usuario_id = current_user["usuario_id"]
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
    return await service.create_and_run(exec_payload, solver=payload.solver)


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


@router.post("/upload", response_model=RunStatusResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_run(
    request: Request,
    file: UploadFile = File(...),
    parametros: str = Form(default="{}"),
    base_origem: str = Form(default=""),
    solver: str = Form(default="bounded_simplex"),
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    pool = _get_pool(request)

    if solver not in ("bounded_simplex", "or_tools"):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="solver invalido.")

    try:
        params = json.loads(parametros)
    except json.JSONDecodeError:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="parametros deve ser JSON válido.")

    import uuid
    from apps.backend.core.storage import create_s3_client

    fmt = "csv" if (file.filename or "").lower().endswith(".csv") else "parquet"
    file_id = str(uuid.uuid4())
    bucket = settings.storage_bucket or "uploads"
    key = f"uploads/{file_id}.{fmt}"
    content = await file.read()

    # Persiste a base enviada no object storage (MinIO) para que ela continue
    # disponivel a re-execucoes — em especial a comparacao bounded_simplex x
    # or_tools, que precisa rodar os DOIS solvers na MESMA base (e nao em mock).
    create_s3_client(settings).put_object(Bucket=bucket, Key=key, Body=content)

    source = {"file_bucket": bucket, "file_key": key, "file_format": fmt}
    return await _run_persisted_source(
        current_user["usuario_id"], params, source,
        base_origem or file.filename or "upload", pool, solver=solver,
    )


async def _run_persisted_source(usuario_id: int, params: dict, source: dict, base_origem: str, pool, solver: str = "bounded_simplex") -> RunStatusResponse:
    """Cria a execucao a partir de uma base ja persistida no storage e enfileira
    o run. Guarda a fonte (bucket/key/format) em ``parametros._source`` para que
    re-execucoes (ex.: a comparacao) rodem na MESMA base, sem cair em mock."""
    from apps.backend.repositories.execution_repository import ExecutionRepository
    from apps.backend.repositories.user_repository import UserRepository

    parametros = {**params, "_source": source}

    async with pool.acquire() as conn:
        async with conn.transaction():
            if not await UserRepository(conn).get(usuario_id):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario nao encontrado.")
            repo = ExecutionRepository(conn)
            if await repo.has_active_for_user(usuario_id):
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Usuario ja possui execucao ativa.")
            execution = await repo.create_enqueued(usuario_id, parametros, base_origem, None, solver=solver)

    task_payload = {
        "execucao_id": execution["execucao_id"],
        "dataset": "file",
        "solver": solver,
        "file_bucket": source["file_bucket"],
        "file_key": source["file_key"],
        "file_format": source["file_format"],
        "params": params,
    }
    result = celery_app.send_task("algoritmo.run_optimization", args=[task_payload], queue="otimizacao")

    async with pool.acquire() as conn:
        await ExecutionRepository(conn).update_task_id(execution["execucao_id"], result.id)

    return RunStatusResponse(execucao_id=execution["execucao_id"], status="em_fila")


@router.post("/confirm", response_model=RunStatusResponse)
async def confirm_run(
    payload: RunConfirmRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    pool = _get_pool(request)
    payload.usuario_id = current_user["usuario_id"]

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
