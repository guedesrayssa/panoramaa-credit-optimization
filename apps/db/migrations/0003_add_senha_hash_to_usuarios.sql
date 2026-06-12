-- =============================================================================
-- Migration 0003: Adiciona coluna senha_hash para autenticacao JWT
-- =============================================================================

ALTER TABLE usuarios
ADD COLUMN senha_hash VARCHAR(256);

-- Usuarios existentes recebem uma senha padrao (deve ser alterada no login)
UPDATE usuarios
SET senha_hash = '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzGq0n5Y5q5X5q5X5q5X5q'
WHERE senha_hash IS NULL;

-- Torna a coluna NOT NULL apos preencher os existentes
ALTER TABLE usuarios
ALTER COLUMN senha_hash SET NOT NULL;
