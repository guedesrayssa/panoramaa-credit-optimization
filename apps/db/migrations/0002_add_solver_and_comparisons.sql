BEGIN;

ALTER TABLE execucoes
    ADD COLUMN IF NOT EXISTS solver            VARCHAR(30)
        DEFAULT 'bounded_simplex'
        CHECK (solver IN ('bounded_simplex', 'or_tools')),
    ADD COLUMN IF NOT EXISTS tempo_execucao_ms INTEGER,
    ADD COLUMN IF NOT EXISTS num_iteracoes     INTEGER;

DROP INDEX IF EXISTS idx_execucao_ativa_por_usuario;
CREATE UNIQUE INDEX idx_execucao_ativa_por_usuario
    ON execucoes (usuario_id, status, solver)
    WHERE status IN ('em_fila', 'em_execucao');

CREATE TABLE IF NOT EXISTS comparacoes (
    comparacao_id       BIGSERIAL PRIMARY KEY,
    usuario_id          BIGINT NOT NULL REFERENCES usuarios(usuario_id),
    execucao_bounded_id BIGINT REFERENCES execucoes(execucao_id),
    execucao_ortools_id BIGINT REFERENCES execucoes(execucao_id),
    status              VARCHAR(20) NOT NULL DEFAULT 'em_execucao'
        CHECK (status IN ('em_execucao', 'concluida', 'falhou')),
    timestamp_criado    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    timestamp_concluido TIMESTAMPTZ,
    delta_objetivo      NUMERIC(18,6),
    delta_tempo_ms      INTEGER
);

CREATE INDEX IF NOT EXISTS idx_comparacoes_usuario
    ON comparacoes (usuario_id);

COMMIT;
