# Fila de requisicoes (execucao assincrona)

Este documento descreve a logica atual de execucao assincrona do solver via Celery e Redis, sem endpoints HTTP.
As rotas abaixo expõem controle de fila e status das tasks.

Introducao da funcionalidade de upload:
- O objetivo e aceitar arquivos grandes sem gravacao local no backend.
- O frontend envia o arquivo direto para o storage (MinIO) usando URL pre-assinada.
- O backend valida tamanho/formato e so entao enfileira a execucao.

## Visao geral do fluxo atual

1. O backend (ou qualquer produtor) publica uma mensagem na fila `otimizacao` do Redis.
2. O worker Celery consome a mensagem e executa o pipeline completo do solver.
3. O resultado retorna como um dict JSON-safe (summary + clients), pronto para persistencia ou resposta.

A fila e o broker sao configurados no worker via `REDIS_URL`.

## Rotas de controle da fila (backend)

- `POST /api/v1/optimize` -> enfileira a otimizacao (retorna `task_id`).
- `GET /api/v1/optimize/tasks/{task_id}` -> consulta status/resultados da task.
- `DELETE /api/v1/optimize/tasks/{task_id}` -> revoga a task (parametro `terminate=true` opcional).
- `POST /api/v1/optimize/queue/pause` -> pausa o consumo da fila `otimizacao`.
- `POST /api/v1/optimize/queue/resume` -> retoma o consumo da fila `otimizacao`.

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
- `data_path`: caminho do parquet quando `dataset == "file"` (legado, usa `DATA_PATH`).
- `file_bucket`, `file_key`, `file_format`: referencia ao arquivo no storage (fluxo recomendado).
- `limit`: inteiro para limitar o numero de linhas.
- `params`: sobrescreve os parametros globais.

Exemplo:

```json
{
  "dataset": "file",
  "file_bucket": "uploads",
  "file_key": "uploads/1/8d9a1d3f-7b5c-4b66-94f3-0241a6c2f8f1.parquet",
  "file_format": "parquet",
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

### Plano de implementacao (frontend + upload sem disco local)

- Objetivo: permitir upload de arquivos grandes sem salvar em disco local do backend.
- Foco de validacao: tamanho maximo do arquivo + formato valido (CSV/Parquet).

Fluxo sugerido:

1. O frontend solicita ao backend uma URL pre-assinada de upload.
2. O backend valida metadados (tamanho maximo e tipo) e retorna a URL.
3. O frontend faz upload direto para o storage com a URL temporaria.
4. O frontend confirma o upload e envia apenas o `file_id` para a rota de execucao.
5. A execucao le o arquivo direto do storage, sem path local.

Importancia desses passos:
- O backend valida tamanho antes de emitir a URL, evitando uploads grandes.
- A confirmacao garante que o arquivo enviado e realmente CSV/Parquet.
- A fila recebe apenas metadados do storage, reduzindo acoplamento ao ambiente.

Rotas minimas sugeridas:

- `POST /api/v1/uploads/presign` -> gera URL pre-assinada (valida tamanho/tipo).
- `POST /api/v1/uploads/confirm` -> confirma upload e registra metadados.
- `POST /api/v1/optimize` -> recebe `file_id` (ou `dataset=mock`).

Validacoes recomendadas:

- Tamanho maximo (ex: 100 MB) validado no backend e no frontend.
- Tipo permitido (CSV/Parquet) checado por extensao + `content-type`.

### Estado atual (implementado)

- Upload via MinIO com URL pre-assinada.
- Validacao de tamanho e formato no backend (`uploads/confirm`).
- `dataset="file"` usa `file_id` e metadados do storage na fila.
- Worker consome `file_bucket`/`file_key` e le o CSV/Parquet do storage.

Pontos de impacto positivo:
- Escala melhor com arquivos grandes (sem upload para o backend).
- Reduz uso de disco local e riscos de gargalo.
- Melhora a seguranca (URL temporaria e escopo por arquivo).
- Mantem a fila e o worker desacoplados do frontend.

Variaveis de ambiente relevantes (apps/.env):

- `STORAGE_ENDPOINT_URL`, `STORAGE_PUBLIC_ENDPOINT_URL`
- `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY`, `STORAGE_BUCKET`
- `UPLOAD_MAX_MB`, `PRESIGN_EXPIRATION_SECONDS`

- Persistencia no banco (execucoes/resultados):
  - Adicionar uma camada de escrita no inicio/fim da task em [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py).

- Status e progresso:
  - Usar estados do Celery (STARTED/SUCCESS/FAILURE) e atualizar metadados na task.

- Multiplas filas ou prioridades:
  - Ajustar `task_default_queue` e rotas do Celery em [apps/algoritmo/worker.py](apps/algoritmo/worker.py).

- Validacao do payload:
  - Implementar validacao no inicio de `_run_optimization` em [apps/algoritmo/tasks.py](apps/algoritmo/tasks.py).

## Passo a passo para subir Redis e worker

Os comandos abaixo assumem a pasta `apps/` como diretorio atual.

1. Garanta o `.env` com `REDIS_URL` configurado:

```bash
cat .env
```

2. Suba apenas Redis e o worker:

```bash
docker compose up -d redis worker
```

3. Verifique se estao saudaveis:

```bash
docker compose ps
docker compose logs -f redis
docker compose logs -f worker
```

### Fluxo de funcionamento (Redis e worker)

- Redis:
  - Atua como broker de mensagens e backend de resultados do Celery.
  - Recebe as mensagens publicadas na fila `otimizacao`.
  - Mantem o estado/resultado das tasks enquanto a aplicacao nao persiste no banco.

- Worker Celery:
  - Escuta a fila `otimizacao` no Redis.
  - Ao receber uma mensagem, executa `_run_optimization`.
  - Retorna o resultado (summary + clients) para o backend de resultados do Redis.

### Onde acoplar o produtor

O produtor (backend ou outro servico) deve publicar tasks com o nome
`algoritmo.run_optimization` e o payload descrito acima. Essa integracao
fica do lado do produtor, sem necessidade de alterar o worker.

## Teste rapido da fila (host, sem docker exec)

Este teste dispara duas requisicoes mock simultaneas, simulando usuarios
distintos. Ele assume que Redis e worker ja estao rodando via Docker e que
o Redis esta acessivel em `localhost:6379`.

```bash
cd /home/inteli/Área\ de\ trabalho/projeto/g05/apps
PYTHONPATH=.. REDIS_URL=redis://localhost:6379/0 python - <<'PY'
from apps.algoritmo.worker import celery_app

payload_1 = {"dataset": "mock", "user_id": 101}
payload_2 = {"dataset": "mock", "user_id": 202}

r1 = celery_app.send_task("algoritmo.run_optimization", args=[payload_1], queue="otimizacao")
r2 = celery_app.send_task("algoritmo.run_optimization", args=[payload_2], queue="otimizacao")

print("task_1_id=", r1.id)
print("task_2_id=", r2.id)

res1 = r1.get(timeout=60)
res2 = r2.get(timeout=60)

print("task_1_summary=", res1.get("summary"))
print("task_2_summary=", res2.get("summary"))
PY
```

## Teste automatizado (pytest)

Existe um teste de integracao que dispara duas tasks mock e valida o retorno
como `passed/failed` pelo pytest.

Arquivo: [apps/algoritmo/test_queue_integration.py](apps/algoritmo/test_queue_integration.py)

Como rodar na raiz do projeto(com Redis + worker ativos):

```bash
RUN_CELERY_INTEGRATION=1 pytest apps/algoritmo/test_queue_integration.py -v
```

### O que significa RUN_CELERY_INTEGRATION=1

Essa variavel de ambiente serve como "chave de seguranca" para evitar
execucao acidental do teste de integracao. Quando ela nao esta definida,
o teste faz `skip` automaticamente.

### Rodar todos os testes de integracao

```bash
RUN_CELERY_INTEGRATION=1 pytest -m integration -v
```

### Teste e2e de upload + fila (MinIO)

Arquivo: [apps/backend/tests/test_upload_integration.py](apps/backend/tests/test_upload_integration.py)

Como rodar (MinIO + backend + worker ativos):

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

O que o teste valida:
1) Cria usuario.
2) Gera URL pre-assinada.
3) Faz upload do CSV no MinIO.
4) Confirma e valida o arquivo.
5) Enfileira a otimizacao e aguarda `SUCCESS`.

Evidencia (ultimo run local):

```text
============================= test session starts ==============================
platform linux -- Python 3.11.15, pytest-9.0.3, pluggy-1.6.0 -- /home/inteli/miniconda3/envs/inteliM6/bin/python
cachedir: .pytest_cache
rootdir: /home/inteli/Área de trabalho/projeto/g05
configfile: pytest.ini
plugins: anyio-4.13.0
collected 1 item

apps/backend/tests/test_upload_integration.py::test_upload_to_minio_and_optimize PASSED

============================== 1 passed in 1.25s ===============================
```

### Testes unitarios (rotas de fila)

```bash
/home/inteli/miniconda3/envs/inteliM6/bin/python -m pytest apps/backend/tests/test_optimize.py -v
```

Evidencia (ultimo run local):

```text
============================= test session starts ==============================
platform linux -- Python 3.11.15, pytest-9.0.3, pluggy-1.6.0 -- /home/inteli/miniconda3/envs/inteliM6/bin/python
cachedir: .pytest_cache
rootdir: /home/inteli/Área de trabalho/projeto/g05
configfile: pytest.ini
plugins: anyio-4.13.0
collected 10 items

apps/backend/tests/test_optimize.py::test_optimize_defaults_returns_all_keys PASSED
apps/backend/tests/test_optimize.py::test_optimize_mock_enqueues_task PASSED
apps/backend/tests/test_optimize.py::test_optimize_file_without_data_path_returns_400 PASSED
apps/backend/tests/test_optimize.py::test_optimize_missing_fields_returns_422 PASSED
apps/backend/tests/test_optimize.py::test_task_status_returns_payload PASSED
apps/backend/tests/test_optimize.py::test_task_status_failed_returns_error PASSED
apps/backend/tests/test_optimize.py::test_task_revoke_returns_ack PASSED
apps/backend/tests/test_optimize.py::test_task_revoke_with_terminate_flag PASSED
apps/backend/tests/test_optimize.py::test_queue_pause_resume PASSED
apps/backend/tests/test_optimize.py::test_queue_pause_resume_with_custom_queue PASSED

============================== 10 passed in 0.28s ==============================
```

### Testes Bruno (health + optimize)

```bash
cd apps/backend/bruno
npx @usebruno/cli run 01-health 02-optimize --env-file environments/local.bru -r
```

Evidencia (ultimo run local):

```text
01-health/health (200 OK) - 10 ms
Tests
  ✓ retorna status 200
  ✓ retorna status ok
02-optimize/defaults (200 OK) - 2 ms
Tests
  ✓ retorna status 200
  ✓ retorna parâmetros padrão
02-optimize/otimizacao-mock (409 Conflict) - 28 ms
Tests
  ✓ retorna status 202 ou 409
  ✓ retorna task_id quando enfileira

📊 Execution Summary
┌───────────────┬──────────────┐
│ Metric        │    Result    │
├───────────────┼──────────────┤
│ Status        │    ✓ PASS    │
├───────────────┼──────────────┤
│ Requests      │ 3 (3 Passed) │
├───────────────┼──────────────┤
│ Tests         │     6/6      │
├───────────────┼──────────────┤
│ Assertions    │     0/0      │
├───────────────┼──────────────┤
│ Duration (ms) │     322      │
└───────────────┴──────────────┘
```

### Testes Celery (integracao Redis + worker)

```bash
RUN_CELERY_INTEGRATION=1 /home/inteli/miniconda3/envs/inteliM6/bin/python -m pytest apps/algoritmo/test_queue_integration.py -v
```

Evidencia (ultimo run local):

```text
============================= test session starts ==============================
platform linux -- Python 3.11.15, pytest-9.0.3, pluggy-1.6.0 -- /home/inteli/miniconda3/envs/inteliM6/bin/python
cachedir: .pytest_cache
rootdir: /home/inteli/Área de trabalho/projeto/g05
configfile: pytest.ini
plugins: anyio-4.13.0
collected 1 item

apps/algoritmo/test_queue_integration.py::test_queue_processes_two_requests PASSED

============================== 1 passed in 0.46s ===============================
```

## Testes das rotas de fila (backend)

Os testes abaixo validam as rotas de enfileiramento, status, revoke e controle
de consumo da fila.

Arquivo: [apps/backend/tests/test_optimize.py](apps/backend/tests/test_optimize.py)

Como rodar:

```bash
pytest apps/backend/tests/test_optimize.py -v
```

### Execucao registrada (ultima rodada)

- Comando: `pytest apps/backend/tests/test_optimize.py -v`
- Resultado: 10 testes aprovados

### Cenarios cobertos (rotas de fila)

- Enfileiramento com payload valido (retorna `task_id`).
- Enfileiramento com `dataset=file` sem `data_path` (retorna 400).
- Payload incompleto (retorna 422).
- Consulta de status com task `SUCCESS` (retorna `result`).
- Consulta de status com task `FAILURE` (retorna `error`).
- Revogacao simples e revogacao com `terminate=true`.
- Pausar e retomar consumo da fila padrao.
- Pausar e retomar consumo de fila customizada.

### Tabela de acompanhamento

| Teste | Endpoint | Cenario | Resultado esperado |
| --- | --- | --- | --- |
| `test_optimize_mock_enqueues_task` | `POST /api/v1/optimize` | enqueue com mock | 202 + `task_id` |
| `test_optimize_file_without_data_path_returns_400` | `POST /api/v1/optimize` | file sem `data_path` | 400 |
| `test_optimize_missing_fields_returns_422` | `POST /api/v1/optimize` | payload incompleto | 422 |
| `test_task_status_returns_payload` | `GET /api/v1/optimize/tasks/{task_id}` | task `SUCCESS` | 200 + `result` |
| `test_task_status_failed_returns_error` | `GET /api/v1/optimize/tasks/{task_id}` | task `FAILURE` | 200 + `error` |
| `test_task_revoke_returns_ack` | `DELETE /api/v1/optimize/tasks/{task_id}` | revoke simples | 200 + `revoked` |
| `test_task_revoke_with_terminate_flag` | `DELETE /api/v1/optimize/tasks/{task_id}` | revoke com `terminate=true` | 200 + `revoked` |
| `test_queue_pause_resume` | `POST /api/v1/optimize/queue/pause|resume` | fila padrao | 200 + `action` |
| `test_queue_pause_resume_with_custom_queue` | `POST /api/v1/optimize/queue/pause|resume` | fila customizada | 200 + `action` |
