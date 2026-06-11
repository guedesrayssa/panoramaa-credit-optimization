BEGIN;

ALTER TABLE comparacoes
    ADD COLUMN IF NOT EXISTS primary_execucao_id BIGINT REFERENCES execucoes(execucao_id);

CREATE INDEX IF NOT EXISTS idx_comparacoes_primary_exec
    ON comparacoes (primary_execucao_id);

COMMIT;
