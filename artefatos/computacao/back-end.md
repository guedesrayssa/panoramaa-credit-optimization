# Back-end e Otimizador da Aplicação PANORAMA

## 1. Visão geral

&ensp;O back-end do PANORAMA foi implementado em Python com FastAPI e tem como objetivo fornecer as operações necessárias para que o front-end acompanhe execuções de otimização de limite de cartão de crédito, consulte resultados por cliente, visualize métricas agregadas no dashboard e exporte os resultados processados.

&ensp;A API foi construída para ser compatível com o schema PostgreSQL definido em `apps/db/schema.sql`, sem criar recursos que não existem no banco. Portanto, a implementação atual cobre apenas as entidades reais do sistema:

- `usuarios`
- `execucoes`
- `resultados`
- `execucao_mais_recente`
- `resultados_ultima_execucao`
- `dashboard_execucao`

&ensp;O back-end também contém uma primeira integração com o serviço de otimização. Nesta versão, o solver real ainda não foi acoplado à API de execução principal; por isso, o serviço `optimization_service.py` retorna resultados mockados no mesmo formato da tabela `resultados`. Essa decisão permite testar o fluxo completo de criação de execução, persistência dos resultados, atualização das métricas e consulta pelo front-end antes da integração definitiva com o algoritmo.

## 2. Estrutura de pastas

&ensp;A implementação do back-end está localizada em `apps/backend`, seguindo a estrutura modular já existente no projeto:

```text
apps/
  backend/
    main.py
    core/
      config.py
      database.py
      logging.py
    schemas/
      common.py
      dashboard.py
      executions.py
      exports.py
      health.py
      optimize.py
      results.py
      users.py
    routers/
      dashboard.py
      executions.py
      exports.py
      health.py
      optimize.py
      results.py
      users.py
    services/
      dashboard_service.py
      execution_service.py
      export_service.py
      optimization_service.py
      optimizer.py
      result_service.py
    repositories/
      dashboard_repository.py
      execution_repository.py
      result_repository.py
      user_repository.py
    tests/
      test_health.py
      test_optimize.py
```

&ensp;A separação em camadas foi feita para reduzir acoplamento:

- `routers`: definem os endpoints HTTP.
- `schemas`: validam entradas e saídas com Pydantic.
- `services`: concentram regras de negócio e orquestração.
- `repositories`: concentram consultas SQL e acesso ao PostgreSQL.
- `core`: contém configurações, conexão com banco e logging.

## 3. Banco de dados e persistência

&ensp;A API utiliza PostgreSQL/Supabase por meio de `asyncpg`. A conexão é inicializada no ciclo de vida da aplicação em `apps/backend/main.py`, e as rotas que dependem de banco recebem uma conexão via dependência `get_connection`.

&ensp;As variáveis de ambiente aceitas para configurar o banco são:

```env
DATABASE_URL=postgresql://usuario:senha@host:5432/postgres
POSTGRES_DSN=postgresql://usuario:senha@host:5432/postgres
SUPABASE_DB_URL=postgresql://usuario:senha@host:5432/postgres
```

&ensp;Basta definir uma delas. Caso nenhuma esteja configurada, o endpoint `/health` continua disponível, mas as rotas que dependem do banco retornam erro `503 Service Unavailable`.

## 4. Segurança e isolamento entre usuários

&ensp;Nesta versão, ainda não há autenticação por token ou sessão. O isolamento de dados é feito exigindo `usuario_id` nas operações em que existe risco de vazamento entre usuários.

&ensp;As principais regras implementadas são:

- Consultas por execução sempre validam `execucao_id` junto com `usuario_id`.
- Resultados de uma execução só são retornados se a execução pertencer ao usuário informado.
- A view `execucao_mais_recente` é sempre filtrada por `usuario_id`.
- A view `resultados_ultima_execucao` é filtrada indiretamente pela execução associada ao `usuario_id`.
- Antes de criar uma nova execução, o back-end verifica se o usuário já possui execução com status `em_execucao`.
- Caso exista execução ativa para o mesmo usuário, a API retorna `409 Conflict`.

## 5. Fluxo de execução da otimização

&ensp;O endpoint `POST /api/v1/executions` executa o fluxo principal do back-end:

1. Valida se o usuário existe.
2. Verifica se já existe execução `em_execucao` para o usuário.
3. Insere uma linha em `execucoes` com status `em_execucao`.
4. Chama `optimization_service.run_optimization()`.
5. Insere as linhas retornadas na tabela `resultados`.
6. Atualiza a execução para `concluida`.
7. Preenche `timestamp_fim`, métricas agregadas, valor objetivo, lucro realizado e tempo de execução.
8. Atualiza a materialized view `dashboard_execucao`.
9. Se houver erro, marca a execução como `falhou` e grava `mensagem_erro`.

&ensp;Na versão atual, o otimizador chamado por esse fluxo retorna dados mockados, mantendo o mesmo formato da tabela `resultados`. Assim, o front-end já consegue consumir o contrato final da API enquanto o solver definitivo é finalizado.

## 6. WebAPI e endpoints

&ensp;A WebAPI do PANORAMA expõe os endpoints necessários para cadastro de usuários, criação e acompanhamento de execuções, consulta de resultados, dashboard e exportação. O prefixo padrão das rotas de negócio é:

```text
http://localhost:8000/api/v1
```

&ensp;A rota de healthcheck fica fora desse prefixo:

```text
http://localhost:8000/health
```

### 6.1 Health

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`GET` | `/health` | Verifica se a API está respondendo | Não

#### `GET /health`

- **Descrição**: retorna o status básico da aplicação.
- **Exemplo de requisição**:

```bash
curl http://localhost:8000/health
```

- **Exemplo de resposta (200)**:

```json
{
  "status": "ok"
}
```

### 6.2 Usuários

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`POST` | `/api/v1/users` | Cria um usuário | Não
`GET` | `/api/v1/users/{user_id}` | Busca usuário por ID | Não
`GET` | `/api/v1/users/by-email/{email}` | Busca usuário por e-mail | Não
`GET` | `/api/v1/users/{user_id}/latest-execution` | Busca a última execução concluída do usuário | Pela URL
`GET` | `/api/v1/users/{user_id}/latest-results` | Lista resultados da última execução concluída do usuário | Pela URL

#### `POST /api/v1/users`

- **Descrição**: cria um novo usuário na tabela `usuarios`.
- **Body**:

```json
{
  "nome": "Joana Silva",
  "email": "joana@example.com"
}
```

- **Resposta (201)**:

```json
{
  "usuario_id": 1,
  "nome": "Joana Silva",
  "email": "joana@example.com",
  "criado_em": "2026-05-25T15:30:00Z"
}
```

- **Erro comum**:

```json
{
  "detail": "Email ja cadastrado."
}
```

#### `GET /api/v1/users/{user_id}/latest-results`

- **Descrição**: retorna os resultados da última execução concluída do usuário, usando a view `resultados_ultima_execucao` filtrada pela execução pertencente ao usuário.
- **Query params**:

Parâmetro | Tipo | Obrigatório | Descrição
----------|------|-------------|----------
`limit` | inteiro | Não | Limite de resultados. Padrão: `100`
`offset` | inteiro | Não | Deslocamento para paginação. Padrão: `0`

### 6.3 Execuções

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`POST` | `/api/v1/executions` | Cria e executa uma otimização | No body
`GET` | `/api/v1/executions` | Lista execuções de um usuário | Query param
`GET` | `/api/v1/executions/{execution_id}` | Busca execução específica | Query param
`GET` | `/api/v1/executions/{execution_id}/status` | Consulta status de execução | Query param
`POST` | `/api/v1/executions/{execution_id}/complete` | Marca execução como concluída | No body
`POST` | `/api/v1/executions/{execution_id}/fail` | Marca execução como falha | No body
`DELETE` | `/api/v1/executions/{execution_id}` | Remove uma execução | Query param

#### `POST /api/v1/executions`

- **Descrição**: cria uma execução, chama o serviço de otimização, salva resultados e conclui a execução.
- **Body**:

```json
{
  "usuario_id": 1,
  "parametros": {
    "mock_total_clientes": 10,
    "lgd": 0.8
  },
  "base_origem": "base_ref_M2_v2.parquet",
  "base_hash": "sha256-exemplo"
}
```

- **Resposta (201)**:

```json
{
  "execucao_id": 10,
  "usuario_id": 1,
  "timestamp_inicio": "2026-05-25T15:30:00Z",
  "timestamp_fim": "2026-05-25T15:30:01Z",
  "status": "concluida",
  "parametros": {
    "mock_total_clientes": 10,
    "lgd": 0.8
  },
  "base_origem": "base_ref_M2_v2.parquet",
  "base_hash": "sha256-exemplo",
  "num_clientes_entrada": 10,
  "num_clientes_elegiveis": 10,
  "num_clientes_aprovados": 3,
  "tempo_execucao_seg": "0.01",
  "valor_objetivo_lp": "123.4500",
  "lucro_total_realizado": "100.0000",
  "mensagem_erro": null
}
```

- **Resposta quando já existe execução ativa (409)**:

```json
{
  "detail": "Usuario ja possui execucao em_execucao."
}
```

#### `GET /api/v1/executions`

- **Descrição**: lista execuções de um usuário.
- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/executions?usuario_id=1&limit=20&offset=0"
```

#### `POST /api/v1/executions/{execution_id}/fail`

- **Descrição**: marca uma execução como falha e registra a mensagem de erro.
- **Body**:

```json
{
  "usuario_id": 1,
  "mensagem_erro": "Erro ao processar a base de entrada"
}
```

### 6.4 Resultados

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`GET` | `/api/v1/executions/{execution_id}/results` | Lista resultados da execução | Query param
`GET` | `/api/v1/executions/{execution_id}/results/{client_id}` | Busca resultado de um cliente | Query param
`GET` | `/api/v1/executions/{execution_id}/approved-results` | Lista resultados aprovados | Query param
`GET` | `/api/v1/executions/{execution_id}/rejected-results` | Lista resultados rejeitados | Query param

#### `GET /api/v1/executions/{execution_id}/results`

- **Descrição**: retorna os resultados de uma execução, com paginação.
- **Query params**:

Parâmetro | Tipo | Obrigatório | Descrição
----------|------|-------------|----------
`usuario_id` | inteiro | Sim | Usuário dono da execução
`limit` | inteiro | Não | Limite de resultados. Padrão: `100`
`offset` | inteiro | Não | Deslocamento para paginação. Padrão: `0`

- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/executions/10/results?usuario_id=1&limit=100&offset=0"
```

- **Resposta (200)**:

```json
[
  {
    "execucao_id": 10,
    "cliente_id": "CLI-00001",
    "pd_original": "0.02000000",
    "pd_recalibrada": "0.02500000",
    "faixa_pd": "baixa",
    "alpha": "1.000000",
    "lgd": "0.80",
    "retorno_esperado": "0.1200",
    "pi_unit": "0.03200000",
    "p": "0.75000000",
    "l_otimo_lp": "2500.0000",
    "l_final": "2500.00",
    "lucro_lp": "60.0000",
    "lucro_realizado": "60.0000",
    "elegivel": true,
    "aprovado": true,
    "motivo_rejeicao": null
  }
]
```

### 6.5 Dashboard

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`GET` | `/api/v1/dashboard` | Lista métricas agregadas de execuções | Query param
`GET` | `/api/v1/dashboard/latest` | Retorna dashboard da execução mais recente | Query param
`GET` | `/api/v1/dashboard/executions/{execution_id}` | Retorna dashboard de uma execução | Query param

#### `GET /api/v1/dashboard/latest`

- **Descrição**: retorna as métricas agregadas mais recentes de um usuário a partir da materialized view `dashboard_execucao`.
- **Exemplo**:

```bash
curl "http://localhost:8000/api/v1/dashboard/latest?usuario_id=1"
```

- **Resposta (200)**:

```json
{
  "execucao_id": 10,
  "usuario_id": 1,
  "timestamp_inicio": "2026-05-25T15:30:00Z",
  "valor_objetivo_lp": "123.4500",
  "lucro_total_realizado": "100.0000",
  "custo_pos_processamento": "23.4500",
  "total_clientes": 10,
  "total_aprovados": 3,
  "total_rejeitados": 7,
  "taxa_aprovacao_pct": "30.00",
  "exposicao_total": "12000.00",
  "limite_medio": "4000.00",
  "pd_media_carteira": "0.04000000"
}
```

### 6.6 Exportações

Método | Endpoint | Descrição | Requer `usuario_id`
-------|----------|-----------|-------------------
`GET` | `/api/v1/executions/{execution_id}/export/csv` | Exporta resultados em CSV | Query param
`GET` | `/api/v1/executions/{execution_id}/export/xlsx` | Exporta resultados em XLSX | Query param
`GET` | `/api/v1/executions/{execution_id}/export/approved/csv` | Exporta aprovados em CSV | Query param

#### `GET /api/v1/executions/{execution_id}/export/csv`

- **Descrição**: gera um arquivo CSV com os resultados da execução.
- **Exemplo**:

```bash
curl -o resultados.csv "http://localhost:8000/api/v1/executions/10/export/csv?usuario_id=1"
```

#### `GET /api/v1/executions/{execution_id}/export/xlsx`

- **Descrição**: gera uma planilha XLSX com os resultados da execução.
- **Exemplo**:

```bash
curl -o resultados.xlsx "http://localhost:8000/api/v1/executions/10/export/xlsx?usuario_id=1"
```

### 6.7 Rotas auxiliares do otimizador

Método | Endpoint | Descrição
-------|----------|----------
`GET` | `/api/v1/optimize/defaults` | Retorna parâmetros padrão do otimizador
`POST` | `/api/v1/optimize` | Executa o pipeline antigo de otimização mock/file

&ensp;Essas rotas já existiam no backend e foram preservadas para manter compatibilidade com os testes e fluxos anteriores do projeto.

## 7. Procedimento para executar a aplicação

### 7.1 Instalação local

&ensp;A partir da raiz do repositório:

```bash
python -m venv apps/backend/.venv
apps/backend/.venv/Scripts/activate
pip install -r apps/backend/requirements.txt
```

&ensp;No Linux/macOS:

```bash
source apps/backend/.venv/bin/activate
```

### 7.2 Subir o banco com Docker

&ensp;O projeto possui um `docker-compose.yml` em `apps/` com PostgreSQL, Redis, backend e worker. Para subir os serviços:

```bash
cd apps
docker compose up --build
```

&ensp;O schema inicial é carregado a partir de:

```text
apps/db/schema.sql
```

### 7.3 Rodar o backend localmente

&ensp;A partir da raiz do repositório:

```bash
uvicorn apps.backend.main:app --reload
```

&ensp;A documentação interativa do FastAPI fica disponível em:

```text
http://localhost:8000/docs
```

### 7.4 Executar testes

&ensp;Os testes do backend podem ser executados com:

```bash
pytest apps/backend/tests -v
```

&ensp;Os testes existentes validam o healthcheck e as rotas legadas do otimizador (`/api/v1/optimize/defaults` e `/api/v1/optimize`).

## 8. Testes e validação

&ensp;A API foi organizada para facilitar testes por camada:

- Rotas FastAPI podem ser testadas com `TestClient`.
- Services podem ser testados com mocks dos repositories.
- Repositories podem ser testados contra um banco PostgreSQL de teste.
- O contrato de resposta é validado pelos schemas Pydantic.

&ensp;Para uma próxima etapa, recomenda-se adicionar testes de integração para:

- criação de usuário;
- criação de execução com resultados mockados;
- bloqueio de execução simultânea por usuário;
- listagem paginada de resultados;
- proteção contra consulta de execução de outro usuário;
- exportação CSV e XLSX.

## 9. Limitações da versão atual

&ensp;A versão atual entrega o primeiro fluxo funcional de backend integrado ao banco, mas ainda possui limitações planejadas:

- O solver real ainda não está acoplado ao endpoint `POST /api/v1/executions`.
- A execução ainda ocorre de forma síncrona dentro da requisição principal.
- Não há autenticação por token; o isolamento é feito por `usuario_id`.
- A materialized view `dashboard_execucao` é atualizada após conclusão ou remoção de execução.
- O serviço de otimização mockado deve ser substituído pelo algoritmo definitivo.

## 10. Otimizador

### 10.1 Formulação matemática

### 10.2 Algoritmo clássico exato implementado

### 10.3 Estrutura de dados de entrada

### 10.4 Estrutura de dados de saída

### 10.5 Procedimento de teste do otimizador

### 10.6 Integração assíncrona com o back-end

## 11. Fila de requisições e execução assíncrona


## 13. Conclusão

&ensp;O back-end do PANORAMA estabelece a base de comunicação entre o front-end, o banco PostgreSQL/Supabase e o futuro otimizador definitivo. A implementação atual já cobre as principais operações necessárias para a interface: usuários, execuções, status, resultados, dashboard e exportações.

&ensp;A arquitetura modular facilita a evolução do projeto, especialmente a substituição do otimizador mockado por um solver real e a adoção de execução assíncrona para evitar bloqueio da aplicação durante processamentos mais longos.
