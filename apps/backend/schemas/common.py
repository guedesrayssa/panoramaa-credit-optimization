"""Módulo de schemas Pydantic comuns e reutilizáveis.

Este módulo é responsável por:
- Definir parâmetros de paginação compartilhados entre endpoints de listagem
- Padronizar respostas simples de mensagem (request/response genéricos)

Os modelos aqui definidos são reutilizados por diversos recursos da API que
precisam de paginação ou de uma resposta textual simples.
"""

from pydantic import BaseModel, Field


class PaginationParams(BaseModel):
    """Parâmetros de paginação para endpoints de listagem.

    Modelo de request usado para controlar o tamanho da página e o
    deslocamento em consultas paginadas.

    Attributes:
        limit (int): Quantidade máxima de itens por página (entre 1 e 1000).
            Padrão é 100.
        offset (int): Deslocamento inicial dos resultados (>= 0). Padrão é 0.
    """

    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class MessageResponse(BaseModel):
    """Resposta genérica contendo uma mensagem textual.

    Modelo de response usado por endpoints que retornam apenas uma
    confirmação ou mensagem informativa simples.

    Attributes:
        message (str): Mensagem descritiva retornada ao cliente.
    """

    message: str
