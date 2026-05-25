from typing import Literal

from pydantic import BaseModel


class ExportInfo(BaseModel):
    execucao_id: int
    formato: Literal["csv", "xlsx"]
    total_linhas: int
