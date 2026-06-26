"""Módulo de schemas Pydantic para verificação de saúde da API.

Este módulo é responsável por:
- Definir o modelo de resposta do endpoint de health check

O modelo aqui definido é usado como response do recurso de monitoramento
de disponibilidade do serviço.
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Resposta do endpoint de verificação de saúde do serviço.

    Modelo de response que indica o estado atual da aplicação para
    monitoramento e health checks.

    Attributes:
        status (str): Estado do serviço (ex.: 'ok').
    """

    status: str
