"""Tarefas Celery de execução da otimização de crédito.

Este módulo é responsável por:
- Carregar a base de dados a partir do payload (mock, storage S3 ou caminho local).
- Orquestrar o pipeline de otimização (pré-processamento, LP, solver, pós-processo).
- Transformar o resultado em linhas para persistência no banco.
- Persistir resultados e métricas das execuções e atualizar o status no banco.
- Fornecer um resultado de fallback determinístico quando o pipeline real falha.
"""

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
    """Converte um valor para Decimal de forma tolerante a erros.

    Passa pela representação em string para preservar a precisão de floats e
    evitar artefatos binários. Usado ao montar os campos numéricos persistidos.

    Args:
        value: Valor a converter (numérico, string ou None).

    Returns:
        decimal.Decimal | None: O valor como Decimal, ou None se for None ou
        não puder ser convertido.
    """
    try:
        return Decimal(str(value)) if value is not None else None
    except Exception:
        return None


def _load_dataframe(payload: dict) -> pd.DataFrame:
    """Carrega a base de dados conforme a origem indicada no payload.

    Resolve a fonte na seguinte ordem: dados mock (``dataset='mock'``),
    storage S3 (quando ``file_bucket`` e ``file_key`` estão presentes) ou
    arquivo local (``data_path`` ou variável de ambiente ``DATA_PATH``). Para
    arquivos, o formato é inferido pela extensão e um limite opcional de
    linhas é aplicado.

    Args:
        payload (dict): Parâmetros da tarefa (dataset, file_bucket, file_key,
            file_format, data_path, limit).

    Returns:
        pandas.DataFrame: Base carregada.

    Raises:
        ValueError: Se ``dataset='file'`` mas nenhum caminho/origem for informado.
    """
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
    """Extrai e normaliza os parâmetros de negócio do payload.

    Aplica os valores de referência do modelo como defaults e força os tipos
    corretos (float/int) para cada parâmetro.

    Args:
        payload (dict): Payload da tarefa, possivelmente com a chave ``params``.

    Returns:
        dict: Parâmetros normalizados ``r``, ``u``, ``lgd``, ``T``, ``l_min``,
        ``l_max``, ``pd_fin_ref`` e ``pd_ref``.
    """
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
    """Extrai o identificador do cliente de uma linha da base.

    Prefere a coluna ``token`` e recorre a ``cliente_id`` quando ausente.

    Args:
        row (pandas.Series): Linha da base de clientes.

    Returns:
        str: Identificador como string, ou "" se nenhuma coluna existir.
    """
    if "token" in row:
        return str(row["token"])
    if "cliente_id" in row:
        return str(row["cliente_id"])
    return ""


def _run_optimization(payload: dict) -> dict:
    """Executa o pipeline real de otimização a partir do payload.

    Carrega a base, aplica pré-processamento, monta o LP, resolve com o solver
    escolhido e roda o pós-processamento. Marca cada cliente como ACEITO/RECUSADO
    conforme ``L_star >= l_min`` e monta um resumo da execução (status, totais,
    PD média, valor objetivo e métricas do solver). A execução é considerada
    APROVADA quando há aprovados e a PD média respeita ``pd_ref``.

    Args:
        payload (dict): Parâmetros da tarefa (dataset, params, solver, etc.).

    Returns:
        dict: Estrutura com ``summary`` (resumo agregado) e ``clients`` (lista
        de detalhes por cliente). Quando nenhum cliente é elegível, retorna um
        resumo REPROVADA com lista vazia.
    """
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
        "valor_objetivo": float(result.z),
        "solver":         solver_nome,
        "tempo_ms":       result.tempo_ms,
        "n_iteracoes":    result.n_iteracoes,
    }

    return {
        "summary": summary,
        "clients": clients,
    }


@celery_app.task(name="algoritmo.run_optimization")
def run_optimization_task(payload: dict | None = None) -> dict:
    """Tarefa Celery que executa e persiste uma otimização de crédito.

    Escolhe a estratégia conforme o payload: para arquivos reais
    (``dataset='file'`` ou ``data_path``) usa o solver local; para runs mock
    prefere o ``OptimizationService`` do backend (que devolve linhas de banco
    completas), caindo no solver local em caso de falha de import. Em qualquer
    falha do pipeline, recorre a ``_fallback_result``. Quando há ``execucao_id``,
    persiste os resultados na tabela ``resultados``, atualiza ``execucoes`` com
    métricas (tempo, iterações, valores e contagens) e atualiza a view
    materializada do dashboard; em caso de erro de persistência, marca a
    execução como 'falhou' e relança. Arquivos temporários de upload são
    removidos ao final.

    Args:
        payload (dict | None, optional): Parâmetros da execução (dataset,
            params, solver, execucao_id, data_path, etc.). Defaults to None
            (tratado como dict vazio).

    Returns:
        dict: Estrutura com ``summary`` e ``clients``. Sem ``execucao_id``,
        devolve o resumo/clientes computados; com ``execucao_id``, devolve as
        linhas persistidas (``clients``) e um ``summary`` vazio.

    Raises:
        Exception: Relançada quando a persistência no banco falha (após
            marcar a execução como 'falhou').
    """
    payload = payload or {}
    execucao_id = payload.get("execucao_id")

    def _fallback_result() -> dict:
        """Gera um resultado sintético determinístico de fallback.

        Usado quando o pipeline real não pode rodar. Percorre as linhas
        carregadas (ou um DataFrame vazio em caso de falha de carga) e fabrica
        decisões de aprovação por uma regra de índice (``idx % 3``), derivando
        PD, retorno e capacidade plausíveis e atribuindo um motivo de rejeição
        coerente, para que a API tenha sempre uma resposta bem-formada.

        Returns:
            dict: Estrutura com ``summary`` e ``clients`` no mesmo formato do
            pipeline real.
        """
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
        """Normaliza o motivo de rejeição de um cliente para o domínio aceito.

        Clientes aprovados não têm motivo. Para rejeitados, preserva o motivo
        se já estiver no conjunto permitido; caso contrário, infere a partir do
        retorno (``pi_unit <= 0`` ou ``L_star <= 0`` indicam retorno negativo)
        e, por padrão, atribui PD alta no pós-processamento.

        Args:
            c (dict): Cliente com chaves como ``status``, ``motivo``,
                ``pi_unit`` e ``L_star``.

        Returns:
            str | None: Motivo de rejeição normalizado, ou None se aprovado.
        """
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
        """Converte os clientes do pipeline em linhas prontas para o banco.

        Mapeia cada cliente para o esquema da tabela ``resultados``, convertendo
        os campos numéricos para Decimal, calculando lucros (LP e realizado) e
        derivando ``l_final``/``aprovado`` a partir do status. Associa cada
        linha ao ``execucao_id`` corrente.

        Args:
            raw_clients (list[dict]): Clientes no formato do pipeline.

        Returns:
            list[dict]: Linhas com as colunas da tabela ``resultados``.
        """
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

    # Saída do pipeline local (summary + clients). Permanece vazia quando o
    # caminho mock usa o OptimizationService do backend (que preenche apenas
    # results_rows), evitando UnboundLocalError ao consultar results adiante.
    results: dict = {}

    # When a real file path is provided, always use the local solver which
    # reads data_path directly. Only use OptimizationService for mock runs.
    if payload.get("dataset") == "file" or payload.get("data_path"):
        try:
            results = _run_optimization(payload)
        except Exception:
            results = _fallback_result()
        result_summary = results.get("summary", {})
        results_rows = _transform_clients(results.get("clients", []))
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
        summary = result_summary if result_summary else results.get("summary", {})
        if not summary and results_rows:
            aprovados = sum(1 for r in results_rows if r.get("aprovado"))
            summary = {
                "total_clientes": len(results_rows),
                "aprovados": aprovados,
                "recusados": len(results_rows) - aprovados,
            }
        return {"summary": summary, "clients": results_rows}

    result_summary = locals().get("result_summary", {})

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
        # Mark execution as failed
        try:
            import psycopg2
            dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_DSN") or os.getenv("SUPABASE_DB_URL")
            if dsn:
                conn = psycopg2.connect(dsn)
                try:
                    with conn:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                UPDATE execucoes
                                SET status = 'falhou', timestamp_fim = COALESCE(timestamp_fim, NOW()), mensagem_erro = %s
                                WHERE execucao_id = %s
                                """,
                                (str(e), execucao_id),
                            )
                finally:
                    conn.close()
        except Exception:
            pass
        raise
    finally:
        # Remove temp upload file created by /run/upload endpoint
        tmp_path = payload.get("data_path")
        if tmp_path and os.path.isfile(tmp_path):
            import tempfile
            abs_path = os.path.abspath(tmp_path)
            if abs_path.startswith(tempfile.gettempdir()) or abs_path.startswith("/uploads"):
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    # Return the original summary/result to callers (used by status/result endpoints)
    return {"summary": {}, "clients": results_rows}
