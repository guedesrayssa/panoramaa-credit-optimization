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
    req.usuario_id = current_user["usuario_id"]
    task_id = await enqueue_optimization(req, settings, db)
    return OptimizeEnqueueResponse(task_id=task_id)


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def task_status(
    task_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db_conn),
) -> TaskStatusResponse:
    return TaskStatusResponse(**(await get_task_status(task_id, db)))


@router.delete("/tasks/{task_id}", response_model=TaskRevokeResponse)
async def task_revoke(
    task_id: str,
    current_user: dict = Depends(get_current_user),
    terminate: bool = False,
    db=Depends(get_db_conn),
) -> TaskRevokeResponse:
    return TaskRevokeResponse(**(await revoke_task(task_id, db, terminate=terminate)))


@router.post("/queue/pause", response_model=QueueControlResponse)
def queue_pause(queue: str = "otimizacao") -> QueueControlResponse:
    return QueueControlResponse(**pause_queue(queue))


@router.post("/queue/resume", response_model=QueueControlResponse)
def queue_resume(queue: str = "otimizacao") -> QueueControlResponse:
    return QueueControlResponse(**resume_queue(queue))
