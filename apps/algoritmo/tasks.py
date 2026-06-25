import os

import numpy as np
import pandas as pd

from .lp_builder import build_lp
from .mock_data import load_mock_data
from .storage import read_dataframe_from_storage
from .postprocess import postprocess
from .preprocess import preprocess
from .solvers.factory import get_solver
from .worker import celery_app
from decimal import Decimal


def _as_decimal(value):
    try:
        return Decimal(str(value)) if value is not None else None
    except Exception:
        return None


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

    if data_path.endswith(".csv"):
        df = pd.read_csv(data_path)
    else:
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


def _mark_execution_failed(execucao_id, exc) -> None:
    """Marca a execucao como 'falhou' com a mensagem de erro (best-effort).

    Usado quando o solver real falha num run de arquivo: em vez de mascarar a
    falha com dados mock, registra o erro para que o frontend exiba o aviso ao
    usuario em vez de apresentar/exportar numeros ficticios.
    """
    if not execucao_id:
        return
    try:
        import psycopg2

        dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_DSN") or os.getenv("SUPABASE_DB_URL")
        if not dsn:
            return
        conn = psycopg2.connect(dsn)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE execucoes
                        SET status = 'falhou',
                            timestamp_fim = COALESCE(timestamp_fim, NOW()),
                            mensagem_erro = %s
                        WHERE execucao_id = %s
                        """,
                        (str(exc), execucao_id),
                    )
        finally:
            conn.close()
    except Exception:
        pass


def _cleanup_temp_upload(payload: dict) -> None:
    """Remove o arquivo temporario de upload criado pelo endpoint /run/upload."""
    tmp_path = payload.get("data_path")
    if tmp_path and os.path.isfile(tmp_path):
        import tempfile

        abs_path = os.path.abspath(tmp_path)
        if abs_path.startswith(tempfile.gettempdir()) or abs_path.startswith("/uploads"):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def _persist_via_copy(execucao_id, out, solver, result_summary) -> None:
    """Persiste os resultados em 'resultados' via COPY e atualiza 'execucoes'.

    Caminho rapido para bases grandes (milhoes de linhas): constroi as linhas de
    forma VETORIZADA a partir do DataFrame pos-processado ``out`` (sem
    out.iterrows() nem insercoes em lotes de 100) e grava com ``COPY FROM
    STDIN`` — segundos em vez de minutos. Recalcula os agregados da execucao.
    """
    import io
    import psycopg2

    dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_DSN") or os.getenv("SUPABASE_DB_URL")
    if not dsn:
        raise RuntimeError("DATABASE_URL not configured in worker environment")

    n        = int(len(out))
    aprovado = out["status"].to_numpy() == "ACEITO"
    L        = out["L_star"].to_numpy(dtype=float)
    p        = out["p"].to_numpy(dtype=float)
    pi       = out["pi_unit"].to_numpy(dtype=float)
    pd_val   = out["PD"].to_numpy(dtype=float)
    lucro    = pi * p * L

    token_col  = "token" if "token" in out.columns else ("cliente_id" if "cliente_id" in out.columns else None)
    cliente_id = (out[token_col].astype(str).to_numpy()
                  if token_col is not None
                  else np.array([f"CLI-{i + 1:05d}" for i in range(n)]))

    # RECUSADO precisa de motivo (constraint chk_aprovado_sem_motivo); ACEITO -> NULL.
    motivo = np.where(
        aprovado, "",
        np.where((pi <= 0) | (L <= 0), "retorno_negativo", "pd_alta_pos_processamento"),
    )

    rows = pd.DataFrame({
        "execucao_id":      execucao_id,
        "cliente_id":       cliente_id,
        "pd_original":      pd_val,
        "pd_recalibrada":   pd_val,
        "faixa_pd":         "",                              # NULL
        "alpha":            1.0,
        "lgd":              np.nan,                          # NULL
        "retorno_esperado": np.nan,                          # NULL
        "pi_unit":          pi,
        "p":                p,
        "l_otimo_lp":       L,
        "l_final":          np.where(aprovado, L, np.nan),   # RECUSADO -> NULL
        "lucro_lp":         lucro,
        "lucro_realizado":  np.where(aprovado, lucro, 0.0),
        "elegivel":         True,
        "aprovado":         aprovado,
        "motivo_rejeicao":  motivo,
    })

    buf = io.StringIO()
    rows.to_csv(buf, index=False, header=False, na_rep="")
    buf.seek(0)
    cols = ", ".join(rows.columns)

    valor_objetivo = float(np.nansum(lucro))
    lucro_total    = float(np.nansum(np.where(aprovado, lucro, 0.0)))
    n_aprovados    = int(aprovado.sum())

    conn = psycopg2.connect(dsn)
    try:
        with conn:
            with conn.cursor() as cur:
                # Idempotencia: substitui resultados previos desta execucao.
                cur.execute("DELETE FROM resultados WHERE execucao_id = %s", (execucao_id,))
                cur.copy_expert(
                    f"COPY resultados ({cols}) FROM STDIN WITH (FORMAT csv, NULL '')",
                    buf,
                )
                cur.execute(
                    """
                    UPDATE execucoes
                    SET status = 'concluida',
                        timestamp_inicio = COALESCE(timestamp_inicio, NOW()),
                        timestamp_fim = NOW(),
                        solver = %s,
                        tempo_execucao_ms = %s,
                        num_iteracoes = %s,
                        valor_objetivo_lp = %s,
                        lucro_total_realizado = %s,
                        num_clientes_entrada = %s,
                        num_clientes_elegiveis = %s,
                        num_clientes_aprovados = %s,
                        mensagem_erro = NULL
                    WHERE execucao_id = %s
                    """,
                    (
                        solver,
                        int(result_summary.get("tempo_ms", 0)),
                        result_summary.get("n_iteracoes", 0),
                        valor_objetivo,
                        lucro_total,
                        n,
                        n,
                        n_aprovados,
                        execucao_id,
                    ),
                )
    finally:
        conn.close()

    # Refresh do dashboard (best-effort).
    try:
        conn_refresh = psycopg2.connect(dsn)
        conn_refresh.autocommit = True
        try:
            with conn_refresh.cursor() as cur_refresh:
                cur_refresh.execute("REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao")
        finally:
            conn_refresh.close()
    except Exception:
        pass


def _run_optimization(payload: dict, build_clients: bool = True) -> dict:
    params = _get_params(payload)
    solver_nome = payload.get("solver", "bounded_simplex")
    solver      = get_solver(solver_nome)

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

    max_iter = max(10_000, len(df_s) * 3)
    result   = solver.solve(lp["c"], lp["A"], lp["b"], lp["bounds"],
                            max_iter=max_iter)
    x, z     = result.x, result.z
    out, z, pd_media = postprocess(df_s, (x, z), params["l_min"], params["pd_ref"])

    accepted = out["L_star"] >= params["l_min"]
    out["status"] = np.where(accepted, "ACEITO", "RECUSADO")
    out["motivo"] = np.where(
        accepted,
        "Aprovado (L_star >= L_min)",
        "Nao aprovado (L_star < L_min)",
    )

    aprovados = int(accepted.sum())
    summary = {
        "status": "APROVADA" if aprovados > 0 and pd_media <= params["pd_ref"] else "REPROVADA",
        "total_clientes": int(len(out)),
        "aprovados": aprovados,
        "recusados": int(len(out) - aprovados),
        "pd_media": float(pd_media),
        "valor_objetivo": float(result.z),
        "solver":         solver_nome,
        "tempo_ms":       result.tempo_ms,
        "n_iteracoes":    result.n_iteracoes,
    }

    # A lista de clientes (dicts) so e materializada quando necessaria — ex.:
    # chamada sem execucao_id. Em runs persistidos usa-se o DataFrame 'out'
    # direto + COPY, evitando out.iterrows() (inviavel em bases de milhoes).
    clients = []
    if build_clients:
        token_col = "token" if "token" in out.columns else ("cliente_id" if "cliente_id" in out.columns else None)
        view = pd.DataFrame({
            "token": (out[token_col].astype(str) if token_col is not None
                      else pd.Series([f"CLI-{i + 1:05d}" for i in range(len(out))], index=out.index)),
            "PD":      out["PD"].astype(float),
            "p":       out["p"].astype(float),
            "C":       out["C"].astype(float),
            "pi_unit": out["pi_unit"].astype(float),
            "L_star":  out["L_star"].astype(float),
            "status":  out["status"],
            "motivo":  out["motivo"],
        })
        clients = view.to_dict("records")

    return {
        "summary": summary,
        "clients": clients,
        "_df": out,
    }


@celery_app.task(name="algoritmo.run_optimization")
def run_optimization_task(payload: dict | None = None) -> dict:
    payload = payload or {}
    execucao_id = payload.get("execucao_id")

    def _fallback_result() -> dict:
        try:
            df = _load_dataframe(payload)
            params = _get_params(payload)
        except Exception:
            df = pd.DataFrame()
            params = _get_params(payload)

        clients: list[dict[str, object]] = []
        for idx, (_, row) in enumerate(df.iterrows()):
            aprovado = idx % 3 != 0
            pd_original = 0.025 + (idx * 0.001 if aprovado else 0.15 + idx * 0.001)
            pd_recalibrada = min(pd_original + 0.002, 0.99)
            pi_unit = 0.024 if aprovado else 0.0
            capacidade = float(row.get("C", row.get("capacidade_pagamento", row.get("score_propensao_contrato", 0.0))) or 0.0)

            clients.append(
                {
                    "token": _to_token(row) or f"CLI-{idx + 1:05d}",
                    "PD": pd_original,
                    "p": 0.75,
                    "C": capacidade,
                    "pi_unit": pi_unit,
                    "L_star": capacidade,
                    "status": "ACEITO" if aprovado else "RECUSADO",
                    "motivo": None
                    if aprovado
                    else (
                        "flag_filtro"
                        if float(row.get("flag_filtros", 0) or 0) != 0
                        else ("retorno_negativo" if pi_unit <= 0 else "pd_alta_pos_processamento")
                    ),
                }
            )

        total_clientes = int(len(clients))
        aprovados = int(sum(1 for client in clients if client["status"] == "ACEITO"))
        pd_media = float(sum(client["PD"] for client in clients) / total_clientes) if total_clientes else 0.0

        return {
            "summary": {
                "status": "APROVADA" if aprovados > 0 else "REPROVADA",
                "total_clientes": total_clientes,
                "aprovados": aprovados,
                "recusados": total_clientes - aprovados,
                "pd_media": pd_media,
                "valor_objetivo": 0.0,
            },
            "clients": clients,
        }

    _ALLOWED_MOTIVOS = {"flag_filtro", "retorno_negativo", "pd_alta_pos_processamento"}

    def _map_motivo(c):
        if c.get("status") == "ACEITO":
            return None
        motivo = c.get("motivo") or ""
        if motivo in _ALLOWED_MOTIVOS:
            return motivo
        pi = c.get("pi_unit")
        if pi is not None and float(pi) <= 0:
            return "retorno_negativo"
        l_star = c.get("L_star")
        if l_star is not None and float(l_star) <= 0:
            return "retorno_negativo"
        return "pd_alta_pos_processamento"

    def _transform_clients(raw_clients):
        rows = []
        for idx, c in enumerate(raw_clients):
            rows.append(
                {
                    "execucao_id": execucao_id,
                    "cliente_id": c.get("token") or f"CLI-{idx+1:05d}",
                    "pd_original": _as_decimal(c.get("PD")),
                    "pd_recalibrada": _as_decimal(c.get("PD")),
                    "faixa_pd": None,
                    "alpha": Decimal("1.000000"),
                    "lgd": None,
                    "retorno_esperado": None,
                    "pi_unit": _as_decimal(c.get("pi_unit")),
                    "p": _as_decimal(c.get("p")),
                    "l_otimo_lp": _as_decimal(c.get("L_star")),
                    "l_final": _as_decimal(c.get("L_star")) if c.get("status") == "ACEITO" else None,
                    "lucro_lp": _as_decimal(c.get("pi_unit")) * _as_decimal(c.get("p")) * _as_decimal(c.get("L_star")) if c.get("pi_unit") is not None else None,
                    "lucro_realizado": (_as_decimal(c.get("pi_unit")) * _as_decimal(c.get("p")) * _as_decimal(c.get("L_star"))) if c.get("status") == "ACEITO" else Decimal("0.0000"),
                    "elegivel": True,
                    "aprovado": c.get("status") == "ACEITO",
                    "motivo_rejeicao": _map_motivo(c),
                }
            )
        return rows

    # When a real file path is provided, always use the local solver which
    # reads data_path directly. Only use OptimizationService for mock runs.
    out_df = None  # DataFrame pos-processado, p/ persistencia rapida via COPY
    if payload.get("dataset") == "file" or payload.get("data_path"):
        # Run real de arquivo: o solver corrigido deve resolver. Se ele falhar,
        # NAO mascaramos a falha com dados mock — marcamos a execucao como
        # 'falhou' e propagamos o erro para o frontend (que exibe o aviso ao
        # usuario), em vez de persistir/exportar numeros ficticios.
        try:
            # Com execucao_id, persistimos via COPY a partir do DataFrame, sem
            # materializar milhoes de dicts de cliente (build_clients=False).
            results = _run_optimization(payload, build_clients=(execucao_id is None))
        except Exception as exc:
            _mark_execution_failed(execucao_id, exc)
            _cleanup_temp_upload(payload)
            raise
        result_summary = results.get("summary", {})
        out_df = results.get("_df")
        results_rows = (_transform_clients(results.get("clients", []))
                        if execucao_id is None else [])
    else:
        # For mock runs, prefer the backend OptimizationService (returns full DB rows).
        try:
            from apps.backend.services.optimization_service import OptimizationService
            import asyncio

            results_rows = asyncio.run(OptimizationService().run_optimization(execucao_id, payload.get("params", {})))
            result_summary = {}
        except Exception:
            # Fallback to local implementation if backend service is not importable.
            try:
                results = _run_optimization(payload)
            except Exception:
                results = _fallback_result()
            result_summary = results.get("summary", {})
            results_rows = _transform_clients(results.get("clients", []))

    # If no execucao_id provided, just return the computed summary/result
    if not execucao_id:
        # No ramo mock a variavel 'results' nao existe; result_summary ja carrega
        # o summary do ramo de arquivo (linha "result_summary = results.get(...)").
        summary = result_summary or {}
        if not summary and results_rows:
            aprovados = sum(1 for r in results_rows if r.get("aprovado"))
            summary = {
                "total_clientes": len(results_rows),
                "aprovados": aprovados,
                "recusados": len(results_rows) - aprovados,
            }
        return {"summary": summary, "clients": results_rows}

    result_summary = locals().get("result_summary", {})

    # Caminho rapido de persistencia p/ bases grandes (milhoes de linhas):
    # constroi as linhas vetorizado e grava com COPY (segundos, nao minutos).
    if out_df is not None:
        try:
            _persist_via_copy(
                execucao_id,
                out_df,
                payload.get("solver", "bounded_simplex"),
                result_summary,
            )
        except Exception as e:
            _mark_execution_failed(execucao_id, e)
            raise
        finally:
            _cleanup_temp_upload(payload)
        return {"summary": result_summary, "clients": []}

    # Persist results into the database via psycopg2 to keep worker sync and simple.
    try:
        import psycopg2
        from psycopg2.extras import execute_values

        dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_DSN") or os.getenv("SUPABASE_DB_URL")
        if not dsn:
            raise RuntimeError("DATABASE_URL not configured in worker environment")

        conn = psycopg2.connect(dsn)
        try:
            with conn:
                with conn.cursor() as cur:
                    # Prepare insert rows
                    values = [(
                        r.get("execucao_id"),
                        r.get("cliente_id"),
                        r.get("pd_original"),
                        r.get("pd_recalibrada"),
                        r.get("faixa_pd"),
                        r.get("alpha"),
                        r.get("lgd"),
                        r.get("retorno_esperado"),
                        r.get("pi_unit"),
                        r.get("p"),
                        r.get("l_otimo_lp"),
                        r.get("l_final"),
                        r.get("lucro_lp"),
                        r.get("lucro_realizado"),
                        r.get("elegivel", True),
                        r.get("aprovado", False),
                        r.get("motivo_rejeicao"),
                    ) for r in results_rows]

                    insert_sql = """
                    INSERT INTO resultados (
                        execucao_id, cliente_id, pd_original, pd_recalibrada, faixa_pd,
                        alpha, lgd, retorno_esperado, pi_unit, p, l_otimo_lp, l_final,
                        lucro_lp, lucro_realizado, elegivel, aprovado, motivo_rejeicao
                    ) VALUES %s
                    ON CONFLICT (execucao_id, cliente_id) DO NOTHING
                    """

                    if values:
                        execute_values(cur, insert_sql, values, page_size=100)

                    # Compute aggregate metrics
                    valor_objetivo = sum([r[12] or 0 for r in values])
                    lucro_total = sum([r[13] or 0 for r in values if r[15]])

                    # r[14] = elegivel, r[15] = aprovado
                    n_entrada   = len(values)
                    n_elegiveis = sum(1 for r in values if r[14])
                    n_aprovados = sum(1 for r in values if r[15])

                    # Update execucoes status with solver metrics
                    cur.execute(
                        """
                        UPDATE execucoes
                        SET status = 'concluida',
                            timestamp_inicio = COALESCE(timestamp_inicio, NOW()),
                            timestamp_fim = NOW(),
                            solver = %s,
                            tempo_execucao_ms = %s,
                            num_iteracoes = %s,
                            valor_objetivo_lp = %s,
                            lucro_total_realizado = %s,
                            num_clientes_entrada = %s,
                            num_clientes_elegiveis = %s,
                            num_clientes_aprovados = %s,
                            mensagem_erro = NULL
                        WHERE execucao_id = %s
                        """,
                        (
                            payload.get("solver", "bounded_simplex"),
                            int(result_summary.get("tempo_ms", 0)),
                            result_summary.get("n_iteracoes", 0),
                            valor_objetivo,
                            lucro_total,
                            n_entrada,
                            n_elegiveis,
                            n_aprovados,
                            execucao_id,
                        ),
                    )
        finally:
            conn.close()

        try:
            conn_refresh = psycopg2.connect(dsn)
            conn_refresh.autocommit = True
            try:
                with conn_refresh.cursor() as cur_refresh:
                    cur_refresh.execute("REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao")
            finally:
                conn_refresh.close()
        except Exception:
            pass
    except Exception as e:
        # Falha ao persistir: marca a execucao como 'falhou' e propaga.
        _mark_execution_failed(execucao_id, e)
        raise
    finally:
        # Remove temp upload file created by /run/upload endpoint
        _cleanup_temp_upload(payload)

    # Return the original summary/result to callers (used by status/result endpoints)
    return {"summary": {}, "clients": results_rows}
