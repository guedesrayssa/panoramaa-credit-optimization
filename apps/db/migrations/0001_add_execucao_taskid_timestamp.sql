-- Migration: add task_id and timestamp_enfileirado to execucoes if missing
BEGIN;

ALTER TABLE execucoes
  ADD COLUMN IF NOT EXISTS task_id VARCHAR(64) UNIQUE;

ALTER TABLE execucoes
  ADD COLUMN IF NOT EXISTS timestamp_enfileirado TIMESTAMPTZ DEFAULT NOW();

-- Create index for task_id for efficient lookup by worker/backend
CREATE INDEX IF NOT EXISTS idx_execucoes_task_id
  ON execucoes (task_id);

COMMIT;
