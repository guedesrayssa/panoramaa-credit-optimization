"""Módulo de serviço de dashboards de execuções.

Este módulo é responsável por:
- Listar dashboards agregados de execuções de um usuário
- Recuperar o dashboard mais recente do usuário
- Recuperar o dashboard de uma execução específica
- Traduzir ausência de dados em erros HTTP 404 apropriados

Exemplo de uso:
    >>> service = DashboardService(connection)
    >>> dashboard = await service.latest_dashboard(usuario_id=1)
"""

import asyncpg
from fastapi import HTTPException, status

from ..repositories.dashboard_repository import DashboardRepository


class DashboardService:
    """Coordena a leitura de dashboards agregados de execuções.

    Esta classe é responsável por consultar o repositório de dashboards e
    aplicar regras de negócio mínimas, como sinalizar a ausência de dados
    com erros HTTP adequados para a camada de rotas.

    Attributes:
        repository (DashboardRepository): Repositório de acesso aos dados
            de dashboard, vinculado à conexão de banco injetada.
    """

    def __init__(self, connection: asyncpg.Connection):
        """Inicializa o serviço com uma conexão de banco de dados.

        Cria o repositório de dashboards a partir da conexão fornecida.

        Args:
            connection (asyncpg.Connection): Conexão ativa com o banco de
                dados PostgreSQL.
        """
        self.repository = DashboardRepository(connection)

    async def list_dashboard(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        """Lista os dashboards de execuções de um usuário com paginação.

        Args:
            usuario_id (int): ID do usuário dono das execuções.
            limit (int): Número máximo de registros a retornar.
            offset (int): Deslocamento inicial para paginação.

        Returns:
            list[dict]: Lista de dashboards do usuário; vazia se não houver
            execuções.
        """
        return await self.repository.list_by_user(usuario_id, limit, offset)

    async def latest_dashboard(self, usuario_id: int) -> dict:
        """Recupera o dashboard da execução mais recente do usuário.

        Args:
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict: Dashboard da execução mais recente.

        Raises:
            HTTPException: 404 se o usuário não possuir nenhum dashboard.
        """
        dashboard = await self.repository.latest_by_user(usuario_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard não encontrado.")
        return dashboard

    async def get_execution_dashboard(self, execucao_id: int, usuario_id: int) -> dict:
        """Recupera o dashboard de uma execução específica do usuário.

        Garante que a execução pertença ao usuário informado antes de
        retornar os dados agregados.

        Args:
            execucao_id (int): ID da execução consultada.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            dict: Dashboard da execução solicitada.

        Raises:
            HTTPException: 404 se a execução não existir ou não pertencer
                ao usuário.
        """
        dashboard = await self.repository.get_execution(execucao_id, usuario_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard não encontrado.")
        return dashboard
