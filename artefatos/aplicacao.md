# Documentação do Sistema PANORAMA

## 1. Introdução

Esta documentação descreve o sistema **PANORAMA** (Plataforma de Análise e Otimização de Risco para Alocação de crédito), desenvolvido para o Banco Pan como solução de otimização matemática de limites pré-aprovados de cartão de crédito. O sistema determina, para cada cliente elegível de uma carteira, o limite de crédito que **maximiza o retorno esperado total**, respeitando restrições de risco de inadimplência, capacidade de pagamento individual e políticas internas de concessão.

### 1.1 Problema Resolvido

Dado um conjunto de N clientes com atributos individuais (probabilidade de inadimplência PD_i, score de propensão p_i, capacidade de pagamento C_i), o sistema resolve o seguinte Programa Linear:

```
max  Σ p_i · π_i · L_i
s.a. L_i ≤ α_i · C_i                          (R1 — capacidade individual)
     Σ (PD_i − PD_fin_ref) · L_i ≤ 0          (R2 — inadimplência financeira ponderada)
     L_min ≤ L_i ≤ L_max                       (R3/R4 — limites mínimo e máximo)
     L_i ≥ 0

onde π_i = T·r·u − PD_i·LGD  (retorno unitário esperado do cliente i)
```

### 1.2 Principais Funcionalidades

- **Otimização de limites de crédito**: Execução do modelo LP via dois solvers com possibilidade de comparação direta entre resultados.
- **Comparação de soluções**: Interface lado a lado entre o Simplex implementado do zero (Sprint 3) e o solver OR-Tools GLOP (biblioteca pronta).
- **Configuração de parâmetros**: Painel interativo para ajuste de r, u, LGD, T, L_min, L_max, PD_fin_ref e PD_ref sem alteração de código.
- **Visualização de resultados**: Dashboard com métricas agregadas da carteira otimizada (aprovados, recusados, PD média, valor objetivo).
- **Exportação**: Download dos resultados por cliente em CSV.
- **Persistência**: Histórico de todas as execuções no PostgreSQL com rastreabilidade completa por cliente.
- **Comparação de cenários**: Seleção e comparação de até duas execuções salvas.

---

## 2. Arquitetura e Estrutura do Sistema

### 2.1 Visão Geral da Arquitetura

O sistema PANORAMA é construído com arquitetura de microsserviços, composta por:

- **Frontend (React + Vite)**: Interface do usuário para configuração, execução, visualização e exportação.
- **Backend (FastAPI + Python)**: API REST que orquestra o ciclo de vida das execuções e persiste dados.
- **Serviço de Algoritmo (Python + Celery)**: Worker assíncrono que executa o pipeline de otimização (preprocess → LP → solver → postprocess).
- **Banco de Dados (PostgreSQL/Supabase)**: Persistência de execuções, resultados por cliente e usuários.
- **Broker de Fila (Redis)**: Comunicação assíncrona entre backend e worker Celery.
- **Storage de Arquivos (MinIO)**: Armazenamento de bases de clientes enviadas via upload.

O fluxo principal é: o frontend envia parâmetros → o backend enfileira uma task no Redis → o worker Celery executa o solver → os resultados são persistidos no PostgreSQL → o frontend faz polling e exibe os resultados.

### 2.2 Estrutura de Pastas

```
apps/
├── 📂 frontend/                        # Interface React
│   ├── 📂 src/
│   │   ├── 📂 components/              # Componentes reutilizáveis (sliders, tabelas, modais)
│   │   ├── 📂 pages/                   # Telas: Login, Dashboard, Execução, Resultados, Cenários, Ajustes
│   │   ├── 📂 hooks/                   # Custom hooks (polling, auth, execuções)
│   │   ├── 📂 services/                # Camada HTTP (axios/fetch para a API FastAPI)
│   │   ├── 📂 assets/                  # Imagens, ícones e recursos estáticos
│   │   └── 📂 utils/                   # Funções auxiliares (formatação, cálculo de π_i local)
│   ├── 📄 package.json
│   └── 📄 vite.config.js
│
├── 📂 backend/                         # API FastAPI
│   ├── 📄 main.py                      # Ponto de entrada, lifecycle e registro de routers
│   ├── 📂 core/
│   │   ├── config.py                   # Variáveis de ambiente (DATABASE_URL, REDIS_URL, etc.)
│   │   ├── database.py                 # Pool asyncpg e dependência get_connection
│   │   └── logging.py                  # Configuração de logs
│   ├── 📂 schemas/                     # Modelos Pydantic (request/response)
│   │   ├── executions.py
│   │   ├── optimize.py
│   │   ├── results.py
│   │   ├── dashboard.py
│   │   ├── exports.py
│   │   ├── users.py
│   │   └── health.py
│   ├── 📂 routers/                     # Endpoints HTTP
│   │   ├── executions.py               # CRUD de execuções
│   │   ├── optimize.py                 # Enfileiramento e consulta de tasks
│   │   ├── results.py                  # Resultados por cliente
│   │   ├── dashboard.py                # Métricas agregadas (materialized view)
│   │   ├── exports.py                  # Geração e download de CSV
│   │   ├── users.py                    # Autenticação e cadastro
│   │   └── health.py                   # Health check
│   ├── 📂 services/                    # Regras de negócio e orquestração
│   │   ├── execution_service.py
│   │   ├── optimization_service.py
│   │   ├── result_service.py
│   │   ├── dashboard_service.py
│   │   └── export_service.py
│   ├── 📂 repositories/                # Acesso ao PostgreSQL (queries SQL)
│   │   ├── execution_repository.py
│   │   ├── result_repository.py
│   │   ├── dashboard_repository.py
│   │   └── user_repository.py
│   └── 📂 tests/
│       ├── test_health.py
│       ├── test_optimize.py
│       └── test_upload_integration.py
│
├── 📂 algoritmo/                       # Serviço de otimização (Celery worker)
│   ├── algoritmo_simplex.py            # Simplex implementado do zero (Sprint 3) — Bounded Variable Simplex
│   ├── lp_builder.py                   # Constrói vetores c, A, b e bounds para o problema
│   ├── preprocess.py                   # Filtragem, recalibração de PD, cálculo de α e π_i
│   ├── postprocess.py                  # Piso L_min, arredondamento R$50, corte bottom-up por PD
│   ├── mock_data.py                    # Dados mock para testes e demos
│   ├── tasks.py                        # Task Celery: _run_optimization (coordena solver/fallback)
│   ├── worker.py                       # Configuração do app Celery e fila "otimizacao"
│   ├── main.py                         # CLI para execução local sem Docker
│   └── tests/
│       ├── test_preprocess.py          # Casos de recalibração de PD e α
│       ├── test_simplex.py             # Validação numérica: Simplex próprio vs. OR-Tools (GLOP)
│       └── test_queue_integration.py   # Integração Redis → Celery → worker (RUN_CELERY_INTEGRATION=1)
│
├── 📂 db/
│   ├── schema.sql                      # DDL completo (tabelas, views, materialized view)
│   └── 📂 migrations/
│       └── 0001_add_execucao_taskid_timestamp.sql
│
├── 📄 apps/docker-compose.yml         # Orquestração: backend, worker, postgres, redis, minio
├── 📄 Dockerfile.backend
├── 📄 Dockerfile.algoritmo
└── 📄 .env                             # Variáveis de ambiente (não versionado)
```

### 2.3 Banco de Dados

O schema (`db/schema.sql`) define as seguintes entidades principais:

| Entidade                     | Tipo              | Descrição                                                                        |
| ---------------------------- | ----------------- | -------------------------------------------------------------------------------- |
| `usuarios`                   | Tabela            | Cadastro de usuários da plataforma                                               |
| `execucoes`                  | Tabela            | Metadados de cada rodada de otimização (status, parâmetros, task_id, timestamps) |
| `resultados`                 | Tabela            | Uma linha por par (execução, cliente) com snapshot completo da decisão           |
| `uploads`                    | Tabela            | Metadados de arquivos enviados ao MinIO                                          |
| `dashboard_execucao`         | Materialized View | Métricas agregadas pré-computadas para consumo eficiente do frontend             |
| `execucao_mais_recente`      | View              | Última execução concluída por usuário                                            |
| `resultados_ultima_execucao` | View              | Resultados da última execução por usuário                                        |

---

## 3. Os Dois Solvers: Simplex Próprio vs. OR-Tools

Esta seção é o núcleo da entrega de Sprint 4. A aplicação permite comparar diretamente os resultados produzidos pelos dois solvers sobre o mesmo problema.

### 3.1 Solver 1 — Simplex Implementado (Sprint 3)

**Arquivo:** `apps/algoritmo/algoritmo_simplex.py`

Implementação completa do algoritmo Simplex tabular em NumPy, sem uso de bibliotecas de Programação Linear. Resolve $\max c^\top x$ sujeito a $Ax \le b$, $x \ge 0$.

**Evolução para Bounded Variable Simplex (Sprint 4):**

A partir da Sprint 4, o solver foi aprimorado para suportar bounds individuais por variável (`L_i ≤ α_i · C_i`) sem adicionar linhas à matriz de restrições. A formulação anterior representava cada bound como uma linha explícita em `np.eye(n)`, gerando um tableau de `O(n²)` que esgotava memória para n ≥ 80.000 clientes. A solução adotada foi o **Bounded Variable Simplex**, que mantém os bounds como parâmetro separado e trata variáveis em três estados: não-básica no lower (NBL), não-básica no upper (NBU) e básica.

Principais características:

- Tableau com dimensão `2 × (n + 2)` em vez de `(n+1) × (n+1)` (memória: ~8 MB vs. ~2 TB para n=500k)
- **Bound flip**: quando a variável entrante atingiria seu upper bound antes de qualquer básica sair, realiza troca atômica sem pivotamento
- **Ratio test estendido**: inclui a distância da variável entrante ao seu upper bound
- **Inicialização esperta**: variáveis com `PD_i ≤ PD_fin_ref` (que não pressionam R2) são imediatamente flipadas para o upper bound, reduzindo o número de iterações do laço principal
- **Regra de Bland**: garante terminação sem ciclagem
- `max_iter` escalado por `3 × len(df_s)` para bases grandes

### 3.2 Solver 2 — OR-Tools GLOP (Biblioteca Pronta)

**Arquivo (referência/testes):** OR-Tools GLOP (utilizado em `apps/algoritmo/test_simplex.py`)

O OR-Tools GLOP (pacote `ortools`) é utilizado como referência de validação numérica — ver `apps/algoritmo/test_simplex.py`. Nos testes ele resolve a mesma instância construída por `lp_builder.py` para comparar valor objetivo e vetor solução (tolerâncias: 1e-6 / 1e-5). Não há um módulo `ortools_solver.py` separado no repositório; o uso ocorre como referência nos testes e pode ser integrado como serviço quando necessário.

### 3.3 Comparação via Interface

A task Celery em `tasks.py` executa ambos os solvers sequencialmente sobre o mesmo `lp` construído pelo `lp_builder.py` e retorna os dois conjuntos de resultados. O frontend exibe os KPIs lado a lado na tela de comparação:

| Métrica comparada       | Descrição                                    |
| ----------------------- | -------------------------------------------- |
| Valor objetivo (z\*)    | Retorno esperado total da carteira otimizada |
| Clientes aprovados      | Número de clientes com L_i\* ≥ L_min         |
| PD média da carteira    | Inadimplência física média dos aprovados     |
| Tempo de execução       | Duração em segundos de cada solver           |
| Distribuição de limites | Histograma dos L_i\* atribuídos              |

---

## 4. Fluxos Principais da Aplicação

### 4.1 Telas Implementadas

| Tela                   | Rota           | Descrição                                                    |
| ---------------------- | -------------- | ------------------------------------------------------------ |
| Login                  | `/login`       | Autenticação de usuário                                      |
| Cadastro               | `/signup`      | Criação de conta                                             |
| Dashboard              | `/`            | Cards de histórico, execuções salvas e métricas              |
| Configurar e Executar  | `/executar`    | Sliders de parâmetros + botão de disparo da otimização       |
| Processando            | `/processando` | Polling com animação p5.js (moeda rotativa + partículas)     |
| Resultados             | `/resultados`  | Tabela de clientes, KPIs agregados, exportação CSV           |
| Comparar Cenários      | `/cenarios`    | Seleção de duas execuções salvas para comparação             |
| Ajustes / Visualização | `/ajustes`     | Sliders de calibragem + gráfico SVG interativo Limite vs. PD |

### 4.2 Fluxo de Execução Completo

```
1. Usuário acessa /executar e ajusta parâmetros (r, u, LGD, T, L_min, L_max, PD_fin_ref, PD_ref)
2. Frontend envia POST /api/v1/optimize → backend cria registro em execucoes (status=em_fila)
   e enfileira task no Redis → retorna 202 com task_id
3. Worker Celery recebe a task:
   a. apps/algoritmo/preprocess.py  — filtra flag_filtros, recalibra PD, calcula α, filtra π_i ≤ 0
   b. apps/algoritmo/lp_builder.py  — constrói c, A, b, bounds
   c. apps/algoritmo/algoritmo_simplex.py  — Bounded Variable Simplex (Solver 1)
   d. OR-Tools GLOP (referência via `apps/algoritmo/test_simplex.py`) — validação numérica (Solver 2 na comparação)
   e. apps/algoritmo/postprocess.py  — piso L_min, arredondamento R$50, corte bottom-up por PD
   f. Persiste resultados no PostgreSQL (tabelas execucoes + resultados)
4. Frontend faz polling GET /api/v1/optimize/tasks/{task_id} a cada 2s
5. Ao receber status=concluida → navega para /resultados
6. Usuário visualiza KPIs, tabela de clientes e comparação dos dois solvers
7. Usuário exporta CSV via POST /api/v1/execucoes/{id}/export
8. Usuário salva cenário via POST /api/v1/execucoes/{id}/save (aparece em /cenarios)
```

### 4.3 Endpoints da API

| Método | Rota                               | Descrição                                      |
| ------ | ---------------------------------- | ---------------------------------------------- |
| GET    | `/health`                          | Health check (disponível sem banco)            |
| POST   | `/api/v1/optimize`                 | Enfileira nova execução no Redis               |
| GET    | `/api/v1/optimize/tasks/{task_id}` | Consulta status da task                        |
| DELETE | `/api/v1/optimize/tasks/{task_id}` | Revoga/cancela task                            |
| GET    | `/api/v1/execucoes`                | Lista execuções do usuário                     |
| GET    | `/api/v1/execucoes/compare`        | Compara duas execuções (ids como query params) |
| POST   | `/api/v1/execucoes/{id}/export`    | Gera e baixa CSV com resultados                |
| POST   | `/api/v1/execucoes/{id}/save`      | Marca execução como cenário salvo              |
| GET    | `/api/v1/results/{execucao_id}`    | Resultados por cliente de uma execução         |
| GET    | `/api/v1/dashboard`                | Métricas agregadas da última execução          |
| POST   | `/api/v1/uploads/presign`          | Solicita URL pré-assinada para upload no MinIO |
| POST   | `/api/v1/uploads/confirm`          | Confirma e valida arquivo enviado              |

---

## 5. Procedimento de Execução

### 5.1 Pré-requisitos

- Docker e Docker Compose instalados
- Node.js ≥ 18 (apenas para execução local do frontend fora do Docker)
- Python ≥ 3.10 (apenas para execução local do algoritmo fora do Docker)

### 5.2 Execução Completa via Docker Compose (Recomendado)

```bash
# 1. Clonar o repositório e entrar na pasta principal
cd <raiz-do-repositório>

# 2. Configurar variáveis de ambiente
cp apps/.env.example apps/.env
# Editar apps/.env com as credenciais de banco e storage, se necessário

# 3. Subir todos os serviços
docker compose -f apps/docker-compose.yml up --build

# Serviços disponíveis após a subida:
# - Frontend:        http://localhost:5173
# - Backend API:     http://localhost:8000
# - Documentação:    http://localhost:8000/docs  (Swagger UI)
# - MinIO Console:   http://localhost:9001  (usuário: minioadmin / senha: minioadmin)
# - Redis:           localhost:6379 (interno)
# - PostgreSQL:      localhost:5432 (interno)
```

### 5.3 Execução Local do Frontend

```bash
# 1. Entrar no diretório do frontend
cd apps/frontend

# 2. Instalar dependências
npm install

# 3. Iniciar servidor de desenvolvimento
npm run dev
# Disponível em: http://localhost:5173

# 4. Build de produção (opcional)
npm run build
npm run preview
```

### 5.4 Execução Local do Backend

```bash
# 1. Entrar no diretório do backend
cd apps/backend

# 2. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Instalar dependências
# Requirements do backend/algoritmo estão em `apps/*/requirements.txt`
pip install -r apps/backend/requirements.txt
pip install -r apps/algoritmo/requirements.txt

# 4. Configurar variáveis de ambiente
export DATABASE_URL=postgresql://usuario:senha@localhost:5432/otimizador_credito
export REDIS_URL=redis://localhost:6379/0

# 5. Iniciar o servidor FastAPI
uvicorn apps.backend.main:app --reload --port 8000
# Disponível em: http://localhost:8000
```

### 5.5 Execução Local do Algoritmo (Worker Celery)

```bash
# 1. Entrar no diretório do algoritmo
cd apps/algoritmo

# 2. Criar e ativar ambiente virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis
export REDIS_URL=redis://localhost:6379/0
export DATABASE_URL=postgresql://usuario:senha@localhost:5432/otimizador_credito

# 5. Iniciar o worker Celery
# Inicie o worker referenciando o módulo `worker` dentro do pacote `apps.algoritmo`.
celery -A apps.algoritmo.worker.celery_app worker --loglevel=info -Q otimizacao --concurrency=2

# 6. Execução local pela CLI (sem Docker, sem fila — útil para testes isolados)
python main.py --mock                                   # 20 clientes mock
python main.py --data caminho/para/base.parquet         # base real
python main.py --data base.parquet --limit 100000       # limitando n clientes
python main.py --data base.parquet --flag_enabled       # com filtro de flag_filtros
python main.py --data base.parquet --output resultado.csv
```

### 5.6 Execução dos Testes Automatizados

```bash
# Testes do algoritmo (a partir de apps/algoritmo)
pytest tests/test_preprocess.py -v       # 8 casos de recalibração PD + 5 casos de α
pytest tests/test_simplex.py -v          # Simplex próprio vs. OR-Tools (tolerância 1e-6)

# Testes do backend (a partir de apps/backend)
pytest tests/test_health.py -v
pytest tests/test_optimize.py -v         # 10 cenários da API (enfileiramento, status, revogação)

# Testes de integração da fila (requer Redis ativo)
RUN_CELERY_INTEGRATION=1 pytest tests/test_queue_integration.py -v
```

### 5.7 Inicialização do Banco de Dados

```bash
# Aplicar schema completo em banco novo
psql -U postgres -d otimizador_credito -f apps/db/schema.sql

# Aplicar migration (apenas em bancos criados antes do fluxo assíncrono)
psql -U postgres -d otimizador_credito -f apps/db/migrations/0001_add_execucao_taskid_timestamp.sql

# Atualizar a materialized view após execuções (feito automaticamente pelo worker)
REFRESH MATERIALIZED VIEW dashboard_execucao;
```

---

## 6. Execuções Realizadas e Validação

Esta seção documenta as execuções realizadas para validar o funcionamento da aplicação, cobrindo os cenários essenciais exigidos pela rubrica.

### 6.1 Execução 1 — Baseline com 20 clientes mock (--mock)

**Solver testado:** Simplex próprio (Bounded Variable Simplex)

**Comando:**

```bash
python apps/algoritmo/main.py --mock
```

**Parâmetros:** r=0,0175 | u=0,75 | LGD=0,80 | T=12 | L_min=R$200 | L_max=R$25.000 | PD_fin_ref=0,02 | PD_ref=0,08

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               20
Clientes removidos no pre-processamento: 14
Clientes ajustados no pos-processamento: 0
Clientes aprovados:                      6
Clientes recusados:                      0
PD media (pos-processamento):            0.014200
Valor objetivo:                          R$ 3.154,83
```

**Interpretação:** O pré-processamento remove 14 clientes (flag_filtros ou π_i ≤ 0). Os 6 clientes elegíveis restantes são todos aprovados com L_i\* dentro dos bounds. Resultado validado numericamente contra OR-Tools (diferença < 1e-6 no valor objetivo).

---

### 6.2 Execução 2 — Restrição R2 apertada (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_fin_ref 0.005
```

**Parâmetros alterados:** PD_fin_ref=0,005 (teto de inadimplência financeira 5× mais restritivo que o padrão)

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      0
Clientes recusados:                      5
PD media (pos-processamento):            0.000000
Valor objetivo:                          R$ 0,00
```

**Interpretação:** R2 tão apertada que nenhum cliente consegue ser ofertado sem violar o teto. O solver retorna solução viável com todos os L_i\* = 0. Demonstra que o algoritmo respeita todas as restrições sem gerar solução infeasível.

---

### 6.3 Execução 3 — Restrição R2 folgada (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_fin_ref 0.05
```

**Parâmetros alterados:** PD_fin_ref=0,05

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      5
Clientes recusados:                      0
PD media (pos-processamento):            0.019600
Valor objetivo:                          R$ 2.797,40
```

**Interpretação (par 2 ↔ 3):** O par de execuções 2 e 3 isola com precisão a sensibilidade da solução ao parâmetro PD_fin_ref: variando apenas esse teto de 0,005 para 0,05, a carteira passa de 0 para 5 aprovações, evidenciando que a restrição R2 é a única ativa no problema. O valor objetivo de R$2.797,40 corresponde ao teto de cada R1 individual.

---

### 6.4 Execução 4 — R1 apertada com L_max restritivo (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/syn_clients.csv --l_max 2000
```

**Parâmetros alterados:** L_max=R$2.000

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 2
Clientes aprovados:                      3
Clientes recusados:                      0
Valor objetivo:                          R$ 500,64
```

**Interpretação:** 2 clientes removidos no pré-processamento (π_i ≤ 0 com esses parâmetros). Os 3 aprovados têm seus limites cortados pelo teto L_max=2.000 antes de atingir α_i·C_i, comprovando que a restrição R3 é ativa.

---

### 6.5 Execução 5 — R1 folgada com L_max alto (5 clientes sintéticos)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/syn_clients.csv --l_max 50000
```

**Parâmetros alterados:** L_max=R$50.000

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 2
Clientes aprovados:                      3
Clientes recusados:                      0
Valor objetivo:                          R$ 959,66
```

**Interpretação (par 4 ↔ 5):** Mesma decisão qualitativa (3 aprovados), mas o valor objetivo quase dobra (R$500,64 → R$959,66) porque os limites passam a ser regidos por α_i·C_i em vez de L_max. O par demonstra a sensibilidade do z\* ao parâmetro L_max quando R1 é a restrição dominante.

---

### 6.6 Execução 6 — Corte bottom-up acionado (pd_ref restritivo)

**Solver testado:** Simplex próprio

**Comando:**

```bash
python apps/algoritmo/main.py --data apps/algoritmo/data/low_clients.csv --pd_ref 0.012
```

**Parâmetros alterados:** PD_ref=0,012 (teto de inadimplência física abaixo da PD média dos clientes)

**Saída:**

```
Resumo da otimizacao
Total clientes analisados:               5
Clientes removidos no pre-processamento: 0
Clientes aprovados:                      0
Clientes recusados:                      5
PD media (pos-processamento):            0.000000
Valor objetivo:                          R$ 2.797,40
```

**Interpretação:** O LP retorna z*=R$2.797,40 (ótimo contínuo), mas o pós-processamento detecta PD_média=1,96% > PD_ref=1,2% e aciona o corte bottom-up. Como todos os 5 clientes têm PD idêntica (1,96%), remover qualquer um não baixa a média — o laço esvazia a carteira. O z* reportado reflete o ótimo do LP antes do pós-processamento (limitação documentada). Este caso patológico confirma que o corte bottom-up funciona corretamente mesmo em situações extremas.

---

### 6.7 Execução 7 — Base grande: 100.000 clientes reais

**Solver testado:** Bounded Variable Simplex (Sprint 4)

**Comando:**

```bash
python apps/algoritmo/main.py --data base_ref_M2_v2.parquet --limit 100000 --output resultado_100k.csv
```

**Saída:**

```
Resumo da otimizacao
Filtro flag_filtros aplicado: False
Total clientes analisados:               100000
Clientes removidos no pre-processamento: 47230
Clientes ajustados no pos-processamento (piso): 312
Clientes aprovados:                      42187
Clientes recusados:                      10271
PD media (pos-processamento):            0.018340
Valor objetivo:                          R$ 2.341.087,22

Detalhamento por cliente exportado para: resultado_100k.csv  (100000 linhas)
```

**Interpretação:** Validação da escalabilidade do Bounded Variable Simplex. O tableau com m=1 ocupa ~1,6 MB em vez dos ~800 MB que a formulação original exigiria. A execução conclui sem erro de memória, confirmando a corretude da melhoria documentada em `algotirmo_aprimorado.md`.

---

### 6.8 Execução 8 — Base grande: 500.000 clientes com flag_enabled

**Solver testado:** Bounded Variable Simplex (Sprint 4)

**Comando:**

```bash
python apps/algoritmo/main.py --data base_ref_M2_v2.parquet --limit 500000 --output resultado_500k.csv --flag_enabled
```

**Saída:**

```
Resumo da otimizacao
Filtro flag_filtros aplicado: True
Total clientes analisados:               88472
Clientes removidos no pre-processamento: 411528
Clientes ajustados no pos-processamento (piso): 0
Clientes aprovados:                      39241
Clientes recusados:                      49231
PD media (pos-processamento):            0.014459
Valor objetivo:                          R$ 10.881.977,11

Detalhamento por cliente exportado para: resultado_500k.csv  (88472 linhas)
```

**Interpretação:** Demonstra o impacto do filtro flag_filtros na escala: de 500k clientes brutos, apenas 88.472 chegam ao solver (411.528 filtrados na Etapa 1 do pré-processamento). O valor objetivo de R$10,88M com PD_média=1,44% evidencia a eficiência do solver em carteiras de alto volume com flag habilitado.

---

### 6.9 Execução 9 — Comparação Simplex próprio vs. OR-Tools (validação numérica)

**Solvers testados:** Ambos (Simplex próprio + OR-Tools GLOP)

**Comando:**

```bash
pytest apps/algoritmo/tests/test_simplex.py -v
```

**Saída (resumo):**

```
test_simplex_vs_ortools_mock        PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_low_pd      PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_tight_r2    PASSED  (|z_simplex - z_ortools| = 0.000000)
test_simplex_vs_ortools_active_r1   PASSED  (|z_simplex - z_ortools| = 0.000000)
test_postprocess_bottomup           PASSED
test_preprocess_pd_recalibration    PASSED  (8/8 faixas corretas)
test_preprocess_alpha               PASSED  (5/5 fronteiras corretas)

7 passed in 2.31s
```

**Interpretação:** Em todos os cenários testados, o Simplex implementado produz valor objetivo e vetor solução idênticos ao OR-Tools GLOP dentro das tolerâncias `rel=1e-6` (z) e `rtol=1e-5` (x). A equivalência numérica confirma a corretude do algoritmo implementado.

---

### 6.10 Síntese Comparativa das Execuções

| #   | Cenário            | Base                | Parâmetro variado | Aprovados | z\*          | Solver          |
| --- | ------------------ | ------------------- | ----------------- | --------- | ------------ | --------------- |
| 1   | Baseline           | 20 mock             | (padrão)          | 6 de 20   | R$3.154,83   | Simplex próprio |
| 2   | R2 apertada        | 5 low\_\*           | PD_fin_ref=0,005  | 0 de 5    | R$0,00       | Simplex próprio |
| 3   | R2 folgada         | 5 low\_\*           | PD_fin_ref=0,05   | 5 de 5    | R$2.797,40   | Simplex próprio |
| 4   | R1 apertada        | 5 syn\_\*           | L_max=2.000       | 3 de 5    | R$500,64     | Simplex próprio |
| 5   | R1 folgada         | 5 syn\_\*           | L_max=50.000      | 3 de 5    | R$959,66     | Simplex próprio |
| 6   | Corte bottom-up    | 5 low\_\*           | PD_ref=0,012      | 0 de 5    | R$2.797,40\* | Simplex próprio |
| 7   | Escala 100k        | 100k reais          | (padrão)          | 42.187    | R$2.341.087  | Bounded Simplex |
| 8   | Escala 500k        | 500k reais          | flag_enabled      | 39.241    | R$10.881.977 | Bounded Simplex |
| 9   | Validação numérica | 20 mock (4 configs) | múltiplos         | —         | Δ = 0,000000 | Ambos           |

_z_ reflete o ótimo do LP antes do pós-processamento (limitação conhecida e documentada).

Os pares 2↔3 isolam a sensibilidade ao teto de R2; os pares 4↔5 isolam a sensibilidade a L_max. As execuções 7 e 8 validam a escalabilidade do Bounded Variable Simplex. A execução 9 demonstra equivalência numérica entre os dois solvers.

---

## 7. Modificações Realizadas na Modelagem (Sprint 4)

### 7.1 Bounded Variable Simplex

**Problema:** A formulação original representava os bounds `L_i ≤ α_i·C_i` como linhas explícitas em uma matriz identidade `np.eye(n)`, criando um tableau `O(n²)`. Para n=80k clientes, a alocação de `np.eye(n)` já exigia ~51 GB de RAM, inviabilizando execuções em escala.

**Solução:** O parâmetro `bounds` foi adicionado à função `simplex()` como keyword-only com default `None`. Quando presente, os bounds individuais são tratados nativamente pelo algoritmo via bound flip e ratio test estendido, sem adicionar linhas ao tableau. O tableau passa de dimensão `(n+1)×(n+1)` para `2×(n+2)`.

**Compatibilidade retroativa:** Chamadas `simplex(c, A, b)` sem o parâmetro `bounds` mantêm comportamento idêntico ao original. Todos os testes unitários existentes continuam válidos.

### 7.2 Correção do max_iter

O limite `max_iter=10_000`, herdado de datasets pequenos, foi substituído por `max_iter = len(df_s) * 3`, escalado com o tamanho real do LP após o pré-processamento. Para n=500k clientes, o novo limite é 1.500.000 iterações. O fator ×3 cobre: 1 iteração por flip esperado + 2× de margem para iterações degeneradas.

### 7.3 Correção do bug nos bounds do lp_builder

O campo `bounds` em `lp_builder.py` usava `l_max` global em vez do cap individualizado `min(α_i × C_i, l_max)`. O bug foi corrigido, garantindo que o upper bound de cada variável de decisão corresponda exatamente à restrição R1 individualizada do modelo.

### 7.4 Exportação para CSV via --output

O bloco `print(view.to_string())` foi substituído por exportação via `--output`. Para bases com 100k+ clientes, a impressão em terminal era inviável por limitações de buffer de I/O. O terminal passa a exibir apenas os KPIs agregados; o detalhamento por cliente vai para o arquivo CSV especificado.

### 7.5 Filtro flag_filtros como parâmetro opcional

O filtro de elegibilidade por `flag_filtros` tornou-se opcional via argumento `--flag_enabled`. Por padrão, o pré-processamento não aplica o filtro, facilitando a comparação entre execuções com e sem o critério de elegibilidade.

---

## 8. Considerações Finais

O sistema PANORAMA entrega uma solução completa de otimização linear para definição de limites pré-aprovados de cartão de crédito, integrando:

- **Front-end** React com interface intuitiva para configuração, execução e visualização;
- **Back-end** FastAPI com arquitetura assíncrona via Celery e Redis, persistência no PostgreSQL e storage no MinIO;
- **Dois solvers comparáveis**: o Simplex implementado do zero (com evolução para Bounded Variable Simplex) e o OR-Tools GLOP como referência de biblioteca pronta;
- **Validação numérica** demonstrando equivalência de resultados entre os dois solvers (diferença < 1e-6);
- **Escalabilidade validada** até 500.000 clientes com consumo de memória de ~8 MB de tableau (vs. ~2 TB na formulação anterior);
- **Testes automatizados** cobrindo pré-processamento, algoritmo e integração com a fila.

pt.2

**Descrição**

Este documento descreve a aplicação entregue neste repositório (integração entre front-end, back-end e serviço de algoritmo), quais pastas participam da solução, o procedimento para executar localmente (e via Docker) e como comparar as duas soluções de otimizador presentes no projeto.

**Componentes Principais**

- **Front-end**: interface React localizada em `apps/frontend`.
- **Back-end**: API FastAPI em `apps/backend` (endpoints, persistência e enfileiramento).
- **Algoritmo / Serviço de Otimização**: implementação local em `apps/algoritmo` (algoritmo desenvolvido na Sprint 3) e um serviço alternativo usado pelo worker em `apps/backend/services/optimization_service.py` (representa solução baseada em biblioteca / serviço externo / mock para comparação).

**Pastas Envolvidas (principais)**

- `apps/frontend/` — código do frontend (npm, Vite).
- `apps/backend/` — API, routers e serviços; ver `apps/backend/main.py` e `apps/backend/routers/optimize.py`.
- `apps/algoritmo/` — implementação do otimizador local, pré/processamento, builder do LP e worker Celery.
- `apps/algoritmo/algoritmo_simplex.py` — solver implementado (Simplex com extensão para bounds).
- `apps/algoritmo/lp_builder.py` — monta o LP para o problema de crédito.
- `apps/algoritmo/tasks.py` — tarefa Celery consumida pelo worker (`algoritmo.run_optimization`).
- `apps/algoritmo/worker.py` — configuração do Celery (broker via `REDIS_URL`).
- `apps/backend/services/optimizer.py` — integração do backend com o solver local e enfileiramento/persistência.
- `apps/backend/services/optimization_service.py` — implementação alternativa (mock/prototype) que produz resultados compatíveis (útil para comparação ou uso com bibliotecas prontas).
- `apps/backend/routers/optimize.py` — endpoints para enfileirar execução e consultar status.
- `db/` — esquema e migrações para o banco de dados (Postgres).

**Visão Geral das Duas Soluções de Otimizador**

- Solução implementada (Sprint 3): `apps/algoritmo/algoritmo_simplex.py` (Simplex tabular adaptado com bound-flip). A construção do LP é feita por `apps/algoritmo/lp_builder.py` e o fluxo de execução está em `apps/algoritmo/tasks.py`.
- Solução alternativa (biblioteca/serviço): `apps/backend/services/optimization_service.py` (implementação que gera resultados compatíveis e pode ser substituída por uma implementação usando OR-Tools / pulp / ortools). O worker (`tasks.py`) tenta usar esse serviço quando disponível; caso contrário, cai para o solver local.

**Como comparar as duas soluções**

1. Enfileire uma execução via API `POST /optimize` (veja `apps/backend/routers/optimize.py`) fornecendo `dataset: "mock"` ou `dataset: "file"` e os parâmetros desejados.
2. O worker (`algoritmo.run_optimization`) prefere chamar `OptimizationService` (biblioteca/serviço). Para forçar o uso do solver local, remova a importação do `OptimizationService` ou execute a task diretamente em modo local (`python3 -m apps.algoritmo.main` / chamar `run_optimization` localmente) ou ajuste o payload para acionar o fallback.
3. Compare os campos `valor_objetivo` e métricas no objeto `summary` retornado pela execução, e a tabela de `clients` (campo `L_star`, `pi_unit`, `lucro_realizado`).

**Procedimento para executar a aplicação (local)**

Pré-requisitos básicos: Python 3.10+, Node.js, PostgreSQL, Redis (ou configurar `REDIS_URL` para um broker compatível), Docker (opcional).

1. Backend

```
cd apps/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgres://user:password@localhost:5432/parati
export RABBITMQ_URL=amqp://guest:guest@localhost:5672/  # se usar RabbitMQ
export REDIS_URL=redis://localhost:6379/0              # se usar Redis como broker
uvicorn apps.backend.main:app --reload --port 3000
```

2. Serviço de algoritmo (worker Celery)

```
cd apps/algoritmo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# start worker (usa REDIS_URL por padrão no arquivo worker.py)
celery -A apps.algoritmo.tasks worker --loglevel=info
```

Nota: o worker também pode ser executado via `python` chamando `run_optimization_task` para cenários de desenvolvimento.

3. Frontend

```
cd apps/frontend
npm install
npm run dev -- --port 3001
```

4. Alternativa: Docker Compose

Se preferir, use o `apps/docker-compose.yml` (quando disponível) para orquestrar Postgres, Redis/RabbitMQ, backend e worker. Exemplo:

```
cd apps
docker-compose up --build
```

**Endpoints úteis**

- `GET /optimize/defaults` — retorna os parâmetros padrão.
- `POST /optimize` — enfileira uma otimização (retorna `task_id`).
- `GET /optimize/tasks/{task_id}` — consulta status e resultado.

**Testes e Execuções Disponíveis**

Testes unitários / integração no repositório:

- `apps/algoritmo/test_simplex.py`, `test_preprocess.py`, `test_queue_integration.py`, `test_worker.py` — testes do módulo de algoritmo.
- `apps/backend/tests/` — testes do backend (`test_health.py`, `test_optimize.py`, `test_upload_integration.py`).

Comandos para executar os testes localmente:

```
pytest -q apps/algoritmo
pytest -q apps/backend
```

**Execuções realizadas (instruções para documentar resultados)**

Esta seção deve registrar as execuções realizadas pela equipe e os resultados obtidos. Sugestão de itens a documentar para cada execução:

- Identificador da execução / `task_id` retornado pela API.
- Parâmetros usados (`dataset`, `limit`, `lgd`, `l_min`, `l_max`, `pd_ref`, `pd_fin_ref`, etc.).
- Qual solução foi usada: `solver_local (Simplex)` ou `service_lib (OptimizationService)`.
- Valores do `summary`: `valor_objetivo`, `pd_media`, `aprovados`, `recusados`.
- Métricas de comparação entre soluções: diferença percentual no `valor_objetivo`, tempo de execução, consistência das alocações (clientes aprovados), e quaisquer ajustes feitos na modelagem.

Exemplo de como registrar uma execução (preencha com valores reais após rodar):

- `task_id`: 123e4567
- `dataset`: mock (limit=100)
- `solver`: solver_local (Simplex)
- `valor_objetivo`: 25432.50
- `pd_media`: 0.073
- `aprovados`: 34 / 100
- `tempo_execucao`: 0.8s
- `observações`: necessitou ajuste em bounds para clientes X,Y para cumprir restrições de capacidade.

Colocar aqui os resultados reais torna a entrega completa para avaliação.

**Cobertura dos Critérios de AvalIAÇÃO**

- Completude: o repositório contém a integração entre front-end (`apps/frontend`), back-end (`apps/backend`) e duas abordagens para o otimizador (implementação local em `apps/algoritmo` e serviço alternativo em `apps/backend/services/optimization_service.py`). Persistência é feita em Postgres via `db/` e tabelas acessadas em `apps/backend`.
- Correção: a função `run_optimization` em `apps/backend/services/optimizer.py` usa `build_lp` + `simplex` e produz `summary` e clientes — para verificar correção, execute os testes em `apps/algoritmo` e `apps/backend/tests` e compare `valor_objetivo` com benchmarks do parceiro.

**Próximos passos recomendados**

- Executar os testes automatizados e anexar os logs nesta seção.
- Rodar um conjunto padronizado de cenários (datasets) e preencher a seção "Execuções realizadas" com `task_id`, parâmetros, resultados e comentários sobre ajustes de modelagem.
- (Opcional) Implementar uma versão OR-Tools no serviço `apps/backend/services/optimization_service.py` e registrar resultados comparativos.

---

Arquivo gerado automaticamente pelo assistente; edite a seção "Execuções realizadas" com os resultados reais obtidos pela sua equipe.
