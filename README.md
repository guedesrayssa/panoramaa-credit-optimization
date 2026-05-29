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
| **Pedro Jorge Alves Soares**  | <a href="https://www.linkedin.com/in/rayssaguedess/">LinkedIn</a>                |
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
├── README.md                          # Documentação principal
├── pytest.ini                         # Configuração do pytest
├── assets/                            # Logos e materiais visuais
├── artefatos/                         # Documentação acadêmica e técnica
│   ├── artigo/                        # Artigo científico
│   ├── matematica/                    # Modelagem matemática e formulação LP
│   ├── negocios/                      # Entendimento de negócio
│   └── ux/                            # Personas, user stories e protótipo
├── notebook/                          # Notebooks exploratórios (não integram o pipeline)
│   ├── base_de_dados.ipynb            # Inspeção dos arquivos .parquet
│   ├── parquet_to_csv.ipynb           # Conversão parquet → CSV
│   └── analise_dados_csv.ipynb        # EDA + geração de mock_data.py
├── slides/                            # Apresentações das sprints
└── apps/                              # Código-fonte do modelo de otimização
  ├── algoritmo/                     # Solver e utilitários do LP
  │   ├── main.py                     # Ponto de entrada CLI e construção do LP
  │   ├── preprocess.py               # Filtros, recalibração de PD e cálculo de α
  │   ├── algoritmo_simplex.py        # Solver Simplex tabular (sem biblioteca LP)
  │   ├── postprocess.py              # Piso, arredondamento e corte por PD média
  │   ├── mock_data.py                # 20 clientes de amostra para testes locais
  │   ├── gerar_csv_resultados.py     # Exporta resultados completos em CSV
  │   ├── test_preprocess.py          # Testes unitários do pré-processamento
  │   ├── test_simplex.py             # Validação numérica do Simplex vs. OR-Tools
  │   └── requirements.txt            # Dependências do solver
  ├── backend/                        # API FastAPI
  ├── frontend/                       # Interface web (Vite + React)
  ├── db/                             # Schema do Postgres
  │   └── schema.sql
  ├── docker-compose.yml              # Orquestração local
  ├── Dockerfile.backend              # Imagem do FastAPI
  ├── Dockerfile.algoritmo            # Imagem do worker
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

### Pré-requisitos

| Ferramenta | Versão mínima | Observação |
| --- | --- | --- |
| Python | 3.10 | Recomendado 3.12+ |
| pip | — | Incluído com o Python |

### Instalação

```bash
git clone <url-do-repositório>
cd g05/apps
pip install -r algoritmo/requirements.txt
```

### Dados

Os arquivos `.parquet` de entrada devem estar na raiz do projeto (`g05/`):

```text
g05/
├── base_ref_M1_v2.parquet
├── base_ref_M2_v2.parquet
├── base_ref_M3_v2.parquet
└── apps/
```

Esses arquivos não são versionados (estão no `.gitignore`) e devem ser obtidos separadamente com o parceiro.

### Execução

O ponto de entrada é `apps/algoritmo/main.py`. Os exemplos abaixo partem do diretório `apps/`.

**Início rápido — dados simulados (sem arquivo externo):**

```bash
python main.py --mock
```

**Com base de dados real (arquivo `.parquet`):**

```bash
python main.py --data caminho/para/base_ref_M2_v2.parquet
```

**Processando apenas os primeiros N clientes** (útil para validação rápida):

```bash
python main.py --data caminho/para/base_ref_M2_v2.parquet --limit 500
```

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

2. Suba o ambiente:

```bash
docker compose up -d --build
```

3. Verifique os servicos:

```bash
docker compose ps
docker compose logs -f
```

4. Para parar os containers:

```bash
docker compose down
```

### MinIO (introducao e fluxo)

MinIO e um storage de objetos compativel com S3. Ele recebe os arquivos do frontend
sem passar pelo backend, usando URL pre-assinada. Isso evita gravacao local e
permite arquivos grandes com menor carga no servidor.

Configuracao padrao (apps/.env):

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

Fluxo logico das acoes:
1) `POST /api/v1/uploads/presign` -> backend valida tamanho/tipo e retorna URL temporaria.
2) Frontend faz `PUT` direto no MinIO usando a URL.
3) `POST /api/v1/uploads/confirm` -> backend confere tamanho e formato real.
4) `POST /api/v1/optimize` com `file_id` -> enfileira a task.
5) Worker le o arquivo no MinIO e executa a otimizacao.

2. Suba o ambiente:

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f
```

3. Acesso ao banco:

```bash
docker exec -it otimizador_db psql -U postgres -d otimizador_credito
```

### Observacao sobre persistencia

O volume `postgres_data` e criado na primeira execucao e nao e apagado com
`docker compose down`. Para reset completo do banco em desenvolvimento, use:

```bash
docker compose down -v
```

---

## Backend (API)

Skeleton de backend em FastAPI fica em `apps/backend/`. Setup rápido (a partir da raiz do repo):

```bash
python -m venv apps/backend/.venv
source apps/backend/.venv/bin/activate
pip install -r apps/backend/requirements.txt
uvicorn apps.backend.main:app --reload --port 8000
```

Healthcheck em http://localhost:8000/health e Swagger em http://localhost:8000/docs. Mais detalhes em `apps/backend/README.md`.

## Testes de integração (upload + fila)

Requer MinIO + backend + worker ativos via Docker:

```bash
RUN_UPLOAD_INTEGRATION=1 pytest apps/backend/tests/test_upload_integration.py -v
```

## Testes unitarios (rotas de fila)

```bash
/home/inteli/miniconda3/envs/inteliM6/bin/python -m pytest apps/backend/tests/test_optimize.py -v
```

## Testes Bruno (health + optimize)

```bash
cd apps/backend/bruno
npx @usebruno/cli run 01-health 02-optimize --env-file environments/local.bru -r
```

## Testes Celery (integracao Redis + worker)

```bash
RUN_CELERY_INTEGRATION=1 /home/inteli/miniconda3/envs/inteliM6/bin/python -m pytest apps/algoritmo/test_queue_integration.py -v
```

---

## Execução de Testes

Dois arquivos de teste, ambos executados a partir de `apps/`:

```bash
pytest       # resumido
pytest -v    # detalhado por teste
```

| Arquivo | O que cobre |
| --- | --- |
| `test_preprocess.py` | Tabela de recalibração de PD (8 casos), limiares de α (5 casos), filtro econômico e construção do LP |
| `test_simplex.py` | Compara a solução do Simplex próprio com o GLOP (OR-Tools) — tolerância de 1e-6 no valor objetivo e 1e-5 na solução `x` |

> OR-Tools é usado **apenas para validação** nos testes. O pipeline de produção usa exclusivamente o Simplex implementado em `algoritmo_simplex.py`.

---

## Atualizações da Interface

### Tabela Completa de Resultados (Modal)
* **O que foi adicionado**: Um modal interativo contendo a tabela de limites sugeridos a partir da tela de **Resultados**.
* **Propósito**: Permitir a visualização detalhada e a validação individual dos dados de crédito (ID, Nome, Renda Mensal, Score, Limite Atual, Limite Sugerido e Status) de uma amostra de 30 clientes antes de exportar as tabelas oficiais de limites. O modal é de fácil acesso e fechamento pelo botão "X" ou pelo rodapé.

### Painel de Visualização do Algoritmo (Balança de Decisão)
* **O que foi adicionado**: Uma tela interativa de parametrização dinâmica e visualização sob a aba **"Visualização"** na barra lateral.
* **Propósito**: Permitir que analistas e cientistas de dados simulem e vejam instantaneamente como as mudanças de variáveis (PD, Propensão de contratação, Capacidade de pagamento, Taxa de interchange e LGD) impactam a balança de decisão entre Retorno e Perda e o valor final do Retorno Unitário esperado (Pi Unitário). As barras verticais do gráfico e os indicadores variam dinamicamente conforme os sliders são manuseados.

---

## Melhorias com Base em Feedback de Usabilidade
Com base no feedback recebido para melhorar o suporte à tomada de decisão e a usabilidade do protótipo, foram implementados os seguintes refinamentos detalhados:

1. **Dados Parciais nas Telas de Resultados**:
   * *O que foi feito*: Adicionamos um modal interativo que exibe uma amostragem detalhada de 30 clientes da carteira de crédito.
   * *Dados exibidos*: Inclui as colunas **ID do Cliente**, **Nome Completo**, **Renda Mensal (BRL)**, **Score de Crédito**, **Limite Atual (BRL)**, **Limite Sugerido Otimizado (BRL)** e **Status do Cliente** (Aprovado).
   * *Propósito*: Apoiado na necessidade de conferir resultados pontuais e parciais sem depender do time de tecnologia, permitindo auditar o impacto individual das propostas de limite.

2. **Visualização de Detalhes de Cada Cenário**:
   * *O que foi feito*: Inclusão do botão *"Ver detalhes do cenário"* em cada um dos cartões listados na tela de cenários.
   * *Dados exibidos*: Ao clicar, abre-se um modal detalhando os **Parâmetros de Entrada** (taxa de interchange, perda dado o default LGD e safra), as **Restrições & Metas** (teto de inadimplência física e financeira) e um **Resumo dos KPIs da Carteira** (total aprovados, inadimplência simulada, rentabilidade líquida e limite médio por cliente).
   * *Propósito*: Permitir que o analista audite a fundo e compare o escopo gerador de cada simulação antes de tomar a decisão de política de crédito.

3. **Clareza nos Ajustes do Algoritmo (Visualização)**:
   * *O que foi feito*: Reestruturação completa do gráfico da Balança de Decisão de barras verticais para **barras horizontais comparativas** com as porcentagens exatas calculadas exibidas ao lado de cada uma. Também foram adicionadas as **unidades de medida** (%, R$) e um bloco de **"Contexto de Uso"** explicando que o painel serve para simular a sensibilidade do coeficiente de rentabilidade unitária (`c_i = p * pi_unit`).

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
