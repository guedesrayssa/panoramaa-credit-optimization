"""Módulo de schemas Pydantic para exportação de resultados.

Este módulo é responsável por:
- Definir o modelo de metadados de uma exportação de resultados

O modelo aqui definido é usado como response do recurso de exportação de
resultados de uma execução em arquivo (CSV ou XLSX).
"""

from typing import Literal

from pydantic import BaseModel


class ExportInfo(BaseModel):
    """Metadados de uma exportação de resultados.

    Modelo de response que descreve o arquivo de exportação gerado a
    partir dos resultados de uma execução.

    Attributes:
        execucao_id (int): Identificador da execução exportada.
        formato (Literal["csv", "xlsx"]): Formato do arquivo exportado.
        total_linhas (int): Número de linhas presentes na exportação.
    """

    execucao_id: int
    formato: Literal["csv", "xlsx"]
    total_linhas: int
