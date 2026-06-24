from pathlib import Path

import numpy as np
import pandas as pd
import asyncpg
from fastapi import HTTPException, status

from apps.algoritmo.algoritmo_simplex import simplex
from apps.algoritmo.lp_builder import build_lp
from apps.algoritmo.mock_data import load_mock_data
from apps.algoritmo.postprocess import postprocess
from apps.algoritmo.preprocess import preprocess
from apps.algoritmo.worker import celery_app

from apps.backend.core.config import Settings
from celery.result import AsyncResult

from apps.backend.repositories.uploads_repository import UploadsRepository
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

    # Passa lp["bounds"] (capacidade por cliente) — sem eles o LP fica sem teto
    # superior e a solucao seria invalida. simplex() retorna (x, z, iteracoes).
    x, z, _ = simplex(lp["c"], lp["A"], lp["b"], bounds=lp["bounds"])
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


def _map_status(celery_status: str) -> str:
    if celery_status == "PENDING":
        return "em_fila"
    if celery_status in {"RECEIVED", "STARTED", "RETRY"}:
        return "em_execucao"
    if celery_status == "SUCCESS":
        return "concluida"
    if celery_status == "FAILURE":
        return "falhou"
    if celery_status == "REVOKED":
        return "revogada"
    return "em_execucao"


async def _ensure_user(conn, usuario_id: int) -> None:
    await conn.execute(
        """
        INSERT INTO usuarios (usuario_id, nome, email)
        VALUES ($1, $2, $3)
        ON CONFLICT (usuario_id) DO NOTHING
        """,
        usuario_id,
        f"Usuario {usuario_id}",
        f"user{usuario_id}@local",
    )


async def enqueue_optimization(req: OptimizeRequest, settings: Settings, conn) -> str:
    if req.dataset == "file" and not settings.data_path and not req.file_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="dataset='file' requer file_id ou data_path configurado.",
        )

    payload = {
        "dataset": req.dataset,
        "limit": req.limit,
        "data_path": settings.data_path,
        "params": {
            "r": settings.r,
            "u": settings.u,
            "lgd": req.lgd,
            "T": settings.T,
            "l_min": settings.l_min,
            "l_max": settings.l_max,
            "pd_fin_ref": req.pd_fin_ref,
            "pd_ref": req.pd_ref,
        },
    }

    base_origem = settings.data_path if req.dataset == "file" else "mock"
    file_id = None
    if req.dataset == "file":
        uploads = UploadsRepository(conn)
        upload = await uploads.get_for_user(req.file_id, req.usuario_id)
        if not upload:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload nao encontrado.")
        if upload["status"] != "validated":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Upload ainda nao validado.",
            )
        payload["file_id"] = str(upload["file_id"])
        payload["file_bucket"] = upload["storage_bucket"]
        payload["file_key"] = upload["storage_key"]
        payload["file_format"] = upload["file_format"]
        base_origem = upload["original_filename"]
        file_id = upload["file_id"]

    result = celery_app.send_task(
        "algoritmo.run_optimization",
        args=[payload],
        queue="otimizacao",
    )
    task_id = result.id

    usuario_id = req.usuario_id
    await _ensure_user(conn, usuario_id)
    try:
        await conn.execute(
            """
            INSERT INTO execucoes (
                usuario_id,
                file_id,
                status,
                task_id,
                queue,
                parametros,
                base_origem,
                timestamp_enfileirado
            )
            VALUES ($1, $2, 'em_fila', $3, $4, $5::jsonb, $6, NOW())
            """,
            usuario_id,
            file_id,
            task_id,
            "otimizacao",
            payload,
            base_origem,
        )
    except asyncpg.exceptions.UniqueViolationError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Usuário já possui execução em_fila ou em_execucao.",
        ) from exc

    return task_id


async def get_task_status(task_id: str, conn) -> dict:
    result = AsyncResult(task_id, app=celery_app)
    response = {
        "task_id": task_id,
        "status": result.status,
        "result": None,
        "error": None,
    }

    mapped = _map_status(result.status)
    if mapped == "em_execucao":
        await conn.execute(
            """
            UPDATE execucoes
            SET status = $2,
                timestamp_inicio = COALESCE(timestamp_inicio, NOW())
            WHERE task_id = $1
            """,
            task_id,
            mapped,
        )
    elif mapped == "concluida":
        valor_objetivo = 0
        lucro_total = 0
        if isinstance(result.result, dict):
            summary = result.result.get("summary", {})
            valor_objetivo = summary.get("valor_objetivo", 0) or 0
            clients = result.result.get("clients") or []
            lucro_total = sum(
                (
                    float(item.get("pi_unit", 0))
                    * float(item.get("p", 0))
                    * float(item.get("L_star", 0))
                )
                for item in clients
                if item.get("status") == "ACEITO"
            )
        await conn.execute(
            """
            UPDATE execucoes
            SET status = $2,
                timestamp_fim = COALESCE(timestamp_fim, NOW()),
                valor_objetivo_lp = $3,
                lucro_total_realizado = $4
            WHERE task_id = $1
            """,
            task_id,
            mapped,
            valor_objetivo,
            lucro_total,
        )
    elif mapped in {"falhou", "revogada"}:
        await conn.execute(
            """
            UPDATE execucoes
            SET status = $2,
                timestamp_fim = COALESCE(timestamp_fim, NOW()),
                mensagem_erro = COALESCE($3, mensagem_erro)
            WHERE task_id = $1
            """,
            task_id,
            mapped,
            str(result.result) if mapped == "falhou" else None,
        )
    else:
        await conn.execute(
            "UPDATE execucoes SET status = $2 WHERE task_id = $1",
            task_id,
            mapped,
        )

    if result.successful():
        response["result"] = result.result
    elif result.failed():
        response["error"] = str(result.result)

    return response


async def revoke_task(task_id: str, conn, terminate: bool = False) -> dict:
    result = AsyncResult(task_id, app=celery_app)
    result.revoke(terminate=terminate)
    await conn.execute(
        """
        UPDATE execucoes
        SET status = 'revogada',
            timestamp_fim = COALESCE(timestamp_fim, NOW())
        WHERE task_id = $1
        """,
        task_id,
    )
    return {
        "task_id": task_id,
        "revoked": True,
    }


def pause_queue(queue: str) -> dict:
    reply = celery_app.control.cancel_consumer(queue)
    return {
        "queue": queue,
        "action": "pause",
        "detail": reply,
    }


def resume_queue(queue: str) -> dict:
    reply = celery_app.control.add_consumer(queue)
    return {
        "queue": queue,
        "action": "resume",
        "detail": reply,
    }
