"""Router de otimização e controle de tarefas/fila.

Este módulo é responsável por:
- Expor os parâmetros padrão de otimização (GET /optimize/defaults)
- Enfileirar requisições de otimização (POST /optimize)
- Consultar e revogar tarefas Celery (GET/DELETE /optimize/tasks/{task_id})
- Pausar e retomar a fila de otimização
  (POST /optimize/queue/pause e /queue/resume)

A lógica de enfileiramento e controle é delegada ao módulo services.optimizer.
"""

from fastapi import APIRouter, Depends

from apps.backend.core.config import Settings, get_settings
from apps.backend.core.db import get_db_conn
from apps.backend.dependencies.auth import get_current_user
from apps.backend.schemas.optimize import (
    OptimizeDefaults,
    OptimizeEnqueueResponse,
    OptimizeRequest,
    QueueControlResponse,
    TaskRevokeResponse,
    TaskStatusResponse,
)
from apps.backend.services.optimizer import (
    enqueue_optimization,
    get_task_status,
    pause_queue,
    resume_queue,
    revoke_task,
)

router = APIRouter(prefix="/optimize", tags=["optimize"])


@router.get("/defaults", response_model=OptimizeDefaults)
def defaults(settings: Settings = Depends(get_settings)) -> OptimizeDefaults:
    """Retorna os parâmetros padrão de otimização configurados na aplicação.

    Args:
        settings (Settings): Configurações da aplicação injetadas via Depends.

    Returns:
        OptimizeDefaults: Valores padrão (r, u, lgd, T, l_min, l_max, pd_ref,
            pd_fin_ref) usados como ponto de partida para uma otimização.
    """
    return OptimizeDefaults(
        r=settings.r,
        u=settings.u,
        lgd=settings.lgd,
        T=settings.T,
        l_min=settings.l_min,
        l_max=settings.l_max,
        pd_ref=settings.pd_ref,
        pd_fin_ref=settings.pd_fin_ref,
    )


@router.post("", response_model=OptimizeEnqueueResponse, status_code=202)
async def optimize(
    req: OptimizeRequest,
    current_user: dict = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
    db=Depends(get_db_conn),
) -> OptimizeEnqueueResponse:
    """Enfileira uma requisição de otimização para o usuário autenticado.

    Associa a requisição ao usuário autenticado e delega o enfileiramento ao
    serviço optimizer, que cria a tarefa Celery correspondente.

    Args:
        req (OptimizeRequest): Parâmetros da otimização; usuario_id é sobrescrito.
        current_user (dict): Usuário autenticado dono da requisição.
        settings (Settings): Configurações da aplicação injetadas via Depends.
        db: Conexão com o banco injetada via Depends.

    Returns:
        OptimizeEnqueueResponse: Resposta contendo o task_id da tarefa enfileirada.
    """
    req.usuario_id = current_user["usuario_id"]
    task_id = await enqueue_optimization(req, settings, db)
    return OptimizeEnqueueResponse(task_id=task_id)


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def task_status(
    task_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db_conn),
) -> TaskStatusResponse:
    """Consulta o status de uma tarefa de otimização pelo seu ID.

    Args:
        task_id (str): Identificador da tarefa Celery.
        current_user (dict): Usuário autenticado.
        db: Conexão com o banco injetada via Depends.

    Returns:
        TaskStatusResponse: Status atual da tarefa e informações associadas.
    """
    return TaskStatusResponse(**(await get_task_status(task_id, db)))


@router.delete("/tasks/{task_id}", response_model=TaskRevokeResponse)
async def task_revoke(
    task_id: str,
    current_user: dict = Depends(get_current_user),
    terminate: bool = False,
    db=Depends(get_db_conn),
) -> TaskRevokeResponse:
    """Revoga (cancela) uma tarefa de otimização pelo seu ID.

    Args:
        task_id (str): Identificador da tarefa Celery a revogar.
        current_user (dict): Usuário autenticado.
        terminate (bool, optional): Se True, encerra o worker que executa a
            tarefa em vez de apenas removê-la da fila. Defaults to False.
        db: Conexão com o banco injetada via Depends.

    Returns:
        TaskRevokeResponse: Resultado da operação de revogação.
    """
    return TaskRevokeResponse(**(await revoke_task(task_id, db, terminate=terminate)))


@router.post("/queue/pause", response_model=QueueControlResponse)
def queue_pause(queue: str = "otimizacao") -> QueueControlResponse:
    """Pausa o consumo de uma fila de otimização.

    Args:
        queue (str, optional): Nome da fila a pausar. Defaults to 'otimizacao'.

    Returns:
        QueueControlResponse: Estado resultante da fila após a pausa.
    """
    return QueueControlResponse(**pause_queue(queue))


@router.post("/queue/resume", response_model=QueueControlResponse)
def queue_resume(queue: str = "otimizacao") -> QueueControlResponse:
    """Retoma o consumo de uma fila de otimização previamente pausada.

    Args:
        queue (str, optional): Nome da fila a retomar. Defaults to 'otimizacao'.

    Returns:
        QueueControlResponse: Estado resultante da fila após a retomada.
    """
    return QueueControlResponse(**resume_queue(queue))
