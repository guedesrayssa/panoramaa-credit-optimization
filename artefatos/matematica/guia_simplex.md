# Guia de Implementação do Algoritmo Simplex

Este documento explica o fluxo de implementação do algoritmo Simplex baseado no código de integração desenvolvido. A princípio, recebemos um pseudocódigo de exemplo com nomes genéricos (`rodar`, `encontrar_coef`, etc), mas aqui fazemos a **tradução exata** para as funções reais que a sua equipe construiu.

### De/Para de Funções (Pseudocódigo $\rightarrow$ Projeto Real)

| Nome no pseudocódigo | Função real da sua equipe | Onde ela está no projeto |
| :--- | :--- | :--- |
| `rodar()` | `main()` | `apps/main.py` |
| `encontrar_coef()` | `preprocess()` | `apps/preprocess.py` |
| `montar_tableau()` | `build_lp()` | `apps/main.py` |
| `simplex()` | `simplex()` | `apps/algoritmo_simplex.py` |
| `extrair_resultados()` | `postprocess()` | `apps/postprocess.py` |

---

## 1. Assinatura da Função (`apps/main.py` -> `def main`)
No projeto, a função orquestradora que cumpre esse papel é a `main()` dentro do arquivo `apps/main.py`.
```python
def rodar(clientes, params):
```
A função recebe como entrada a lista de `clientes` (provavelmente com os dados de cada um, como nome, score, renda, etc.) e os `params` (parâmetros do modelo, como taxa de juros, taxa de inadimplência, orçamentos, limites máximos/mínimos, etc.).

## 2. Preparação dos Coeficientes (`apps/preprocess.py`)
```python
cof_lucro, cof_inad = encontrar_coef(clientes, params)
```
- **O que faz:** Antes de rodar o modelo matemático, é preciso transformar os dados "reais" (clientes e parâmetros) em coeficientes matemáticos.
- **Resultado:** A função calcula e retorna duas coisas: os coeficientes para a **Função Objetivo** (`cof_lucro` - o quanto cada cliente gera de lucro) e os coeficientes para as **Restrições** (`cof_inad` - possivelmente restrições de risco, probabilidade de inadimplência (PD) ou custo para a carteira).

## 3. Montagem do Tableau (Matriz do Simplex) (`apps/main.py` -> `def build_lp`)
```python
tableau = montar_tableau(cof_lucro, cof_inad)
```
- **O que faz:** O algoritmo Simplex não lê dados soltos; ele precisa de uma estrutura matricial padrão chamada "Tableau".
- **Resultado:** Esta função pega os coeficientes calculados na etapa anterior e constrói o Tableau inicial, que organiza as variáveis de decisão (os limites de cada cliente), a função objetivo e as restrições (orçamento total, limite por risco, variáveis de folga, etc.).

## 4. Execução do Algoritmo de Otimização (Simplex) (`apps/algoritmo_simplex.py` -> `def simplex`)
```python
tableau_result = simplex(tableau)
```
- **O que faz:** É aqui que a "mágica matemática" acontece. A função `simplex` aplica as operações de pivoteamento em cima do Tableau inicial iterativamente.
- **Resultado:** Retorna o Tableau final (otimizado). Neste ponto, o algoritmo já encontrou a combinação ideal de limites para maximizar o lucro, mas os dados ainda estão "presos" dentro de uma matriz matemática.

## 5. Tradução dos Resultados (`apps/postprocess.py` -> `def postprocess`)
```python
client_result, lucro = extrair_resultados(tableau_result)
```
- **O que faz:** Lê o Tableau otimizado e "traduz" a matriz matemática de volta para informações úteis de negócio.
- **Resultado:** Desempacota os valores finais em duas variáveis:
  - `client_result`: Um **dicionário** onde a chave é o nome/ID do cliente e o valor é o limite de crédito que o Simplex decidiu dar a ele (Ex: `{'C1': 5000, 'C2': 7000}`).
  - `lucro`: O valor da função objetivo final (o **Z**), que é o lucro máximo esperado (Ex: `570`).

## 6. Como Executar e Testar o Código

Para que você possa visualizar todas essas etapas acontecendo na prática no seu próprio projeto, você pode executar dois comandos principais no seu terminal:

### Ver o resultado da otimização completa (Pipeline)
Você pode rodar o arquivo `main.py` usando dados falsos simulados (`mock_data.py`). Isso fará o sistema passar por todas as etapas acima e imprimir uma tabela visual informando quem foi aprovado, o limite de cada um, os lucros e a média de risco (PD).
Execute no terminal:
```bash
python apps/main.py --mock
```

### Validar a matemática do Simplex
O projeto conta com o arquivo `test_simplex.py`, que roda exclusivamente a sua implementação matemática (`algoritmo_simplex.py`) e a compara lado a lado com o **OR-Tools do Google** (uma biblioteca de otimização padrão da indústria). Isso garante que os cálculos estão 100% corretos.
Execute no terminal com o pytest:
```bash
pytest apps/test_simplex.py -v -s
```
*(O argumento `-s` é importante para que o terminal mostre os prints detalhados com as matrizes do Tableau).*

## Resumo
A lógica está estruturada nos seguintes passos:
1. Pega dados reais (`apps/preprocess.py`)
2. Transforma em Matemática e Constrói o Tableau (`apps/main.py`)
3. Resolve o Simplex (`apps/algoritmo_simplex.py`)
4. Converte a Matemática em Resultados de Negócio (`apps/postprocess.py`)
5. Soma os limites aprovados usando operações vetorizadas do Pandas.

---

## 7. Como Entender os Parâmetros? (A Função Orquestradora)

Quando a função orquestradora for rodar, ela precisará de vários parâmetros matemáticos (ex: `df, r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref`). A forma mais fácil de pensar neles é separá-los em **três gavetas lógicas** (como se você fosse o gerente do banco configurando o sistema):

#### 1. A Gaveta dos Clientes (Quem vai pedir dinheiro?)
* **`df` (DataFrame)**: É a lista de clientes com as informações deles (score, capacidade de pagamento, risco de calote, etc).

#### 2. A Gaveta do "Ganho e Perda" (Como o banco faz dinheiro?)
* **`r` (Taxa de Juros)**: O quanto o banco cobra (Ex: `0.0175` ou 1,75%).
* **`u` (Utilização)**: O quanto do limite aprovado o cliente realmente vai usar e gerar juros (Ex: `0.75` ou 75%).
* **`lgd` (Loss Given Default)**: Se o cliente der calote, quanto o banco realmente perde em definitivo (Ex: `0.80` ou 80%).
* **`T` (Tempo)**: Por quantos meses esse crédito vai durar (Ex: `12` meses).

#### 3. A Gaveta das Regras de Negócio (Limites e Travas do Banco)
* **`l_min` e `l_max`**: O menor e o maior limite que o banco aceita dar para alguém (Ex: mínimo de R$ 200 e máximo de R$ 25.000).
* **`pd_fin_ref` (Trava de Risco Financeiro)** e **`pd_ref` (Trava de Risco Físico)**: São os limites máximos de "inadimplência média" (calotes) que a sua carteira de clientes pode atingir antes do banco mandar parar de dar crédito.

---

## 8. Como fica o código completo no seu projeto?
Como a sua equipe construiu essa lógica de forma muito mais otimizada usando os DataFrames do Pandas, o laço de repetição `for` utilizado por outros grupos **não é necessário** (e nem recomendado) na sua implementação.

Caso você precise empacotar tudo para cumprir o desafio de retornar a "soma dos limites e o lucro", basta juntar as funções exatas do seu grupo desta forma:

```python
from mock_data import load_mock_data
from preprocess import preprocess
from main import build_lp
import algoritmo_simplex as s
from postprocess import postprocess

def calcular_limites_e_lucro(df, r, u, lgd, T, l_min, l_max, pd_fin_ref, pd_ref):
    # 1. Preparação dos dados (encontrar_coef)
    df_s = preprocess(df, r, u, lgd, T)
    
    # 2. Montagem do Tableau (montar_tableau)
    lp = build_lp(df_s, r, u, lgd, l_min, l_max, pd_fin_ref)
    
    if lp is None:
        return 0.0, 0.0

    # 3. Otimização (simplex)
    x, z = s.simplex(lp["c"], lp["A"], lp["b"])
    
    # 4. Tradução dos Resultados (extrair_resultados)
    out, z_final, pd_media = postprocess(df_s, (x, z), l_min, pd_ref)
    
    # 5. Somatório dos limites (substitui o loop for!)
    # Como o resultado 'out' é um DataFrame pandas, podemos apenas somar a coluna inteira
    limit_sum = out["L_star"].sum()

    limit_sum = sum(x)

    # Soma_resultados = (out["L_star"] *out["p"] *out["pi_unit"]).sum()

    # Sem o pos processamento
    return limit_sum, z_final
```
Com essa abordagem, você elimina completamente a necessidade de iterar sobre o array e aproveita ao máximo a performance da biblioteca Pandas (que o seu `postprocess` já utiliza perfeitamente).
