import asyncpg
from fastapi import HTTPException, status

from ..repositories.dashboard_repository import DashboardRepository


class DashboardService:
    def __init__(self, connection: asyncpg.Connection):
        self.repository = DashboardRepository(connection)

    async def list_dashboard(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        return await self.repository.list_by_user(usuario_id, limit, offset)

    async def latest_dashboard(self, usuario_id: int) -> dict:
        dashboard = await self.repository.latest_by_user(usuario_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard não encontrado.")
        return dashboard

    async def get_execution_dashboard(self, execucao_id: int, usuario_id: int) -> dict:
        dashboard = await self.repository.get_execution(execucao_id, usuario_id)
        if not dashboard:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard não encontrado.")
        return dashboard
