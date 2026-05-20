from fastapi import APIRouter, Depends

from apps.backend.core.config import Settings, get_settings
from apps.backend.schemas.optimize import (
    OptimizeDefaults,
    OptimizeRequest,
    OptimizeResponse,
)
from apps.backend.services.optimizer import run_optimization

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


@router.post("", response_model=OptimizeResponse)
def optimize(
    req: OptimizeRequest,
    settings: Settings = Depends(get_settings),
) -> OptimizeResponse:
    return run_optimization(req, settings)
