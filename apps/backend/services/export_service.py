import csv
from io import BytesIO, StringIO

import asyncpg
from fastapi import HTTPException, status

from ..repositories.result_repository import ResultRepository


class ExportService:
    def __init__(self, connection: asyncpg.Connection):
        self.repository = ResultRepository(connection)

    async def to_csv(self, execucao_id: int, usuario_id: int, approved_only: bool = False) -> str:
        rows = await self.repository.export_rows(execucao_id, usuario_id, approved_only)
        if not rows:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resultados não encontrados.")
        buffer = StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
        return buffer.getvalue()

    async def to_xlsx(self, execucao_id: int, usuario_id: int) -> bytes:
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
