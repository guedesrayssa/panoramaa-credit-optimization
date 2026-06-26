"""Router de verificação de saúde (health check) da aplicação.

Este módulo expõe o endpoint GET /health, usado por orquestradores e
load balancers para verificar se o serviço está no ar.
"""

from fastapi import APIRouter

from apps.backend.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    """Retorna o status de saúde da aplicação.

    Endpoint leve que não consulta dependências externas; sinaliza apenas que
    o processo da API está respondendo.

    Returns:
        HealthResponse: Objeto com status 'ok'.
    """
    return HealthResponse(status="ok")
