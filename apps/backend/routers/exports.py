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
    csv_content = await ExportService(connection).to_csv(execution_id, current_user["usuario_id"], approved_only=True)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="execucao_{execution_id}_aprovados.csv"'},
    )
