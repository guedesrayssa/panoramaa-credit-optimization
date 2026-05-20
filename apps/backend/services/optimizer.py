from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import HTTPException, status

from apps.algoritmos.algoritmo_simplex import simplex
from apps.algoritmos.lp_builder import build_lp
from apps.algoritmos.mock_data import load_mock_data
from apps.algoritmos.postprocess import postprocess
from apps.algoritmos.preprocess import preprocess

from apps.backend.core.config import Settings
from apps.backend.schemas.optimize import (
    ClientResult,
    OptimizeRequest,
    OptimizeResponse,
    OptimizeSummary,
)


def _load_dataframe(req: OptimizeRequest, settings: Settings) -> pd.DataFrame:
    if req.dataset == "mock":
        return load_mock_data()

    if not settings.data_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="dataset='file' requer 'data_path' configurado em Settings.",
        )

    path = Path(settings.data_path)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Arquivo não encontrado: {settings.data_path}",
        )

    df = pd.read_parquet(path)
    if req.limit:
        df = df.head(req.limit)
    return df


def run_optimization(req: OptimizeRequest, settings: Settings) -> OptimizeResponse:
    df = _load_dataframe(req, settings)

    df_s = preprocess(df, settings.r, settings.u, req.lgd, settings.T)
    lp = build_lp(df_s, settings.r, settings.u, req.lgd, settings.l_min, settings.l_max, req.pd_fin_ref)

    if lp is None:
        return OptimizeResponse(
            summary=OptimizeSummary(
                status="REPROVADA",
                total_clientes=0,
                aprovados=0,
                recusados=0,
                pd_media=0.0,
                valor_objetivo=0.0,
            ),
            clients=[],
        )

    x, z = simplex(lp["c"], lp["A"], lp["b"])
    out, z, pd_media = postprocess(df_s, (x, z), settings.l_min, req.pd_ref)

    accepted = out["L_star"] >= settings.l_min
    out["status"] = np.where(accepted, "ACEITO", "RECUSADO")
    out["motivo"] = np.where(
        accepted,
        "Aprovado (L_star >= L_min)",
        "Não aprovado (L_star < L_min)",
    )

    clients = [
        ClientResult(
            token=str(row["token"]),
            PD=float(row["PD"]),
            p=float(row["p"]),
            C=float(row["C"]),
            pi_unit=float(row["pi_unit"]),
            L_star=float(row["L_star"]),
            status=row["status"],
            motivo=row["motivo"],
        )
        for _, row in out.iterrows()
    ]

    aprovados = int(accepted.sum())
    summary = OptimizeSummary(
        status="APROVADA" if aprovados > 0 and pd_media <= req.pd_ref else "REPROVADA",
        total_clientes=len(out),
        aprovados=aprovados,
        recusados=len(out) - aprovados,
        pd_media=float(pd_media),
        valor_objetivo=float(z),
    )

    return OptimizeResponse(summary=summary, clients=clients)
