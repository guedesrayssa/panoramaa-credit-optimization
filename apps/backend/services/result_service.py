"""Módulo de serviço de resultados de execuções.

Este módulo é responsável por:
- Listar os resultados por cliente de uma execução com paginação e filtros
- Recuperar o resultado individual de um cliente em uma execução
- Listar os resultados mais recentes de um usuário
- Sinalizar ausência de dados com erros HTTP 404 apropriados

Exemplo de uso:
    >>> service = ResultService(connection)
    >>> resultados = await service.list_results(execucao_id=1, usuario_id=1, limit=50, offset=0)
"""

import asyncpg
from fastapi import HTTPException, status

from ..repositories.result_repository import ResultRepository


class ResultService:
    """Coordena a leitura dos resultados por cliente de execuções.

    Esta classe é responsável por consultar o repositório de resultados,
    aplicar filtros de paginação/aprovação e traduzir a ausência de dados
    em erros HTTP adequados para a camada de rotas.

    Attributes:
        repository (ResultRepository): Repositório de acesso aos resultados,
            vinculado à conexão de banco injetada.
    """

    def __init__(self, connection: asyncpg.Connection):
        """Inicializa o serviço com uma conexão de banco de dados.

        Cria o repositório de resultados a partir da conexão fornecida.

        Args:
            connection (asyncpg.Connection): Conexão ativa com o banco de
                dados PostgreSQL.
        """
        self.repository = ResultRepository(connection)

    async def list_results(
        self,
        execucao_id: int,
        usuario_id: int,
        limit: int,
        offset: int,
        aprovado: bool | None = None,
    ) -> list[dict]:
        """Lista os resultados por cliente de uma execução com paginação.

        Args:
            execucao_id (int): ID da execução consultada.
            usuario_id (int): ID do usuário dono da execução.
            limit (int): Número máximo de registros a retornar.
            offset (int): Deslocamento inicial para paginação.
            aprovado (bool | None, optional): Filtra por status de aprovação.
                Quando None, não aplica filtro. Defaults to None.

        Returns:
            list[dict]: Lista de resultados por cliente; vazia se não houver
            registros que atendam aos critérios.
        """
        return await self.repository.list_for_execution(execucao_id, usuario_id, limit, offset, aprovado)

    async def get_client_result(self, execucao_id: int, usuario_id: int, cliente_id: str) -> dict:
        """Recupera o resultado de um cliente específico em uma execução.

        Garante que a execução pertença ao usuário informado antes de
        retornar o resultado individual.

        Args:
            execucao_id (int): ID da execução consultada.
            usuario_id (int): ID do usuário dono da execução.
            cliente_id (str): Identificador do cliente dentro da execução.

        Returns:
            dict: Resultado do cliente solicitado.

        Raises:
            HTTPException: 404 se o resultado não existir ou a execução não
                pertencer ao usuário.
        """
        result = await self.repository.get_client(execucao_id, usuario_id, cliente_id)
        if not result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resultado não encontrado.")
        return result

    async def latest_results(self, usuario_id: int, limit: int, offset: int) -> list[dict]:
        """Lista os resultados mais recentes de um usuário com paginação.

        Args:
            usuario_id (int): ID do usuário dono dos resultados.
            limit (int): Número máximo de registros a retornar.
            offset (int): Deslocamento inicial para paginação.

        Returns:
            list[dict]: Lista de resultados mais recentes; vazia se não houver
            registros.
        """
        return await self.repository.latest_for_user(usuario_id, limit, offset)
