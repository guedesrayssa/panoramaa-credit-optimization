# Fila de requisicoes (execucao assincrona)

Este documento descreve a logica atual de execucao assincrona do solver via Celery e Redis, sem endpoints HTTP.

## Visao geral do fluxo atual

1. O backend (ou qualquer produtor) publica uma mensagem na fila `otimizacao` do Redis.
2. O worker Celery consome a mensagem e executa o pipeline completo do solver.
3. O resultado retorna como um dict JSON-safe (summary + clients), pronto para persistencia ou resposta.

A fila e o broker sao configurados no worker via `REDIS_URL`.

## Componentes e responsabilidades

- Worker Celery: [apps/algoritmo/worker.py](apps/algoritmo/worker.py)
  - Configura o broker/backend.
  - Define a fila padrao `otimizacao`.
  - Garante o registro das tasks na inicializacao.

- Task principal: [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py)
  - `run_optimization_task`: ponto de entrada da fila.
  - `_run_optimization`: executa preprocess -> LP -> simplex -> postprocess.
  - Retorna um payload JSON com `summary` e `clients`.

- Pipeline de negocio (funcoes do solver):
  - Preprocessamento: [apps/algoritmo/preprocess.py](apps/algoritmo/preprocess.py)
  - Montagem do LP: [apps/algoritmo/lp_builder.py](apps/algoritmo/lp_builder.py)
  - Solver Simplex: [apps/algoritmo/algoritmo_simplex.py](apps/algoritmo/algoritmo_simplex.py)
  - Pos-processamento: [apps/algoritmo/postprocess.py](apps/algoritmo/postprocess.py)

## Payload esperado pela fila

A task aceita um dicionario com os campos abaixo (todos opcionais):

- `dataset`: "mock" ou "file". Default: "mock".
- `data_path`: caminho do parquet quando `dataset == "file"` (se nao vier, usa `DATA_PATH`).
- `limit`: inteiro para limitar o numero de linhas.
- `params`: sobrescreve os parametros globais.

Exemplo:

```json
{
  "dataset": "file",
  "data_path": "/dados/base_ref_M2_v2.parquet",
  "limit": 500,
  "params": {
    "r": 0.0175,
    "u": 0.75,
    "lgd": 0.8,
    "T": 12,
    "l_min": 200,
    "l_max": 25000,
    "pd_fin_ref": 0.02,
    "pd_ref": 0.08
  }
}
```

## Resultado retornado

A task retorna um dict no formato:

```json
{
  "summary": {
    "status": "APROVADA",
    "total_clientes": 1000,
    "aprovados": 901,
    "recusados": 99,
    "pd_media": 0.03421,
    "valor_objetivo": 1234567.89
  },
  "clients": [
    {
      "token": "...",
      "PD": 0.03,
      "p": 0.7,
      "C": 1500.0,
      "pi_unit": 0.0123,
      "L_star": 1200.0,
      "status": "ACEITO",
      "motivo": "Aprovado (L_star >= L_min)"
    }
  ]
}
```

## Onde implementar mudancas de negocio

- Regras de elegibilidade, recalibracao e calculo de `alpha`:
  - Ajustar em [apps/algoritmo/preprocess.py](apps/algoritmo/preprocess.py).

- Restricoes do LP e funcao objetivo:
  - Ajustar em [apps/algoritmo/lp_builder.py](apps/algoritmo/lp_builder.py).

- Regras de pos-processamento (piso, arredondamento, corte por PD):
  - Ajustar em [apps/algoritmo/postprocess.py](apps/algoritmo/postprocess.py).

- Parametros globais default (r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref):
  - Ajustar em [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py) na funcao `_get_params`.

## Onde implementar novas funcionalidades

- Persistencia no banco (execucoes/resultados):
  - Adicionar uma camada de escrita no inicio/fim da task em [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py).

- Status e progresso:
  - Usar estados do Celery (STARTED/SUCCESS/FAILURE) e atualizar metadados na task.

- Multiplas filas ou prioridades:
  - Ajustar `task_default_queue` e rotas do Celery em [apps/algoritmo/worker.py](apps/algoritmo/worker.py).

- Validacao do payload:
  - Implementar validacao no inicio de `_run_optimization` em [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py).
