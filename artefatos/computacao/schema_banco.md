# Schema do banco (Postgres)

Este documento descreve as tabelas e views do banco e como elas se relacionam
com o fluxo de execucao assincorna via Celery/Redis.

## Visao geral

- `usuarios`: cadastro de usuarios da plataforma.
- `execucoes`: metadados de cada rodada de otimizacao.
- `resultados`: uma linha por (execucao, cliente).
- `execucao_mais_recente`: view da ultima execucao concluida por usuario.
- `resultados_ultima_execucao`: view dos resultados da ultima execucao por usuario.
- `dashboard_execucao`: materialized view com metricas agregadas.

## Tabela `usuarios`

Campos principais:
- `usuario_id`: chave primaria.
- `nome`, `email`: identificacao do usuario.
- `criado_em`: timestamp de criacao.

## Tabela `execucoes`

Registra a execucao e a vinculacao com Celery.

Campos principais:
- `execucao_id`: chave primaria.
- `usuario_id`: dono da execucao.
- `task_id`: id da task no Celery (para consulta/revogacao).
- `queue`: fila utilizada (default `otimizacao`).
- `parametros`: JSON com parametros da execucao.
- `base_origem`, `base_hash`: rastreio de base.
- `status`: estado da execucao.
- Timeline:
  - `timestamp_enfileirado`
  - `timestamp_inicio`
  - `timestamp_fim`

Status suportados:
- `em_fila`
- `em_execucao`
- `concluida`
- `falhou`
- `revogada`

Regras importantes:
- Apenas uma execucao ativa por usuario (status `em_fila` ou `em_execucao`).
- `timestamp_inicio` >= `timestamp_enfileirado`.
- `timestamp_fim` >= `timestamp_inicio`.
- Ao concluir, `valor_objetivo_lp` e `lucro_total_realizado` devem existir.

## Tabela `resultados`

Uma linha por cliente na execucao.

Campos principais:
- `execucao_id`, `cliente_id`: chave primaria composta.
- Snapshot dos atributos do LP: `pd_original`, `pd_recalibrada`, `faixa_pd`,
  `alpha`, `lgd`, `retorno_esperado`, `pi_unit`, `p`.
- Decisao final: `l_otimo_lp`, `l_final`, `lucro_lp`, `lucro_realizado`.
- Aprovação: `elegivel`, `aprovado`, `motivo_rejeicao`.

## Views

- `execucao_mais_recente`: ultima execucao concluida por usuario.
- `resultados_ultima_execucao`: resultados vinculados a `execucao_mais_recente`.

## Materialized view `dashboard_execucao`

Metricas agregadas por execucao:
- volumes, taxa de aprovacao, exposicao total, limite medio, PD medio.
- deve ser atualizada com:
  - `REFRESH MATERIALIZED VIEW CONCURRENTLY dashboard_execucao;`

## Relacao com Celery/Redis

- O backend enfileira o job e grava `task_id` em `execucoes`.
- O worker atualiza `status` e timestamps conforme o ciclo da task.
- O Redis guarda o estado temporario; o Postgres mantem historico e auditoria.

## Arquivo de schema

- [apps/db/schema.sql](apps/db/schema.sql)
