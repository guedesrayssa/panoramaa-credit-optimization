"""Router de exportação de resultados de execuções.

Este módulo é responsável por:
- Exportar os resultados de uma execução em CSV (GET .../export/csv)
- Exportar os resultados de uma execução em XLSX (GET .../export/xlsx)
- Exportar apenas os resultados aprovados em CSV (GET .../export/approved/csv)

A geração dos arquivos é delegada ao ExportService e os endpoints respondem
com cabeçalhos Content-Disposition para download direto. Todos os endpoints
são escopados ao usuário autenticado.
"""

import asyncpg
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from ..core.database import get_connection
from ..dependencies.auth import get_current_user
from ..services.export_service import ExportService

router = APIRouter(prefix="/executions/{execution_id}/export", tags=["exports"])


@router.get("/csv")
async def export_csv(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> Response:
    """Exporta os resultados de uma execução em formato CSV.

    Args:
        execution_id (int): ID da execução cujos resultados serão exportados.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        Response: Resposta com conteúdo CSV (text/csv) e cabeçalho
            Content-Disposition para download como anexo.
    """
    csv_content = await ExportService(connection).to_csv(execution_id, current_user["usuario_id"])
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="execucao_{execution_id}_resultados.csv"'},
    )


@router.get("/xlsx")
async def export_xlsx(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> Response:
    """Exporta os resultados de uma execução em formato XLSX (Excel).

    Args:
        execution_id (int): ID da execução cujos resultados serão exportados.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        Response: Resposta com conteúdo XLSX (planilha OpenXML) e cabeçalho
            Content-Disposition para download como anexo.
    """
    xlsx_content = await ExportService(connection).to_xlsx(execution_id, current_user["usuario_id"])
    return Response(
        content=xlsx_content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="execucao_{execution_id}_resultados.xlsx"'},
    )


@router.get("/approved/csv")
async def export_approved_csv(
    execution_id: int,
    current_user: dict = Depends(get_current_user),
    connection: asyncpg.Connection = Depends(get_connection),
) -> Response:
    """Exporta apenas os resultados aprovados de uma execução em CSV.

    Args:
        execution_id (int): ID da execução cujos resultados serão exportados.
        current_user (dict): Usuário autenticado dono da execução.
        connection (asyncpg.Connection): Conexão com o banco injetada via Depends.

    Returns:
        Response: Resposta com conteúdo CSV (text/csv) contendo apenas registros
            aprovados e cabeçalho Content-Disposition para download como anexo.
    """
    csv_content = await ExportService(connection).to_csv(execution_id, current_user["usuario_id"], approved_only=True)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="execucao_{execution_id}_aprovados.csv"'},
    )
