<div align="center">
    <h5>Um projeto do Instituto de Tecnologia e Liderança</h5>
  <a href="https://www.inteli.edu.br/">
    <img src="./assets/logo-inteli.png" alt="Inteli Logo" width="80px">
  </a>

<br>

  <p>
    <h5>Parceiro do Módulo:</h5>
    <a href="https://www.bancopan.com.br/">
      <img src="./assets/logo-banco-pan.png" alt="Banco Pan Logo" width="200px">
    </a>
  </p>
</div>

---

#  PANorama

**Grupo 05 - PANamericanos**

## Integrantes

| Integrante                    | Contato                                                                          |
| ----------------------------- | -------------------------------------------------------------------------------- |
| **Breno Farias Gomes Da Silva** | <a href="https://www.linkedin.com/in/brenofgsilva/">LinkedIn</a>               |
| **Lorenzo Ferrari Aggio**     | <a href="https://www.linkedin.com/in/lorenzo-ferrari-aggio/">LinkedIn</a>        |
| **Pedro Jorge Alves Soares**  | <a href="https://www.linkedin.com/in/pedro-jorge-alves-soares/">LinkedIn</a>     |
| **Pedro Siqueira de Souza**   | <a href="https://www.linkedin.com/in/pedrosiqueirasouza/">LinkedIn</a>           |
| **Rafael Josué**              | <a href="https://www.linkedin.com/in/rafael-josue/">LinkedIn</a>                 |
| **Raiane Araujo Brandão**     | <a href="https://www.linkedin.com/in/raianearaujobrandao/">LinkedIn</a>          |
| **Rayssa Guedes França**      | <a href="https://www.linkedin.com/in/rayssaguedess/">LinkedIn</a>                |
| **Yuri Lessa Boczar**         | <a href="https://www.linkedin.com/in/yuriboczar/">LinkedIn</a>                   |

---

## Descrição do Projeto

Desenvolvido em parceria com o **Banco Pan / BTG Pactual**, o projeto implementa um solver de programação linear para definir o limite ótimo de cartão de crédito (`L*`) de cada cliente correntista elegível. O algoritmo Simplex foi implementado do zero — sem bibliotecas de otimização — e é validado numericamente contra o solver GLOP do Google OR-Tools.

O modelo maximiza o retorno esperado do banco (via interchange) sujeito a restrições de capacidade de pagamento individual, inadimplência financeira ponderada e teto de PD média da carteira, transformando uma decisão empírica em uma abordagem sistemática de Pesquisa Operacional.

---

## Estrutura do Repositório

```
/
├── README.md                          # Documentação principal do repositório
├── pytest.ini                         # Configurações globais do pytest
├── assets/                            # Imagens, fluxos visuais e logos do projeto
├── artefatos/                         # Documentações e relatórios acadêmicos e técnicos
│   ├── artigo/                        # Artigo científico da equipe
│   ├── computacao/                    # Detalhamento técnico da arquitetura, backend e algoritmo
│   ├── matematica/                    # Modelagem matemática do LP, restrições e formulação do Simplex
│   ├── negocios/                      # Entendimento de negócio (Value Proposition Canvas, Matriz de Riscos, etc.)
│   └── ux/                            # Mapeamento de Personas, User Stories e documentação do protótipo
├── notebook/                          # Notebooks de análise exploratória
│   ├── base_de_dados.ipynb            # Análise inicial dos datasets em formato Parquet
│   ├── parquet_to_csv.ipynb           # Script de comutação Parquet para CSV
│   └── analise_dados_csv.ipynb        # EDA e geração da massa de dados mockada
├── slides/                            # Materiais e apresentações de defesas de Sprints
└── apps/                              # Código-fonte do ecossistema PANorama
    ├── algoritmo/                     # Módulo do Solver LP e Worker do Celery
    │   ├── main.py                    # Script CLI para execução local independente
    │   ├── preprocess.py              # Pré-processamento: filtros de elegibilidade e cálculo de alavancagem
    │   ├── algoritmo_simplex.py       # Algoritmo do Simplex tabular implementado do zero
    │   ├── lp_builder.py              # Construtor de problemas lineares para o solver
    │   ├── postprocess.py             # Regras de negócio pós-solver (piso, múltiplos de 50 e corte de PD)
    │   ├── storage.py                 # Cliente de storage para download de datasets a partir do MinIO
    │   ├── tasks.py                   # Definição das tarefas assíncronas do Celery para o otimizador
    │   ├── worker.py                  # Ponto de entrada para o worker do Celery
    │   ├── mock_data.py               # Amostra simulada para testes locais (20 clientes)
    │   ├── test_preprocess.py         # Testes de unidade do pré-processamento
    │   ├── test_simplex.py            # Testes numéricos de corretude do solver contra OR-Tools
    │   ├── test_worker.py             # Testes de validação de tarefas do worker Celery
    │   ├── test_queue_integration.py  # Testes de integração de mensageria com Redis
    │   └── requirements.txt           # Dependências específicas do módulo de otimização/worker
    ├── backend/                       # API HTTP REST (FastAPI)
    │   ├── bruno/                     # Coleção de testes de endpoints no Bruno Utility
    │   ├── core/                      # Configurações globais de banco de dados, storage e logging
    │   ├── repositories/              # Camada de acesso a banco de dados (PostgreSQL)
    │   ├── routers/                   # Definição de endpoints HTTP e lógica dos controladores
    │   ├── schemas/                   # Esquemas Pydantic para validação de entrada/saída de dados
    │   ├── services/                  # Regras de negócio e integração de serviços (FastAPI <-> Celery)
    │   └── tests/                     # Testes automatizados do back-end
    ├── frontend/                      # Interface Web da aplicação (Vite + React)
    │   ├── public/                    # Recursos visuais públicos (fotos, gifs de fluxo)
    │   ├── src/                       # Componentes React e controle de rotas
    │   ├── package.json               # Gerenciador de dependências e scripts do frontend
    │   └── vite.config.js             # Arquivo de configurações do bundler Vite
    ├── db/                            # Scripts de banco de dados
    │   ├── migrations/                # Scripts SQL de evolução do schema
    │   └── schema.sql                 # DDL de definição das tabelas do Postgres
    ├── docker-compose.yml             # Orquestrador local do ambiente de desenvolvimento
    ├── Dockerfile.backend             # Definição de container para a API do backend
    ├── Dockerfile.algoritmo           # Definição de container para o worker do Celery
    └── .env                           # Variáveis de ambiente configuráveis (não versionadas)
```

---

## Arquitetura do Pipeline

```
dados (.parquet ou mock)
        ↓
  preprocess.py     filtra inelegíveis (flag_filtros=1), recalibra PD,
                    calcula α por faixa de risco, descarta retorno negativo
        ↓
  main.py           monta o problema LP: função objetivo p·π·L,
  (build_lp)        restrição de capacidade (α·C) e de PD ponderada
        ↓
  algoritmo_simplex.py   resolve via Simplex tabular com regra de Bland
        ↓
  postprocess.py    aplica piso R$200, arredonda para múltiplos de R$50,
                    corta clientes de maior PD se carteira superar 8%
        ↓
  terminal (resumo + tabela por cliente) / resultados_otimizacao.csv

### Fluxo assíncrono com upload (MinIO)

1. Frontend solicita URL pre-assinada (`/api/v1/uploads/presign`).
2. Backend valida tamanho e tipo, retorna a URL temporária.
3. Frontend envia o arquivo direto ao MinIO.
4. Frontend confirma (`/api/v1/uploads/confirm`) para validar formato real.
5. `POST /api/v1/optimize` recebe `file_id` e enfileira a task.
6. Worker lê o arquivo no storage usando `file_bucket`/`file_key`.
```

### Parâmetros globais do modelo

| Parâmetro | Valor padrão | Descrição |
| --- | --- | --- |
| `r` | 1,75% | Taxa de interchange mensal |
| `u` | 75% | Taxa de utilização média do limite |
| `LGD` | 80% | Perda dado o default |
| `T` | 12 meses | Horizonte de anualização da PD |
| `L_min` | R$ 200 | Piso operacional do limite |
| `L_max` | R$ 25.000 | Teto regulatório do limite |
| `PD_fin_ref` | 2% | Teto de inadimplência financeira ponderada (restrição LP) |
| `PD_ref` | 8% | Teto de PD média física da carteira (corte pós-processamento) |

> `PD_fin_ref` e `L_max` são os parâmetros de maior impacto: variar `PD_fin_ref` de 0,5% para 5% pode mudar o resultado de 0 para 5 aprovações nos dados de amostra.

---

## Como Rodar

O ecossistema PANorama é dividido em três componentes principais:
1. **Algoritmo/Solver (Python):** O otimizador de programação linear via Simplex.
2. **Backend/API (FastAPI):** A API REST de integração que recebe os arquivos, enfileira tarefas de otimização via Celery (Redis) e persiste dados no PostgreSQL.
3. **Frontend (Vite + React):** A interface web interativa do analista de crédito.

---

### 1. Inicialização do Algoritmo/Solver (CLI Local)

Para rodar apenas o otimizador localmente pela linha de comando:

#### Pré-requisitos
* **Python** 3.10 ou superior (Recomendado 3.12+)
* **pip** (instalador de pacotes do Python)

#### Instalação
```bash
# Navegue até a pasta do algoritmo
cd apps/algoritmo
# Instale as dependências
pip install -r requirements.txt
```

#### Dados de Entrada
Os arquivos `.parquet` reais de safra de clientes devem ser colocados na raiz do repositório (`g05/`):
```text
g05/
├── base_ref_M1_v2.parquet
├── base_ref_M2_v2.parquet
├── base_ref_M3_v2.parquet
└── apps/
```
*Esses arquivos são ignorados pelo versionamento (.gitignore) e devem ser obtidos separadamente.*

#### Execução do Solver CLI
Os exemplos abaixo partem do diretório `apps/algoritmo`:

* **Início rápido — Dados simulados (Mock de 20 clientes):**
  ```bash
  python main.py --mock
  ```
* **Processamento com arquivo real (.parquet):**
  ```bash
  python main.py --data ../../base_ref_M2_v2.parquet
  ```
* **Processamento limitado (N primeiros clientes para teste rápido):**
  ```bash
  python main.py --data ../../base_ref_M2_v2.parquet --limit 500
  ```

---

### 2. Inicialização do Backend (API FastAPI)

O backend expõe a API HTTP para a interface web, gerencia as filas Celery e persiste dados de cenários.

#### Setup e Execução do Backend Local:
```bash
# Crie e ative um ambiente virtual na pasta do backend
python -m venv apps/backend/.venv
# Windows (PowerShell):
apps/backend/.venv/Scripts/Activate.ps1
# Linux/macOS:
source apps/backend/.venv/bin/activate

# Instale as dependências da API
pip install -r apps/backend/requirements.txt

# Inicialize o servidor local na porta 8000
uvicorn apps.backend.main:app --reload --port 8000
```
* **Swagger UI / Documentação de Rotas:** Acesse [http://localhost:8000/docs](http://localhost:8000/docs) com o servidor ativo.
* **Healthcheck:** Acesse [http://localhost:8000/health](http://localhost:8000/health).

---

### 3. Inicialização do Frontend (Vite + React)

O frontend provê a interface do usuário com dashboards, sliders de simulação e comparador de cenários.

#### Pré-requisitos
* **Node.js** (Versão 18.0.0 ou superior)
* **npm** ou **yarn**

#### Setup e Execução do Frontend:
```bash
# Navegue até a pasta do frontend
cd apps/frontend
# Instale as dependências
npm install
# Rode o servidor de desenvolvimento local
npm run dev
```
* A aplicação estará disponível por padrão no endereço [http://localhost:5173](http://localhost:5173).
* Para compilar o código estático para produção: `npm run build` (gerará a build na pasta `dist/`).

### O que acontece ao executar

O script percorre três etapas em sequência:

1. **Pré-processamento** — remove clientes inelegíveis, recalibra a PD (probabilidade de inadimplência) e calcula o multiplicador de alavancagem (α) por faixa de risco.
2. **Otimização** — executa o Simplex para encontrar o limite de crédito ótimo (`L*`) de cada cliente, maximizando o retorno do banco dentro das restrições de risco e capacidade de pagamento.
3. **Pós-processamento** — aplica piso mínimo de R$&nbsp;200, arredonda para múltiplos de R$&nbsp;50 e, se a inadimplência média da carteira superar 8%, remove os clientes de maior PD até o índice voltar ao limite.

Ao final, o terminal imprime um resumo agregado seguido de uma tabela por cliente:

```text
Resumo da otimizacao
Total clientes analisados: 1000
Clientes removidos no pre-processamento: 42
Clientes ajustados no pos-processamento (piso): 5
Clientes aprovados: 901
Clientes recusados: 52
PD media (pos-processamento): 0.034210
Valor objetivo: R$ 1.234.567,89

Detalhamento por cliente
 token     PD       p            C   pi_unit      L_star    status   motivo
   ...
```

> **Colunas:** `token` = identificador do cliente · `PD` = prob. de inadimplência calibrada · `p` = score de propensão [0,1] · `C` = capacidade de pagamento · `pi_unit` = retorno unitário esperado · `L*` = limite ofertado.

**Para exportar os resultados em CSV** (executa com dados mock e salva em `apps/resultados_otimizacao.csv`):

```bash
python gerar_csv_resultados.py
```

---

## Docker (recomendado)

Este projeto usa Docker Compose para subir todos os servicos necessarios (Postgres, Redis, MinIO, backend e worker)
com um unico comando. Isso garante ambiente consistente, evita dependencias locais e facilita testes e validacao
do fluxo completo (upload + fila + otimizacao).

Os comandos abaixo assumem que você está na pasta `apps/`.

1. Crie o arquivo `.env` em `apps/` (não versionar):

```env
POSTGRES_DB=otimizador_credito
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
DATABASE_URL=postgresql://postgres:postgres@db:5432/otimizador_credito
REDIS_URL=redis://redis:6379/0
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
STORAGE_ENDPOINT_URL=http://minio:9000
STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
STORAGE_ACCESS_KEY=minioadmin
STORAGE_SECRET_KEY=minioadmin
STORAGE_BUCKET=uploads
STORAGE_REGION=us-east-1
STORAGE_USE_SSL=false
UPLOAD_MAX_MB=200
PRESIGN_EXPIRATION_SECONDS=900
```

2. Suba o ambiente com um único comando:

```bash
docker compose up -d --build
```

3. Verifique os serviços ativos e veja seus logs:

```bash
docker compose ps
docker compose logs -f
```

4. Acesso ao banco de dados PostgreSQL rodando no Docker:

```bash
docker exec -it otimizador_db psql -U postgres -d otimizador_credito
```

5. Para parar os containers:

```bash
docker compose down
```

> O volume `postgres_data` é criado na primeira execução para manter a persistência física dos dados. Ele não é apagado com `docker compose down`. Para realizar um reset completo do banco, execute:
> ```bash
> docker compose down -v
> ```

### MinIO (Armazenamento de Objetos)

O MinIO é utilizado como storage de objetos compatível com S3. Ele permite o upload direto de arquivos de dados (CSV) do frontend sem sobrecarregar o backend HTTP, fazendo uso de URLs pré-assinadas de upload (Presigned URLs).

**Configurações padrão no arquivo `.env`:**
```env
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
STORAGE_ENDPOINT_URL=http://minio:9000
STORAGE_PUBLIC_ENDPOINT_URL=http://localhost:9000
STORAGE_BUCKET=uploads
STORAGE_REGION=us-east-1
STORAGE_USE_SSL=false
UPLOAD_MAX_MB=200
PRESIGN_EXPIRATION_SECONDS=900
```

**Fluxo de Execução com Upload de Arquivo:**
1. O Frontend solicita uma URL pré-assinada: `POST /api/v1/uploads/presign` (o backend valida os metadados do arquivo).
2. O Frontend envia o arquivo via requisição HTTP `PUT` diretamente ao MinIO usando a URL gerada.
3. O Frontend confirma o upload com a API: `POST /api/v1/uploads/confirm` (o backend valida a existência e integridade do arquivo).
4. O Frontend dispara a otimização informando o ID do arquivo: `POST /api/v1/optimize`.
5. A API enfileira a tarefa assíncrona; o Worker Celery lê a base diretamente do bucket do MinIO para processamento do solver.

---

## Corpo Docente

| Função           | Nome                              | Link                                                                        |
| ---------------- | --------------------------------- | --------------------------------------------------------------------------- |
| **Orientador**   | Tomaz Mikio Sasaki                | <a href="https://www.linkedin.com/in/tmsasaki/">LinkedIn</a>                |
| **Coordenadora** | Michele Bazana de Souza           | <a href="https://www.linkedin.com/in/michelebazana/">LinkedIn</a>           |
| **Instrutora**   | Bruna Mayer Costa                 | <a href="https://www.linkedin.com/in/bruna-mayer/">LinkedIn</a>             |
| **Instrutor**    | Fillipe Manoel Xavier Resina      | <a href="https://www.linkedin.com/in/fillipe-resina-b2211a22/">LinkedIn</a> |
| **Instrutora**   | Laiza Ribeiro Silva               | <a href="https://www.linkedin.com/in/laizaribeiro/">LinkedIn</a>            |
| **Instrutora**   | Maria Cristina Nogueira Gramani   | <a href="https://www.linkedin.com/in/cristinagramani/">LinkedIn</a>         |
| **Instrutora**   | Natalia Varela da Rocha Kloeckner | <a href="https://www.linkedin.com/in/nfrfranca/">LinkedIn</a>               |

---


## Histórico de Lançamentos

- **SPRINT 5** - 26/06/2026
  - Testes de usabilidade
  - Refinamento do Entendimento de Negócios
  - Repositório de código da aplicação
- **SPRINT 4** - 12/06/2026
  - Complexidade e corretude do algoritmo
  - Refinamento da aplicação
  - Artigo final
- **SPRINT 3** - 29/05/2026
  - Otimizador e back-end da aplicação
  - Front-end da aplicação
  - Primeira parte do Artigo
- **SPRINT 2** - 15/05/2026
  - Refinamento e análise do modelo matemático
  - Resolução de uma versão simplificada do problema
  - Protótipo do front-end
- **SPRINT 1** - 30/04/2026
  - Modelagem matemática e representação do problema
  - Entendimento de Negócio
  - Entendimento da Experiência do Usuário (personas, user stories, jornada do usuário)

---

## Licença

<p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/">
  <a property="dct:title" rel="cc:attributionURL" href="https://git.inteli.edu.br/graduacao/2026-1b/t15/g05">PANorama</a> por
  <a rel="cc:attributionURL dct:creator" property="cc:attributionName"> Breno, Lorenzo, Pedro Soares, Pedro Siqueira, Rafael, Raiane, Rayssa e Yuri</a>
  é licenciado sob
  <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">
    Attribution 4.0 International (CC BY 4.0)
    <img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1">
    <img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1">
  </a>
</p>
