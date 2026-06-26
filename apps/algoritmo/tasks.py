"""Tarefas Celery de otimizacao de limite de credito.

Este modulo e responsavel por:
- Definir a task assincrona ``run_optimization_task`` executada pelo worker Celery
- Carregar dados a partir de storage (bucket), arquivo local ou dados mock
- Orquestrar o pipeline pre-processamento -> LP -> solver (selecionado via
  fabrica ``get_solver``) -> pos-processamento
- Persistir os resultados em banco (PostgreSQL via psycopg2), com um caminho
  rapido vetorizado (``COPY``) para bases grandes e um caminho de fallback com
  ``execute_values`` para runs mock/menores
- Tratar falhas marcando a execucao como 'falhou' (sem mascarar com dados mock)
  e atualizar a materialized view do dashboard

Visao geral do fluxo da task:
    - Runs de arquivo (dataset='file' ou data_path) usam o solver real local; em
      caso de erro, a execucao e marcada como 'falhou' e o erro e propagado.
    - Runs mock preferem o ``OptimizationService`` do backend e caem para a
      implementacao local (ou para um resultado sintetico) se ele falhar.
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
    """Converte um valor para Decimal de forma tolerante a falhas.

    Usa a conversao via ``str`` para preservar a precisao decimal (evitando
    artefatos de ponto flutuante) ao gravar valores monetarios no banco.

    Args:
        value: Valor a converter (numerico, string ou None).

    Returns:
        Decimal | None: Decimal correspondente, ou None se ``value`` for None ou
        a conversao falhar.
    """
    try:
        return Decimal(str(value)) if value is not None else None
    except Exception:
        return None


def _load_dataframe(payload: dict) -> pd.DataFrame:
    """Carrega o DataFrame de entrada conforme a origem indicada no payload.

    Resolve a fonte dos dados na seguinte ordem de prioridade:
    1. dataset == 'mock' -> gera dados sinteticos via ``load_mock_data``.
    2. file_bucket + file_key -> le diretamente do storage (bucket).
    3. data_path (ou env DATA_PATH) -> le arquivo local CSV/Parquet.
    O parametro ``limit`` (quando presente) trunca a base para as N primeiras
    linhas, util para execucoes de teste/amostragem.

    Args:
        payload (dict): Parametros da execucao (dataset, file_bucket, file_key,
            file_format, data_path, limit).

    Returns:
        pandas.DataFrame: DataFrame com os dados de entrada.

    Raises:
        ValueError: Se dataset != 'mock', nao houver bucket/key e ``data_path``
            tambem nao for informado.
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
    """Extrai e normaliza os parametros de negocio do modelo a partir do payload.

    Aplica valores padrao iguais aos da CLI e converte cada parametro para o
    tipo esperado (float/int), garantindo consistencia mesmo quando recebidos
    como strings vindas de uma requisicao.

    Args:
        payload (dict): Payload da execucao, podendo conter a chave 'params'.

    Returns:
        dict: Parametros normalizados com as chaves r, u, lgd, T, l_min, l_max,
        pd_fin_ref e pd_ref (vide CLI para o significado de cada um).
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
    """Determina o identificador do cliente a partir de uma linha do DataFrame.

    Prioriza a coluna 'token' e, na ausencia dela, usa 'cliente_id', garantindo
    compatibilidade com bases que adotam nomenclaturas distintas.

    Args:
        row (pandas.Series): Linha do DataFrame de clientes.

    Returns:
        str: Valor do token/cliente_id como string, ou "" se nenhum existir.
    """
    if "token" in row:
        return str(row["token"])
    if "cliente_id" in row:
        return str(row["cliente_id"])
    return ""


def _mark_execution_failed(execucao_id, exc) -> None:
    """Marca a execucao como 'falhou' com a mensagem de erro (best-effort).

    Usado quando o solver real falha num run de arquivo: em vez de mascarar a
    falha com dados mock, registra o erro para que o frontend exiba o aviso ao
    usuario em vez de apresentar/exportar numeros ficticios. Toda a operacao e
    best-effort: ausencia de id/DSN ou qualquer excecao de banco e silenciada
    para nao sobrepor o erro original que esta sendo propagado.

    Args:
        execucao_id: Identificador da execucao a marcar; se vazio/None, a funcao
            retorna sem fazer nada.
        exc: Excecao/objeto cujo ``str`` sera gravado em ``mensagem_erro``.

    Returns:
        None.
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
    """Remove o arquivo temporario de upload criado pelo endpoint /run/upload.

    So apaga o arquivo apontado por ``data_path`` se ele estiver dentro do
    diretorio temporario do sistema ou de ``/uploads`` — essa verificacao de
    prefixo evita remover acidentalmente arquivos de dados de uso permanente
    informados manualmente pelo usuario.

    Args:
        payload (dict): Payload da execucao, do qual se le ``data_path``.

    Returns:
        None.
    """
    tmp_path = payload.get("data_path")
    if tmp_path and os.path.isfile(tmp_path):
        import tempfile

        abs_path = os.path.abspath(tmp_path)
        # Guarda de seguranca: so remove arquivos sob /tmp do SO ou /uploads.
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
    STDIN`` — segundos em vez de minutos. Recalcula os agregados da execucao e,
    ao final, atualiza a materialized view do dashboard (best-effort).

    Detalhes da modelagem das linhas:
        - ``lucro = pi_unit * p * L_star`` (retorno unitario x prob. de contrato
          x limite otimo).
        - Clientes RECUSADOS recebem ``motivo_rejeicao`` (constraint
          chk_aprovado_sem_motivo exige motivo) e tem ``l_final``/``lucro_realizado``
          zerados/NULL; ACEITOS tem motivo NULL.
        - A insercao e idempotente: apaga resultados previos da mesma execucao
          antes do COPY.

    Args:
        execucao_id: Identificador da execucao sendo persistida.
        out (pandas.DataFrame): DataFrame pos-processado com as colunas status,
            L_star, p, pi_unit e PD (e opcionalmente token/cliente_id).
        solver (str): Nome do solver utilizado (gravado em execucoes).
        result_summary (dict): Metricas do solver (tempo_ms, n_iteracoes).

    Returns:
        None.

    Raises:
        RuntimeError: Se a DSN do banco nao estiver configurada no ambiente.
    """
    import io
    import psycopg2

    dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_DSN") or os.getenv("SUPABASE_DB_URL")
    if not dsn:
        raise RuntimeError("DATABASE_URL not configured in worker environment")

    # Extracao vetorizada das colunas como arrays NumPy: operar em arrays evita
    # o custo de iterar linha a linha (out.iterrows) em bases de milhoes.
    n        = int(len(out))
    aprovado = out["status"].to_numpy() == "ACEITO"
    L        = out["L_star"].to_numpy(dtype=float)
    p        = out["p"].to_numpy(dtype=float)
    pi       = out["pi_unit"].to_numpy(dtype=float)
    pd_val   = out["PD"].to_numpy(dtype=float)
    # Lucro esperado = retorno unitario x probabilidade de contrato x limite otimo.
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

    # Agregados da execucao: valor_objetivo soma o lucro de todos; lucro_total
    # considera apenas os aprovados (lucro de fato realizavel). nansum ignora NaN.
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
    """Executa o pipeline de otimizacao real para um payload.

    Carrega os dados, aplica pre-processamento, monta o LP, seleciona o solver
    pela fabrica (``get_solver``, padrao 'bounded_simplex') e resolve o problema,
    seguido de pos-processamento e classificacao ACEITO/RECUSADO. Quando nenhum
    cliente e elegivel, retorna um resumo REPROVADA com listas vazias.

    A lista de clientes (dicts) so e materializada quando ``build_clients`` e
    True; em runs persistidos usa-se o DataFrame ``_df`` direto com COPY,
    evitando iterar milhoes de linhas.

    Args:
        payload (dict): Parametros da execucao (dataset, solver, params, etc.).
        build_clients (bool): Se True, materializa a lista de clientes em dicts;
            se False, omite a lista (apenas resumo + DataFrame ``_df``).

    Returns:
        dict: Estrutura com:
            - "summary": metricas agregadas (status, totais, pd_media,
              valor_objetivo, solver, tempo_ms, n_iteracoes);
            - "clients": lista de dicts por cliente (vazia se build_clients=False
              ou se nao ha elegiveis);
            - "_df": DataFrame pos-processado (ausente quando nao ha elegiveis).
    """
    params = _get_params(payload)
    # Selecao dinamica do solver via fabrica (ex.: bounded_simplex, OR-Tools).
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

    # max_iter escala com a base (3x clientes), com piso de 10.000 iteracoes
    # para garantir convergencia mesmo em bases pequenas.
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

    # Execucao APROVADA exige ao menos um cliente aceito E PD media dentro do
    # limite de referencia (controle de risco do portfolio); senao REPROVADA.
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
    """Task Celery que executa e persiste uma otimizacao de limite de credito.

    Ponto de entrada assincrono do worker. Decide a estrategia conforme o
    payload:
        - Run de arquivo (dataset='file' ou data_path): usa o solver real local
          via ``_run_optimization``. Se falhar, marca a execucao como 'falhou' e
          propaga o erro (sem mascarar com mock). Com ``execucao_id``, persiste
          via COPY a partir do DataFrame (build_clients=False) para escalar.
        - Run mock: prefere o ``OptimizationService`` do backend; em caso de erro
          cai para a implementacao local e, por ultimo, para ``_fallback_result``.

    Persistencia: quando ha ``execucao_id``, grava em 'resultados' (via COPY no
    caminho rapido ou ``execute_values`` no fallback), atualiza 'execucoes' com
    metricas e atualiza a materialized view do dashboard. Sem ``execucao_id``,
    apenas retorna o resumo/resultado computado.

    Args:
        payload (dict | None): Parametros da execucao (dataset, data_path,
            solver, params, execucao_id, etc.). None e tratado como {}.

    Returns:
        dict: Com "summary" (metricas agregadas, possivelmente vazio) e
        "clients" (lista de linhas de resultado; vazia em runs persistidos via
        COPY).

    Raises:
        Exception: Re-propaga qualquer falha do solver ou da persistencia apos
            marcar a execucao como 'falhou'.
    """
    payload = payload or {}
    execucao_id = payload.get("execucao_id")

    def _fallback_result() -> dict:
        """Gera um resultado sintetico quando o solver/servico real falha.

        Usado apenas como ultimo recurso em runs mock: produz limites e status
        deterministicos a partir do indice de cada linha (aprova ~2 em cada 3),
        para que o fluxo nao quebre quando nem o solver local nem o
        ``OptimizationService`` estao disponiveis.

        Returns:
            dict: Estrutura com "summary" agregado e "clients" sinteticos.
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

    # Motivos de rejeicao aceitos pela constraint do banco; qualquer outro valor
    # e normalizado para um destes em _map_motivo.
    _ALLOWED_MOTIVOS = {"flag_filtro", "retorno_negativo", "pd_alta_pos_processamento"}

    def _map_motivo(c):
        """Normaliza o motivo de rejeicao de um cliente para um valor valido.

        ACEITO nao tem motivo (None). Para RECUSADO, mantem o motivo se ja for um
        dos permitidos; caso contrario infere: 'retorno_negativo' quando pi_unit
        ou L_star sao <= 0, senao 'pd_alta_pos_processamento'. Garante coerencia
        com a constraint do banco que exige motivo valido para nao-aprovados.

        Args:
            c (dict): Dicionario de um cliente (status, motivo, pi_unit, L_star).

        Returns:
            str | None: Motivo de rejeicao valido, ou None se aprovado.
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
        """Converte clientes (dicts do solver) em linhas para a tabela 'resultados'.

        Mapeia cada cliente para o schema do banco, convertendo valores
        monetarios para Decimal, calculando ``lucro_lp`` e ``lucro_realizado``
        (pi_unit * p * L_star, este ultimo zerado quando nao aprovado) e
        normalizando o motivo de rejeicao via ``_map_motivo``.

        Args:
            raw_clients (list[dict]): Clientes produzidos pelo pipeline/solver.

        Returns:
            list[dict]: Linhas prontas para insercao em 'resultados'.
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

                    # Agregados a partir das tuplas posicionais montadas acima:
                    # r[12]=lucro_lp (todos), r[13]=lucro_realizado (so aprovados).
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
