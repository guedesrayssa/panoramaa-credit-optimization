from fastapi import APIRouter, Depends, HTTPException, Request, status

from apps.backend.core.database import get_connection
from apps.backend.repositories.comparison_repository import (
    consolidate_comparacao,
    get_comparacao,
    insert_comparacao,
)
from apps.backend.repositories.execution_repository import ExecutionRepository
from apps.backend.repositories.user_repository import UserRepository
from apps.backend.schemas.comparisons import ComparacaoCreate, ComparacaoResponse
from apps.backend.schemas.executions import ExecutionCreate
from apps.algoritmo.worker import celery_app

router = APIRouter()


@router.post("", status_code=status.HTTP_202_ACCEPTED, response_model=ComparacaoResponse)
async def criar_comparacao(
    data: ComparacaoCreate,
    request: Request,
):
    """
    Cria duas execucoes (bounded_simplex e or_tools) em uma transacao,
    enfileira ambas no Celery e retorna comparacao_id para polling.
    """
    pool = getattr(request.app.state, "db_pool", None)
    if pool is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Banco nao configurado.")

    exec_payload = ExecutionCreate(
        usuario_id=data.usuario_id,
        parametros=data.parametros,
        base_origem=data.base_origem,
        base_hash=data.base_hash,
    )

    # Criar ambas as execucoes em uma unica transacao (um unico check de usuario ativo)
    async with pool.acquire() as conn:
        async with conn.transaction():
            users = UserRepository(conn)
            if not await users.get(exec_payload.usuario_id):
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado.")

            executions = ExecutionRepository(conn)
            if await executions.has_active_for_user(exec_payload.usuario_id):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Usuário já possui execução em_fila ou em_execucao.",
                )

            exec_b = await executions.create_enqueued(
                exec_payload.usuario_id, exec_payload.parametros,
                exec_payload.base_origem, exec_payload.base_hash,
                solver="bounded_simplex",
            )
            exec_o = await executions.create_enqueued(
                exec_payload.usuario_id, exec_payload.parametros,
                exec_payload.base_origem, exec_payload.base_hash,
                solver="or_tools",
            )

            comparacao_id = await insert_comparacao(
                conn, exec_payload.usuario_id,
                exec_b["execucao_id"], exec_o["execucao_id"],
            )

    # Enfileirar tarefas no Celery (fora da transacao)
    task_payload_b = {
        "execucao_id": exec_b["execucao_id"],
        "solver": "bounded_simplex",
        "params": exec_payload.parametros,
        "dataset": "mock",
    }
    task_payload_o = {
        "execucao_id": exec_o["execucao_id"],
        "solver": "or_tools",
        "params": exec_payload.parametros,
        "dataset": "mock",
    }

    task_b = celery_app.send_task("algoritmo.run_optimization", args=[task_payload_b], queue="otimizacao")
    task_o = celery_app.send_task("algoritmo.run_optimization", args=[task_payload_o], queue="otimizacao")

    # Persistir task_ids
    async with pool.acquire() as conn:
        await ExecutionRepository(conn).update_task_id(exec_b["execucao_id"], task_b.id)
        await ExecutionRepository(conn).update_task_id(exec_o["execucao_id"], task_o.id)

    return {
        "comparacao_id": comparacao_id,
        "status":        "em_execucao",
        "bounded_simplex": {"execucao_id": exec_b["execucao_id"], "task_id": task_b.id, "status": "em_fila", "solver": "bounded_simplex"},
        "or_tools":        {"execucao_id": exec_o["execucao_id"], "task_id": task_o.id, "status": "em_fila", "solver": "or_tools"},
    }


@router.get("/{comparacao_id}", response_model=ComparacaoResponse)
async def status_comparacao(
    comparacao_id: int,
    usuario_id:    int,
    conn=Depends(get_connection),
):
    """
    Polling do status da comparacao.
    Consolida automaticamente quando ambos os solvers concluem.
    """
    row = await get_comparacao(conn, comparacao_id, usuario_id)
    if not row:
        raise HTTPException(status_code=404, detail="Comparacao nao encontrada.")

    both_done = (
        row["status_b"] == "concluida"
        and row["status_o"] == "concluida"
        and row["status"] == "em_execucao"
    )
    if both_done:
        delta_obj   = float((row["obj_o"] or 0) - (row["obj_b"] or 0))
        delta_tempo = int((row["tempo_o"] or 0) - (row["tempo_b"] or 0))
        await consolidate_comparacao(conn, comparacao_id, delta_obj, delta_tempo)
        row = await get_comparacao(conn, comparacao_id, usuario_id)

    return {
        "comparacao_id": row["comparacao_id"],
        "status":        row["status"],
        "bounded_simplex": {
            "execucao_id":       row["execucao_bounded_id"],
            "task_id":           row["task_b"] or "",
            "status":            row["status_b"],
            "solver":            "bounded_simplex",
            "valor_objetivo":    row["obj_b"],
            "tempo_execucao_ms": row["tempo_b"],
            "num_iteracoes":     row["iter_b"],
        },
        "or_tools": {
            "execucao_id":       row["execucao_ortools_id"],
            "task_id":           row["task_o"] or "",
            "status":            row["status_o"],
            "solver":            "or_tools",
            "valor_objetivo":    row["obj_o"],
            "tempo_execucao_ms": row["tempo_o"],
            "num_iteracoes":     row["iter_o"],
        },
        "delta_objetivo":  row["delta_objetivo"],
        "delta_tempo_ms":  row["delta_tempo_ms"],
    }
