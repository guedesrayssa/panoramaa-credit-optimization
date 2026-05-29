import asyncpg
from fastapi import HTTPException, status

from ..repositories.result_repository import ResultRepository


class ResultService:
    def __init__(self, connection: asyncpg.Connection):
        self.repository = ResultRepository(connection)

    async def list_results(
        self,
        execucao_id: int,
        usuario_id: int,
        limit: int,
        offset: int,
        aprovado: bool | None = None,
    ) -> list[dict]:
        return await self.repository.list_for_execution(execucao_id, usuario_id, limit, offset, aprovado)

    async def get_client_result(self, execucao_id: int, usuario_id: int, cliente_id: str) -> dict:
        result = await self.repository.get_client(execucao_id, usuario_id, cliente_id)
        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resultado não encontrado.")
        return result

    async def latest_results(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        return await self.repository.latest_for_user(usuario_id, limit, offset)
