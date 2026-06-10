# Fluxo E2E: Upload de arquivo próprio + Otimização

Guia passo a passo para enviar uma base de clientes própria e executar o solver de limite de crédito (Simplex).

---

## Pré-requisitos

- API rodando (ex: `http://localhost:8001`)
- PostgreSQL, Redis e MinIO operacionais (via `docker-compose up`)

---

## 1. Criar usuário

Registra um usuário na plataforma. Necessário apenas uma vez.

```
POST /api/v1/users
```

### Parâmetros obrigatórios

| Campo   | Tipo   | Descrição                |
|---------|--------|--------------------------|
| `nome`  | string | Nome do usuário          |
| `email` | string | E-mail (deve ser único)  |

### Exemplo de request

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com"
}
```

### Retorno (`201 Created`)

```json
{
  "usuario_id": 1,
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "criado_em": "2026-06-07T21:00:00Z"
}
```

> Guarde o `usuario_id` — ele será usado em todos os passos seguintes.

---

## 2. Solicitar URL de upload (presigned)

Gera uma URL temporária para enviar o arquivo diretamente ao MinIO/S3.

```
POST /api/v1/uploads/presign
```

### Parâmetros obrigatórios

| Campo          | Tipo   | Descrição                                      |
|----------------|--------|------------------------------------------------|
| `usuario_id`   | int    | ID do usuário criado no passo 1                |
| `file_name`    | string | Nome do arquivo (extensão `.csv` ou `.parquet`) |
| `content_type` | string | `text/csv` ou `application/vnd.apache.parquet`  |
| `size_bytes`   | int    | Tamanho do arquivo em bytes                     |

### Exemplo de request

```json
{
  "usuario_id": 1,
  "file_name": "base_clientes.csv",
  "content_type": "text/csv",
  "size_bytes": 5242880
}
```

### Retorno (`201 Created`)

```json
{
  "file_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "upload_url": "http://minio:9000/uploads/1/a1b2c3d4-e5f6-7890-abcd-ef1234567890.csv?...",
  "storage_bucket": "uploads",
  "storage_key": "uploads/1/a1b2c3d4-e5f6-7890-abcd-ef1234567890.csv",
  "expires_in": 900
}
```

> O `file_id` (UUID) é necessário nos passos seguintes. A `upload_url` expira em 900s (15 min).

---

## 3. Enviar o arquivo para o storage

Faça um PUT diretamente na `upload_url` retornada.

```
PUT <upload_url>
```

### Headers obrigatórios

| Header         | Valor                  |
|----------------|------------------------|
| `Content-Type` | mesmo do `presign`     |

### Exemplo com cURL

```bash
curl -X PUT "<upload_url>" \
  -H "Content-Type: text/csv" \
  --data-binary @base_clientes.csv
```

### Retorno

`200 OK` — corpo vazio.

---

## 4. Confirmar e validar o upload

O backend valida o formato (CSV ou Parquet) e o tamanho do arquivo no storage.

```
POST /api/v1/uploads/confirm
```

### Parâmetros obrigatórios

| Campo        | Tipo   | Descrição                        |
|--------------|--------|----------------------------------|
| `usuario_id` | int    | ID do usuário                    |
| `file_id`    | string | UUID recebido no passo 2         |

### Exemplo de request

```json
{
  "usuario_id": 1,
  "file_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

### Retorno (`200 OK`)

```json
{
  "file_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "usuario_id": 1,
  "status": "validated",
  "file_name": "base_clientes.csv",
  "content_type": "text/csv",
  "size_bytes": 5242880,
  "storage_bucket": "uploads",
  "storage_key": "uploads/1/a1b2c3d4-e5f6-7890-abcd-ef1234567890.csv",
  "file_format": "csv",
  "validation_error": null,
  "created_at": "2026-06-07T21:01:00Z",
  "updated_at": "2026-06-07T21:01:05Z"
}
```

> O `status` precisa ser `"validated"` para prosseguir. Se for `"rejected"`, verifique `validation_error`.

---

## 5. Enfileirar a otimização

Dispara o processamento assíncrono. O worker executa o pipeline completo:
`preprocess → build_lp → simplex → postprocess`.

```
POST /api/v1/optimize
```

### Parâmetros obrigatórios

| Campo         | Tipo   | Descrição                                       |
|---------------|--------|-------------------------------------------------|
| `usuario_id`  | int    | ID do usuário                                   |
| `dataset`     | string | Deve ser `"file"`                               |
| `file_id`     | string | UUID do upload validado                         |
| `lgd`         | float  | Loss Given Default (0–1)                        |
| `pd_ref`      | float  | Teto de PD média da carteira (0–1)              |
| `pd_fin_ref`  | float  | Teto de PD financeira ponderada (0–1)           |

### Parâmetros opcionais

| Campo   | Tipo   | Descrição                                       |
|---------|--------|-------------------------------------------------|
| `limit` | int    | Limitar número de clientes processados          |

### Exemplo de request

```json
{
  "usuario_id": 1,
  "dataset": "file",
  "file_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "lgd": 0.80,
  "pd_ref": 0.08,
  "pd_fin_ref": 0.02
}
```

### Retorno (`202 Accepted`)

```json
{
  "task_id": "f7e6d5c4-b3a2-1098-fedc-ba9876543210"
}
```

> O `task_id` (UUID do Celery) é usado para acompanhar o progresso.

---

## 6. Acompanhar o status da task

Faça polling deste endpoint até o status ser `SUCCESS` ou `FAILURE`.

```
GET /api/v1/optimize/tasks/{task_id}
```

### Exemplo

```
GET /api/v1/optimize/tasks/f7e6d5c4-b3a2-1098-fedc-ba9876543210
```

### Retorno (`200 OK`) — em execução

```json
{
  "task_id": "f7e6d5c4-b3a2-1098-fedc-ba9876543210",
  "status": "STARTED",
  "result": null,
  "error": null
}
```

### Retorno (`200 OK`) — concluída com sucesso

```json
{
  "task_id": "f7e6d5c4-b3a2-1098-fedc-ba9876543210",
  "status": "SUCCESS",
  "result": {
    "summary": {
      "status": "APROVADA",
      "total_clientes": 100,
      "aprovados": 72,
      "recusados": 28,
      "pd_media": 0.0572,
      "valor_objetivo": 84231.5
    },
    "clients": [
      {
        "token": "8774592",
        "PD": 0.022,
        "p": 0.608,
        "C": 150.0,
        "pi_unit": 0.281,
        "L_star": 150.0,
        "status": "ACEITO",
        "motivo": "Aprovado (L_star >= L_min)"
      }
    ]
  },
  "error": null
}
```

### Retorno (`200 OK`) — falha

```json
{
  "task_id": "f7e6d5c4-b3a2-1098-fedc-ba9876543210",
  "status": "FAILURE",
  "result": null,
  "error": "Erro ao processar a base de entrada"
}
```

> O backend também atualiza a tabela `execucoes` no PostgreSQL automaticamente com o status mapeado: `em_fila`, `em_execucao`, `concluida`, `falhou` ou `revogada`.

---

## 7. Consultar resultados detalhados

Após a conclusão, os resultados estão persistidos no banco. Primeiro descubra o `execucao_id`:

```
GET /api/v1/users/{usuario_id}/latest-execution
```

Depois liste os resultados:

```
GET /api/v1/executions/{execucao_id}/results?usuario_id=1
```

### Retorno (`200 OK`)

```json
[
  {
    "execucao_id": 1,
    "cliente_id": "8774592",
    "pd_original": 0.815,
    "pd_recalibrada": 0.2857,
    "faixa_pd": "alta",
    "alpha": 0.3,
    "lgd": 0.80,
    "retorno_esperado": null,
    "pi_unit": 0.281,
    "p": 0.608,
    "l_otimo_lp": 150.0,
    "l_final": 150.0,
    "lucro_lp": 25.63,
    "lucro_realizado": 25.63,
    "elegivel": true,
    "aprovado": true,
    "motivo_rejeicao": null
  }
]
```

### Filtros disponíveis

| Endpoint                                                     | Descrição                    |
|--------------------------------------------------------------|------------------------------|
| `GET /.../approved-results?usuario_id=1`                     | Apenas aprovados             |
| `GET /.../rejected-results?usuario_id=1`                     | Apenas recusados             |
| `GET /.../results/{cliente_id}?usuario_id=1`                 | Resultado de um cliente      |

---

## 8. Exportar resultados

```
GET /api/v1/executions/{execucao_id}/export/csv?usuario_id=1
GET /api/v1/executions/{execucao_id}/export/xlsx?usuario_id=1
GET /api/v1/executions/{execucao_id}/export/approved/csv?usuario_id=1
```

Retorna o arquivo para download (`Content-Disposition: attachment`).

---

## 9. Dashboard consolidado

```
GET /api/v1/dashboard?usuario_id=1
GET /api/v1/dashboard/latest?usuario_id=1
GET /api/v1/dashboard/executions/{execucao_id}?usuario_id=1
```

### Retorno (`200 OK`)

```json
{
  "execucao_id": 1,
  "usuario_id": 1,
  "timestamp_inicio": "2026-06-07T21:02:00Z",
  "valor_objetivo_lp": 84231.5,
  "lucro_total_realizado": 79812.3,
  "custo_pos_processamento": 4419.2,
  "total_clientes": 100,
  "total_aprovados": 72,
  "total_rejeitados": 28,
  "taxa_aprovacao_pct": 72.0,
  "exposicao_total": 425000.0,
  "limite_medio": 5902.78,
  "pd_media_carteira": 0.0572
}
```

---

## Estrutura esperada do arquivo de entrada

O arquivo (CSV ou Parquet) deve conter as seguintes colunas:

| Coluna                        | Tipo   | Obrigatória | Descrição                                   |
|-------------------------------|--------|-------------|---------------------------------------------|
| `token`                       | int    | Sim         | Identificador único do cliente              |
| `pd_produto`                  | float  | Sim         | PD bruta do cliente (0–1)                   |
| `score_propensao_contrato`    | float  | Sim         | Probabilidade de contratar (0–1 ou 0–1000)  |
| `capacidade_pagamento`        | float  | Sim*        | Capacidade de pagamento do cliente          |
| `delta_capacidade_pagamento`  | float  | Sim*        | Alternativa à `capacidade_pagamento`        |
| `flag_filtros`                | int    | Não         | Flag de inelegibilidade (0 ou 1)            |

*`capacidade_pagamento` ou `delta_capacidade_pagamento` — ao menos uma deve existir.

> A flag_filtros **não** é aplicada no pipeline atual da main branch (apenas no CLI com `--flag_enabled`). Se a coluna existir, clientes com `flag_filtros=1` ainda passam pelo solver; a rejeição por inelegibilidade ocorre apenas nos demais filtros (retorno esperado negativo, pós-processamento).

---

## Exemplo de linha CSV

```csv
token,pd_produto,score_propensao_contrato,capacidade_pagamento,flag_filtros
8774592,0.815,0.608,150.0,0
3860107,0.798,0.281,25.0,0
9232428,0.623,0.339,3150.0,0
```

---

## Fluxo completo (resumo)

```
1. POST /api/v1/users                     → usuario_id
2. POST /api/v1/uploads/presign           → file_id + upload_url
3. PUT  <upload_url>                      → arquivo no MinIO/S3
4. POST /api/v1/uploads/confirm           → status=validated
5. POST /api/v1/optimize (dataset=file)   → task_id
6. GET  /api/v1/optimize/tasks/{task_id}  → status=SUCCESS
7. GET  /api/v1/executions/{id}/results   → resultados por cliente
8. GET  /api/v1/executions/{id}/export/csv → download CSV
```

---

## Endpoints auxiliares

| Método | Endpoint                              | Descrição                          |
|--------|---------------------------------------|------------------------------------|
| GET    | `/health`                             | Healthcheck da API                 |
| GET    | `/api/v1/optimize/defaults`           | Parâmetros padrão do algoritmo     |
| DELETE | `/api/v1/optimize/tasks/{task_id}`    | Revogar task pendente              |
| POST   | `/api/v1/optimize/queue/pause`        | Pausar fila de processamento       |
| POST   | `/api/v1/optimize/queue/resume`       | Retomar fila de processamento      |
