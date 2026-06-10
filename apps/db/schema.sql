-- =============================================================================
-- Schema do banco - Otimizador de Limite de Credito
-- =============================================================================
-- Projeto: Solver LP para definicao de limite otimo de cartao de credito (L*)
-- SGBD:    PostgreSQL 13+
--
-- Estrutura:
--   - usuarios:                   usuarios da plataforma
--   - execucoes:                  metadados de cada rodada do solver
--   - resultados:                 uma linha por (execucao, cliente)
--   - execucao_mais_recente:      view da ultima rodada concluida por usuario
--   - resultados_ultima_execucao: view dos resultados da ultima rodada
--   - dashboard_execucao:         materialized view com metricas agregadas
-- =============================================================================

-- =============================================================================
-- TABELA: usuarios
-- =============================================================================
-- Usuarios da plataforma. Cada usuario possui seu proprio historico de
-- execucoes e pode rodar otimizacoes simultaneamente a outros usuarios.
-- =============================================================================

CREATE TABLE usuarios (
    usuario_id  BIGSERIAL    PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    senha_hash  VARCHAR(256) NOT NULL,
    criado_em   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_usuarios_email ON usuarios (email);

-- =============================================================================
-- TABELA: uploads
-- =============================================================================
-- Metadados de arquivos enviados via storage externo (S3/MinIO).
-- O backend valida tamanho e formato antes de liberar a execucao.
-- =============================================================================

CREATE TABLE uploads (
    file_id           UUID         PRIMARY KEY,
    usuario_id        BIGINT       NOT NULL
        REFERENCES usuarios(usuario_id),
    status            VARCHAR(20)  NOT NULL
        CHECK (status IN ('pending', 'uploaded', 'validated', 'rejected')),
    original_filename VARCHAR(255) NOT NULL,
    content_type      VARCHAR(120),
    size_bytes        BIGINT,
    storage_bucket    VARCHAR(255) NOT NULL,
    storage_key       VARCHAR(1024) NOT NULL,
    file_format       VARCHAR(20),
    validation_error  TEXT,
    created_at        TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_uploads_usuario ON uploads (usuario_id);
CREATE INDEX idx_uploads_status ON uploads (status);

-- =============================================================================
-- TABELA: execucoes
-- =============================================================================
-- Metadados de cada rodada do solver. Imutavel apos status = 'concluida'.
-- Cada execucao pertence a um usuario. Usuarios distintos podem ter execucoes
-- ativas simultaneamente; o mesmo usuario nao pode ter duas ativas ao mesmo
-- tempo (garantido pelo indice parcial unico por usuario).
-- =============================================================================

CREATE TABLE execucoes (
    execucao_id             BIGSERIAL    PRIMARY KEY,

    -- Dono da execucao ----------------------------------------------------
    usuario_id              BIGINT       NOT NULL
        REFERENCES usuarios(usuario_id),

    -- Referencia do arquivo (quando aplicavel) ----------------------------
    file_id                 UUID
        REFERENCES uploads(file_id),

    -- Timeline ----------------------------------------------------------------
    timestamp_enfileirado   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    timestamp_inicio        TIMESTAMPTZ,
    timestamp_fim           TIMESTAMPTZ,
    status                  VARCHAR(20)  NOT NULL DEFAULT 'em_fila'
        CHECK (status IN ('em_fila', 'em_execucao', 'concluida', 'falhou', 'revogada')),

    -- Reprodutibilidade -------------------------------------------------------
    task_id                 VARCHAR(64) UNIQUE,
    queue                   VARCHAR(50) NOT NULL DEFAULT 'otimizacao',
    parametros              JSONB        NOT NULL,
    base_origem             VARCHAR(255),       -- ex: 'base_ref_M2_v2.parquet'
    base_hash               VARCHAR(64),        -- SHA-256 da base de entrada

    -- Sumario quantitativo ----------------------------------------------------
    num_clientes_entrada    INTEGER,
    num_clientes_elegiveis  INTEGER,
    num_clientes_aprovados  INTEGER,
    tempo_execucao_seg      NUMERIC(10, 2),

    -- Funcao objetivo ---------------------------------------------------------
    valor_objetivo_lp       NUMERIC(16, 4),
    -- SUM(pi_unit * p * L_star)
    lucro_total_realizado   NUMERIC(16, 4),
    -- SUM(pi_unit * p * L_final) somente aprovados

    -- Diagnostico -------------------------------------------------------------
    mensagem_erro           TEXT,

    -- Restricoes --------------------------------------------------------------
    CONSTRAINT chk_exec_timestamps
        CHECK (
            (timestamp_inicio IS NULL OR timestamp_inicio >= timestamp_enfileirado)
            AND (timestamp_fim IS NULL OR timestamp_inicio IS NULL OR timestamp_fim >= timestamp_inicio)
        ),
    CONSTRAINT chk_exec_objetivo_concluida
        CHECK (
            status <> 'concluida'
            OR (valor_objetivo_lp IS NOT NULL
                AND lucro_total_realizado IS NOT NULL)
        )
);

CREATE INDEX idx_execucoes_timestamp ON execucoes (timestamp_inicio DESC);
CREATE INDEX idx_execucoes_status    ON execucoes (status);
CREATE INDEX idx_execucoes_usuario   ON execucoes (usuario_id);
CREATE INDEX idx_execucoes_task_id   ON execucoes (task_id);
CREATE INDEX idx_execucoes_file_id   ON execucoes (file_id);

-- Um ativo por usuario: usuarios distintos podem rodar simultaneamente,
-- mas o mesmo usuario nao pode ter duas execucoes ativas ao mesmo tempo.
CREATE UNIQUE INDEX idx_execucao_ativa_por_usuario
    ON execucoes (usuario_id, status)
    WHERE status IN ('em_fila', 'em_execucao');

-- =============================================================================
-- TABELA: resultados
-- =============================================================================
-- Uma linha por par (execucao, cliente). Imutavel apos commit da execucao.
-- Concentra snapshot dos atributos usados no LP e a decisao final.
-- =============================================================================

CREATE TABLE resultados (
    execucao_id          BIGINT       NOT NULL
        REFERENCES execucoes(execucao_id) ON DELETE CASCADE,
    cliente_id           VARCHAR(64)  NOT NULL,

    -- Snapshot do que entrou no LP --------------------------------------------
    pd_original          NUMERIC(10, 8) NOT NULL
        CHECK (pd_original    BETWEEN 0 AND 1),
    pd_recalibrada       NUMERIC(10, 8) NOT NULL
        CHECK (pd_recalibrada BETWEEN 0 AND 1),
    faixa_pd             VARCHAR(20),
    alpha                NUMERIC(10, 6) NOT NULL,
    lgd                  NUMERIC(12, 2),
    retorno_esperado     NUMERIC(12, 4),

    -- Coeficientes da funcao objetivo -----------------------------------------
    pi_unit              NUMERIC(12, 8),        -- coeficiente unitario do LP
    p                    NUMERIC(10, 8)
        CHECK (p IS NULL OR p BETWEEN 0 AND 1),

    -- Variaveis de decisao ----------------------------------------------------
    l_otimo_lp           NUMERIC(12, 4),        -- L* continuo (solver)
    l_final              NUMERIC(12, 2),        -- L apos piso e arredondamento

    -- Contribuicao para o lucro -----------------------------------------------
    lucro_lp             NUMERIC(14, 4),        -- pi_unit * p * l_otimo_lp
    lucro_realizado      NUMERIC(14, 4),        -- pi_unit * p * l_final

    -- Fluxo de aprovacao ------------------------------------------------------
    elegivel             BOOLEAN      NOT NULL DEFAULT TRUE,
    aprovado             BOOLEAN      NOT NULL DEFAULT FALSE,
    motivo_rejeicao      VARCHAR(50)
        CHECK (motivo_rejeicao IS NULL OR motivo_rejeicao IN (
            'flag_filtro',
            'retorno_negativo',
            'pd_alta_pos_processamento'
        )),

    -- Chave primaria ----------------------------------------------------------
    PRIMARY KEY (execucao_id, cliente_id),

    -- Restricoes de consistencia ----------------------------------------------
    CONSTRAINT chk_l_final_nao_negativo
        CHECK (l_final IS NULL OR l_final >= 0),

    CONSTRAINT chk_aprovado_sem_motivo
        CHECK (
            (aprovado = TRUE  AND motivo_rejeicao IS NULL) OR
            (aprovado = FALSE AND motivo_rejeicao IS NOT NULL)
        ),

    CONSTRAINT chk_aprovado_tem_limite
        CHECK (
            (aprovado = TRUE  AND l_final IS NOT NULL) OR
            (aprovado = FALSE)
        ),

    CONSTRAINT chk_aprovado_implica_elegivel
        CHECK (NOT (elegivel = FALSE AND aprovado = TRUE))
);

-- Indices (alem do PK, que cobre buscas por execucao) -------------------------
CREATE INDEX idx_resultados_cliente     ON resultados (cliente_id);

CREATE INDEX idx_resultados_exec_aprovado
    ON resultados (execucao_id, aprovado);

CREATE INDEX idx_resultados_exec_l_final
    ON resultados (execucao_id, l_final DESC)
    WHERE aprovado = TRUE;

CREATE INDEX idx_resultados_exec_lucro
    ON resultados (execucao_id, lucro_realizado DESC)
    WHERE aprovado = TRUE;

-- =============================================================================
-- VIEWS auxiliares
-- =============================================================================

-- View: ultima execucao concluida por usuario ----------------------------------
-- Obs: o backend deve sempre filtrar por usuario_id ao consultar esta view
-- para garantir que cada usuario veja apenas suas proprias execucoes.
CREATE OR REPLACE VIEW execucao_mais_recente AS
SELECT DISTINCT ON (usuario_id)
    *
FROM execucoes
WHERE status = 'concluida'
ORDER BY usuario_id, timestamp_inicio DESC;

-- View: resultados da ultima execucao de cada usuario -------------------------
CREATE OR REPLACE VIEW resultados_ultima_execucao AS
SELECT r.*
FROM resultados r
JOIN execucao_mais_recente e USING (execucao_id);

-- =============================================================================
-- MATERIALIZED VIEW: dashboard_execucao
-- =============================================================================
-- Pre-computa metricas comuns do frontend, separadas por usuario.
-- Deve ser atualizada apos cada execucao concluida com:
--     REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao;
-- =============================================================================

CREATE MATERIALIZED VIEW dashboard_execucao AS
SELECT
    e.execucao_id,
    e.usuario_id,
    e.timestamp_inicio,

    -- Funcao objetivo ---------------------------------------------------------
    e.valor_objetivo_lp,
    e.lucro_total_realizado,
    (e.valor_objetivo_lp - e.lucro_total_realizado)
        AS custo_pos_processamento,

    -- Volumes -----------------------------------------------------------------
    COUNT(*)                                      AS total_clientes,
    COUNT(*) FILTER (WHERE r.aprovado)            AS total_aprovados,
    COUNT(*) FILTER (WHERE NOT r.aprovado)        AS total_rejeitados,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE r.aprovado)
              / NULLIF(COUNT(*), 0),
        2
    )                                             AS taxa_aprovacao_pct,

    -- Carteira aprovada -------------------------------------------------------
    COALESCE(SUM(r.l_final) FILTER (WHERE r.aprovado), 0)
        AS exposicao_total,
    AVG(r.l_final) FILTER (WHERE r.aprovado)                 AS limite_medio,
    AVG(r.pd_recalibrada) FILTER (WHERE r.aprovado)          AS pd_media_carteira
FROM execucoes e
JOIN resultados r USING (execucao_id)
WHERE e.status = 'concluida'
GROUP BY e.execucao_id, e.usuario_id, e.timestamp_inicio,
         e.valor_objetivo_lp, e.lucro_total_realizado;

-- Indice unico necessario para REFRESH CONCURRENTLY ---------------------------
CREATE UNIQUE INDEX idx_dashboard_execucao
    ON dashboard_execucao (execucao_id);

-- Indice adicional para consultas filtradas por usuario -----------------------
CREATE INDEX idx_dashboard_usuario
    ON dashboard_execucao (usuario_id, timestamp_inicio DESC);