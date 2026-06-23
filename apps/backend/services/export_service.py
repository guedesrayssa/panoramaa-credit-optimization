"""Módulo de serviço de exportação de resultados.

Este módulo é responsável por:
- Exportar os resultados de uma execução para o formato CSV
- Exportar os resultados de uma execução para o formato XLSX (Excel)
- Sinalizar ausência de resultados com erros HTTP 404 apropriados

Exemplo de uso:
    >>> service = ExportService(connection)
    >>> csv_text = await service.to_csv(execucao_id=1, usuario_id=1)
"""

import csv
from io import BytesIO, StringIO

import asyncpg
from fastapi import HTTPException, status

from ..repositories.result_repository import ResultRepository


class ExportService:
    """Coordena a exportação de resultados de execuções em arquivos.

    Esta classe é responsável por recuperar as linhas de resultado do
    repositório e serializá-las em formatos tabulares (CSV e XLSX) para
    download pelo usuário.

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

    async def to_csv(self, execucao_id: int, usuario_id: int, approved_only: bool = False) -> str:
        """Exporta os resultados de uma execução em texto CSV.

        Recupera as linhas de resultado e as serializa usando as chaves do
        primeiro registro como cabeçalho das colunas.

        Args:
            execucao_id (int): ID da execução a exportar.
            usuario_id (int): ID do usuário dono da execução.
            approved_only (bool, optional): Se True, exporta apenas clientes
                aprovados. Defaults to False.

        Returns:
            str: Conteúdo CSV completo (com cabeçalho) como string.

        Raises:
            HTTPException: 404 se a execução não possuir resultados.
        """
        rows = await self.repository.export_rows(execucao_id, usuario_id, approved_only)
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resultados não encontrados.")
        buffer = StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
        return buffer.getvalue()

    async def to_xlsx(self, execucao_id: int, usuario_id: int) -> bytes:
        """Exporta os resultados de uma execução em planilha XLSX.

        Recupera as linhas de resultado e monta uma planilha Excel com uma
        aba 'resultados', usando as chaves do primeiro registro como
        cabeçalho. A importação de openpyxl é feita localmente para evitar
        custo de import quando a exportação XLSX não é utilizada.

        Args:
            execucao_id (int): ID da execução a exportar.
            usuario_id (int): ID do usuário dono da execução.

        Returns:
            bytes: Conteúdo binário do arquivo XLSX.

        Raises:
            HTTPException: 404 se a execução não possuir resultados.
        """
        from openpyxl import Workbook

        rows = await self.repository.export_rows(execucao_id, usuario_id)
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resultados não encontrados.")

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "resultados"
        headers = list(rows[0].keys())
        worksheet.append(headers)
        for row in rows:
            worksheet.append([row.get(header) for header in headers])

        binary = BytesIO()
        workbook.save(binary)
        return binary.getvalue()
