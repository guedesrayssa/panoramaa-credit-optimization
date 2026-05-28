import os

import numpy as np
import pandas as pd

from . import algoritmo_simplex as s
from .lp_builder import build_lp
from .mock_data import load_mock_data
from .storage import read_dataframe_from_storage
from .postprocess import postprocess
from .preprocess import preprocess
from .worker import celery_app


def _load_dataframe(payload: dict) -> pd.DataFrame:
    dataset = payload.get("dataset", "mock")
    if dataset == "mock":
        return load_mock_data()

    file_bucket = payload.get("file_bucket")
    file_key = payload.get("file_key")
    file_format = payload.get("file_format")
    data_path = payload.get("data_path") or os.getenv("DATA_PATH")

    if file_bucket and file_key:
        df = read_dataframe_from_storage(file_bucket, file_key, file_format, payload.get("limit"))
        return df

    if not data_path:
        raise ValueError("data_path nao informado para dataset='file'.")

    df = pd.read_parquet(data_path)
    limit = payload.get("limit")
    if limit:
        df = df.head(int(limit))
    return df


def _get_params(payload: dict) -> dict:
    params = payload.get("params", {})
    return {
        "r": float(params.get("r", 0.0175)),
        "u": float(params.get("u", 0.75)),
        "lgd": float(params.get("lgd", 0.80)),
        "T": int(params.get("T", 12)),
        "l_min": float(params.get("l_min", 200.0)),
        "l_max": float(params.get("l_max", 25_000.0)),
        "pd_fin_ref": float(params.get("pd_fin_ref", 0.02)),
        "pd_ref": float(params.get("pd_ref", 0.08)),
    }


def _to_token(row: pd.Series) -> str:
    if "token" in row:
        return str(row["token"])
    if "cliente_id" in row:
        return str(row["cliente_id"])
    return ""


def _run_optimization(payload: dict) -> dict:
    params = _get_params(payload)

    df = _load_dataframe(payload)
    df_s = preprocess(df, params["r"], params["u"], params["lgd"], params["T"])
    lp = build_lp(
        df_s,
        params["r"],
        params["u"],
        params["lgd"],
        params["l_min"],
        params["l_max"],
        params["pd_fin_ref"],
    )

    if lp is None:
        return {
            "summary": {
                "status": "REPROVADA",
                "total_clientes": 0,
                "aprovados": 0,
                "recusados": 0,
                "pd_media": 0.0,
                "valor_objetivo": 0.0,
            },
            "clients": [],
        }

    x, z = s.simplex(lp["c"], lp["A"], lp["b"])
    out, z, pd_media = postprocess(df_s, (x, z), params["l_min"], params["pd_ref"])

    accepted = out["L_star"] >= params["l_min"]
    out["status"] = np.where(accepted, "ACEITO", "RECUSADO")
    out["motivo"] = np.where(
        accepted,
        "Aprovado (L_star >= L_min)",
        "Nao aprovado (L_star < L_min)",
    )

    clients = [
        {
            "token": _to_token(row),
            "PD": float(row["PD"]),
            "p": float(row["p"]),
            "C": float(row["C"]),
            "pi_unit": float(row["pi_unit"]),
            "L_star": float(row["L_star"]),
            "status": row["status"],
            "motivo": row["motivo"],
        }
        for _, row in out.iterrows()
    ]

    aprovados = int(accepted.sum())
    summary = {
        "status": "APROVADA" if aprovados > 0 and pd_media <= params["pd_ref"] else "REPROVADA",
        "total_clientes": int(len(out)),
        "aprovados": aprovados,
        "recusados": int(len(out) - aprovados),
        "pd_media": float(pd_media),
        "valor_objetivo": float(z),
    }

    return {
        "summary": summary,
        "clients": clients,
    }


@celery_app.task(name="algoritmo.run_optimization")
def run_optimization_task(payload: dict | None = None) -> dict:
    return _run_optimization(payload or {})
