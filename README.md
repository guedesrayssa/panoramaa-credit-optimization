<div align="center">
    <h5>Um projeto do Instituto de Tecnologia e Liderança</h5>
  <a href="https://www.inteli.edu.br/">
    <img src="./logo-inteli.png" alt="Inteli Logo" width="80px">
  </a>

<br>

  <p>
    <h5>Parceiro do Módulo:</h5>
    <a href="https://www.bancopan.com.br/">
      <img src="./logo-banco-pan.png" alt="Banco Pan Logo" width="200px">
    </a>
  </p>
</div>

---

# PANorama

**Grupo 05 - PANamericanos**

## Integrantes

| Integrante                      | Contato                                                                   |
| ------------------------------- | ------------------------------------------------------------------------- |
| **Breno Farias Gomes Da Silva** | <a href="https://www.linkedin.com/in/brenofgsilva/">LinkedIn</a>          |
| **Lorenzo Ferrari Aggio**       | <a href="https://www.linkedin.com/in/lorenzo-ferrari-aggio/">LinkedIn</a> |
| **Pedro Jorge Alves Soares**    | <a href="https://www.linkedin.com/in/pedro-jorge-alves/">LinkedIn</a>     |
| **Pedro Siqueira de Souza**     | <a href="https://www.linkedin.com/in/pedrosiqueirasouza/">LinkedIn</a>    |
| **Rafael Josué**                | <a href="https://www.linkedin.com/in/rafael-josue/">LinkedIn</a>          |
| **Raiane Araujo Brandão**       | <a href="https://www.linkedin.com/in/raianearaujobrandao/">LinkedIn</a>   |
| **Rayssa Guedes França**        | <a href="https://www.linkedin.com/in/rayssaguedess/">LinkedIn</a>         |
| **Yuri Lessa Boczar**           | <a href="https://www.linkedin.com/in/yuriboczar/">LinkedIn</a>            |

---

## Descrição do Projeto

Desenvolvido em parceria com o **Banco Pan / BTG Pactual**, o projeto ataca o problema da definição do limite de cartão de crédito dos clientes correntistas elegíveis — hoje feita de forma empírica e sem garantia de otimalidade, em que limites altos demais elevam o risco de inadimplência e limites baixos demais deixam de capturar receita. Para resolvê-lo, o grupo desenvolveu o **PANorama**, que modela a concessão como um problema de Programação Linear e determina o limite ótimo (`L*`) de cada cliente maximizando o retorno esperado do banco (via interchange), sujeito a restrições de capacidade de pagamento individual, inadimplência financeira ponderada e teto de PD média da carteira. O solver Simplex foi implementado do zero — sem bibliotecas de otimização — e validado numericamente contra o GLOP do Google OR-Tools, transformando uma decisão empírica em uma abordagem sistemática de Pesquisa Operacional.

---

## Documentação

- [devdoc.md](./docs/devdoc.md) — configuração do ambiente de desenvolvimento, execução das aplicações e testes.
- [opsdoc.md](./docs/opsdoc.md) — implantação e operação da aplicação em produção.

---

## Estrutura do Repositório

```
/
├── README.md                          # Documentação principal
├── .gitignore                         # Arquivos ignorados pelo Git
├── logo-inteli.png                    # Logo do Inteli
├── logo-banco-pan.png                 # Logo do parceiro (Banco Pan)
├── assets/                            # Materiais visuais (imagens das páginas)
├── docs/                              # Documentação de produto
│   ├── devdoc.md                      # Setup do ambiente de desenvolvimento e testes
│   └── opsdoc.md                      # Implantação e operação
├── artefatos/                         # Documentação acadêmica e técnica
│   ├── artigo/                        # Artigo científico
│   ├── computacao/                    # Documentação técnica (back-end, algoritmo, integração)
│   ├── matematica/                    # Modelagem matemática e formulação LP
│   ├── negocios/                      # Entendimento de negócio
│   ├── ux/                            # Personas, user stories e protótipo
│   └── slides/                        # Apresentações das sprints
└── apps/                              # Código-fonte do modelo de otimização
  ├── algoritmo/                     # Solver e utilitários do LP
  │   ├── cli.py                     # Ponto de entrada CLI e construção do LP
  │   ├── __main__.py                # python -m algoritmo → cli.py
  │   ├── preprocess.py               # Filtros, recalibração de PD e cálculo de α
  │   ├── algoritmo_simplex.py        # Solver Simplex tabular (sem biblioteca LP)
  │   ├── postprocess.py              # Piso, arredondamento e corte por PD média
  │   ├── mock_data.py                # 20 clientes de amostra para testes locais
  │   ├── comparar_resultados.py      # Compara resultados (Simplex vs OR-Tools vs PAN) e gera gráficos
  │   ├── gerar_output_pan.py         # Gera o output do Banco PAN no formato do otimizador
  │   ├── test_preprocess.py          # Testes unitários do pré-processamento
  │   ├── test_simplex.py             # Validação numérica do Simplex vs. OR-Tools
  │   └── requirements.txt            # Dependências do solver
  ├── backend/                        # API FastAPI
  ├── frontend/                       # Interface web (Vite + React)
  ├── notebook/                       # Notebooks exploratórios (EDA, conversão parquet→csv)
  ├── db/                             # Schema do Postgres
  │   └── schema.sql
  ├── docker-compose.yml              # Orquestração local
  ├── Dockerfile.backend              # Imagem do FastAPI
  ├── Dockerfile.algoritmo            # Imagem do worker
  ├── pytest.ini                      # Configuração do pytest
  └── .env                            # Variáveis de ambiente (não versionar)
```

---

## Arquitetura do Pipeline

```
dados (.parquet ou mock)
        ↓
  preprocess.py     filtra inelegíveis (flag_filtros=1), recalibra PD,
                    calcula α por faixa de risco, descarta retorno negativo
        ↓
  cli.py            monta o problema LP: função objetivo p·π·L,
  (build_lp)        restrição de capacidade (α·C) e de PD ponderada
        ↓
  algoritmo_simplex.py   resolve via Simplex tabular com regra de Bland
        ↓
  postprocess.py    aplica piso R$200, arredonda para múltiplos de R$50,
                    corta clientes de maior PD se carteira superar 8%
        ↓
  terminal (resumo + tabela por cliente) / resultados_otimizacao.csv

### Fluxo assíncrono com upload (MinIO)

1. Frontend solicita URL pre-assinada (`POST /api/v1/uploads/presign`).
2. Backend valida tamanho e tipo, retorna a URL temporária.
3. Frontend envia o arquivo direto ao MinIO.
4. Frontend confirma (`POST /api/v1/uploads/confirm`) para validar formato real.
5. `POST /api/v1/run` recebe `file_id` e enfileira a task, retornando `execucao_id`.
6. Worker lê o arquivo no storage e executa a otimização.
7. Frontend faz polling em `GET /api/v1/executions/{execucao_id}` até status `concluida`.
8. Frontend dispara `POST /api/v1/comparisons` para comparação automática entre solvers.
```

### Parâmetros globais do modelo

| Parâmetro    | Valor padrão | Descrição                                                     |
| ------------ | ------------ | ------------------------------------------------------------- |
| `r`          | 1,75%        | Taxa de interchange mensal                                    |
| `u`          | 75%          | Taxa de utilização média do limite                            |
| `LGD`        | 80%          | Perda dado o default                                          |
| `T`          | 12 meses     | Horizonte de anualização da PD                                |
| `L_min`      | R$ 200       | Piso operacional do limite                                    |
| `L_max`      | R$ 25.000    | Teto regulatório do limite                                    |
| `PD_fin_ref` | 2%           | Teto de inadimplência financeira ponderada (restrição LP)     |
| `PD_ref`     | 8%           | Teto de PD média física da carteira (corte pós-processamento) |

> `PD_fin_ref` e `L_max` são os parâmetros de maior impacto: variar `PD_fin_ref` de 0,5% para 5% pode mudar o resultado de 0 para 5 aprovações nos dados de amostra.

---

## Como Rodar

### Pré-requisitos

| Ferramenta     | Versão mínima | Observação                                 |
| -------------- | ------------- | ------------------------------------------ |
| Docker         | 24+           | Recomendado para rodar tudo junto          |
| Docker Compose | 2.20+         | Incluído no Docker Desktop                 |
| Node.js        | 18+           | Apenas para desenvolvimento frontend local |
| Python         | 3.10          | Apenas para execução CLI do algoritmo      |

### Forma recomendada: Docker Compose (stack completa)

Sobe o backend (FastAPI), worker (Celery), banco (PostgreSQL), fila (Redis), storage (MinIO) e frontend (Vite) com um único comando.

**1. Crie o arquivo `.env` em `apps/`** (não versionar):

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
UPLOAD_MAX_MB=300
PRESIGN_EXPIRATION_SECONDS=900
```

**2. Suba o ambiente:**

```bash
cd apps
docker compose up -d --build
```

**3. Aplique a migration de idempotência** (necessário na primeira vez ou após reset do banco):

```bash
docker exec -it apps-db-1 psql -U postgres -d otimizador_credito \
  -f /docker-entrypoint-initdb.d/migrations/0004_add_primary_execucao_id.sql
```

**4. Acesse a aplicação:**

- Frontend: http://localhost:5173
- API (Swagger): http://localhost:8001/docs
- Healthcheck: `GET http://localhost:8001/health`

**5. Para parar:**

```bash
docker compose down
```

Para reset completo do banco (apaga dados):

```bash
docker compose down -v
```

### Execução pelo VS Code (botão Run)

O repositório inclui a pasta `.vscode/` pré-configurada para abrir e executar
as aplicações sem configuração manual.

**Stack completa (recomendado):** pressione `Ctrl+Shift+B` (tarefa de build
padrão) ou use **Terminal → Run Task… → 🚀 Stack completa (Docker Compose up)**.
Isso sobe backend, worker, frontend e todas as dependências (PostgreSQL, Redis,
MinIO) de uma vez. Requer apenas o Docker em execução.

**Aplicações individuais (painel Run and Debug, tecla F5):** abra a aba
_Run and Debug_ e escolha a configuração desejada:

| Configuração                          | O que executa                     | Requisitos                                  |
| ------------------------------------- | --------------------------------- | ------------------------------------------- |
| Backend (FastAPI)                     | API em http://localhost:8000      | Python + deps; sobe a infra automaticamente |
| Worker (Celery / algoritmo)           | Worker de otimização              | Python + deps; sobe a infra automaticamente |
| Algoritmo CLI (dados mock)            | Solver isolado (sem infra)        | Python + deps                               |
| Frontend (Vite)                       | Frontend em http://localhost:5173 | Node 18+ e `npm install`                    |
| Sistema (Backend + Worker + Frontend) | Os três juntos (compound)         | Python + Node                               |

> As configurações Python (F5) exigem um interpretador com as dependências
> instaladas (`pip install -r apps/backend/requirements.txt`). Se preferir não
> manter um ambiente Python local, use sempre a tarefa de Docker Compose acima,
> que não depende de nada instalado na máquina além do Docker.

### Execução CLI do algoritmo (sem Docker)

Para rodar apenas o solver de forma isolada, sem subir a stack completa:

```bash
cd apps
pip install -r algoritmo/requirements.txt

# Dados simulados (sem arquivo externo)
python -m algoritmo --mock

# Com base de dados real (.parquet ou .csv)
python -m algoritmo --data caminho/para/base.parquet --limit 500

# Com solver alternativo (OR-Tools GLOP)
python -m algoritmo --mock --solver or_tools

# Exportar resultado em CSV
python -m algoritmo --mock --output resultados.csv
```

Os arquivos `.parquet` de safra (`base_ref_M1_v2.parquet`, etc.) não são versionados — obtenha-os separadamente com o parceiro.

---

## Acesso ao banco de dados

```bash
docker exec -it apps-db-1 psql -U postgres -d otimizador_credito
```

O volume `postgres_data` persiste entre reinicializações. Para reset completo:

```bash
docker compose down -v
```

---

## Testes

### Testes unitários — frontend (Vitest)

Não requerem Docker; mockam a API internamente.

```bash
cd apps/frontend
npm install
npm run test
```

### Testes de integração e2e — frontend (Playwright)

Requerem a stack completa ativa via Docker (`docker compose up -d --build`).

```bash
cd apps/frontend
npm install
npx playwright install chromium
npm run test:e2e
```

Para modo interativo com inspetor visual:

```bash
npm run test:e2e:ui
```

O relatório HTML é gerado em `apps/frontend/playwright-report/`. Para abrir:

```bash
npx playwright show-report
```

### Testes de backend (pytest)

Unitários (sem Docker):

```bash
pytest apps/backend/tests/test_optimize.py -v
```

Integração com comparações (requer banco ativo):

```bash
pytest apps/backend/tests/test_comparisons.py -v
```

E2E upload + fila (requer stack completa):

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

### Testes Bruno (coleção HTTP)

```bash
cd apps/backend/bruno
npx @usebruno/cli run --env-file environments/local.bru -r
```

Mais detalhes em [apps/backend/README.md](apps/backend/README.md).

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
