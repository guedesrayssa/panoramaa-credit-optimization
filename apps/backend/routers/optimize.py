from fastapi import APIRouter, Depends

from apps.backend.core.config import Settings, get_settings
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
def optimize(
    req: OptimizeRequest,
    settings: Settings = Depends(get_settings),
) -> OptimizeEnqueueResponse:
    task_id = enqueue_optimization(req, settings)
    return OptimizeEnqueueResponse(task_id=task_id)


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
def task_status(task_id: str) -> TaskStatusResponse:
    return TaskStatusResponse(**get_task_status(task_id))


@router.delete("/tasks/{task_id}", response_model=TaskRevokeResponse)
def task_revoke(task_id: str, terminate: bool = False) -> TaskRevokeResponse:
    return TaskRevokeResponse(**revoke_task(task_id, terminate=terminate))


@router.post("/queue/pause", response_model=QueueControlResponse)
def queue_pause(queue: str = "otimizacao") -> QueueControlResponse:
    return QueueControlResponse(**pause_queue(queue))


@router.post("/queue/resume", response_model=QueueControlResponse)
def queue_resume(queue: str = "otimizacao") -> QueueControlResponse:
    return QueueControlResponse(**resume_queue(queue))
