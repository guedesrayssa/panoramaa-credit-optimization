# Modelagem Matemática para Definição de Limites de Crédito

## Índice

- [Contexto do problema](#1-contexto-do-problema)
- [Dados disponíveis](#2-dados-disponíveis)
- [Objetivo](#3-objetivo)
- [Definições e Variáveis](#4-definições-e-variáveis)
- [Fluxo de Decisão: Pré-processamento, Otimização e Pós-processamento](#5-formulação-matemática-da-tomada-de-decisão)
- [Restrições que impactam a solução ótima](#6-restrições-que-impactam-a-solução-ótima)
- [Tabelas de caso hipotético](#7-tabelas-de-caso-hipotético)
- [Análise crítica](#8-análise-crítica)
- [Análise de Sensibilidade](#9-análise-de-sensibilidade)
  - [Aplicação prática](#91-aplicação-prática)
  - [Variações na função objetivo](#92-variações-na-função-objetivo)
  - [Restrições e preços sombra](#93-restrições-e-preços-sombra)
  - [Tomada de decisão em ambiente real](#94-tomada-de-decisão-em-ambiente-real)
- [Referências](#referencias)

## 1. Contexto do problema

O problema de otimização surge no contexto da definição eficiente de limites pré-aprovados de crédito para clientes de cartão do Banco Pan. Especificamente, trata-se da necessidade de determinar, para cada cliente elegível, um limite de crédito que maximize o retorno esperado do banco, ao mesmo tempo em que controla o risco de inadimplência e respeita as regras de elegibilidade e de concessão vigentes.

Cada cliente possui características distintas, como score de crédito, probabilidade de inadimplência, renda estimada, capacidade de pagamento e propensão à contratação, que influenciam diretamente tanto o risco quanto o potencial de retorno associado à concessão de crédito.

Além disso, há restrições operacionais e de negócio que devem ser respeitadas. Entre elas, destacam-se a exclusão de perfis restritos, os limites mínimos e máximos de concessão e a necessidade de manter o nível de risco da carteira dentro de patamares aceitáveis. Clientes com maior risco não devem receber, proporcionalmente, mais crédito do que clientes menos arriscados.

Diante disso, o desafio consiste em encontrar a atribuição ótima de limites de crédito em nível individual, equilibrando retorno e risco sob múltiplas restrições. O objetivo é transformar uma decisão tradicionalmente baseada em regras empíricas em um processo estruturado, fundamentado em otimização matemática.

Esse problema se enquadra na classe de problemas de alocação de recursos com restrições de risco e capacidade, sendo altamente relevante para instituições financeiras que buscam maximizar a rentabilidade de suas carteiras de crédito de forma sustentável e controlada.

---

## 2. Dados disponíveis

A base de dados fornecida pelo Banco Pan contém informações de diferentes safras de clientes correntistas elegíveis ao cartão de crédito. Os campos são classificados abaixo em três categorias: **variáveis de entrada do modelo** (usadas na tomada de decisão) e **parâmetros de negócio** (fornecidos pelo banco fora da base).

### 2.1 Variáveis de entrada do modelo

| Campo | Descrição | Papel na modelagem |
|---|---|---|
| `pd_produto` | Probabilidade de inadimplência no produto cartão, derivada do `score_interno` via transformação `PD = 1 − score/1000` (aprox.) | Parâmetro central de risco PD_i na função objetivo e nas restrições R3/R4 |
| `capacidade_pagamento` | Estimativa interna da capacidade de pagamento mensal do cliente | Variável de perfil do cliente; disponível para análise exploratória e segmentação |
| `delta_capacidade_pagamento` | Capacidade de pagamento deduzida dos saldos a vencer nos próximos **30 dias** | Versão refinada de C_i que desconta compromissos financeiros já contratados no horizonte imediato |
| `score_propensao_contrato` | Score de propensão à contratação a nível banco (não específico ao produto cartão); ordena clientes pela probabilidade de aderir ao produto dado que recebem a oferta | Peso p_i de conversão esperada na função objetivo |
| `flag_filtros` | Indicador de perfil restrito à concessão por regras de negócio (filtro duro) | Restrição binária de elegibilidade R1; clientes com flag = 1 devem ser excluídos |
| `score_interno` | Score de crédito interno (0–1000), output de modelo de ML específico para o produto cartão; principal ordenador de risco no produto | Ordenação de risco dos clientes; referência para segmentação e análise exploratória |
| `score_generico_1` / `score_generico_2` | Scores de mercado fornecidos por bureau de crédito; ordenam risco a nível mercado, não produto | Uso secundário em análise exploratória; pré-filtro complementar ao score interno |
| `score_credito_cross` | Score de crédito multiproduto a nível banco | Segmentação complementar; captura risco generalizado do cliente, incluindo comportamento em outros produtos |
| `renda_estimada` | Estimativa interna de renda do cliente | Proxy alternativo de C_i para estratificação; variável de apoio em análise exploratória |
| `fx_idade` | Faixa etária do cliente | Variável de segmentação para análise exploratória |
| `safra_ref_uso` | Safra de referência (M1, M2, M3) | Controle temporal; identifica a safra à qual os parâmetros $\overline{PD}^{\text{ref}}$ e $\overline{PD}^{\text{fin,ref}}$ fornecidos pelo parceiro se aplicam (R3 e R4) |
| `token` | Identificador anonimizado do cliente | Chave de junção entre safras |

### 2.2 Parâmetros de negócio confirmados e a confirmar

| Parâmetro | Valor | Status | Fonte |
|---|---|---|---|
| `r` — taxa de interchange | **1,75%** (0,0175) | Confirmado no kickoff | Banco Pan |
| `u` — taxa de utilização média do limite | **75%** (0,75); intervalo aceitável: 70–80% | Confirmado no kickoff | Banco Pan |
| `L_min` — limite mínimo | **R$ 200** | Confirmado no TAP | Banco Pan |
| `L_max` — limite máximo | **R$ 25.000** | Confirmado no kickoff | Banco Pan |
| `LGD` — Loss Given Default | **0,60** (valor provisório em uso, será substituido por um valor fornecido pelo parceiro) | Fornecido pelo parceiro | Banco Pan |
| `PD_ref` — teto de inadimplência física | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |
| `PD_fin_ref` — teto de inadimplência financeira | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |

---

## 3. Objetivo

O objetivo do modelo é **maximizar a rentabilidade esperada total da carteira de clientes ofertados**, definida como a diferença entre a receita esperada de interchange e a perda esperada por inadimplência, ponderada pela probabilidade de conversão de cada cliente.

Em termos de negócio, busca-se responder às seguintes perguntas estratégicas do banco:
- Mantendo o patamar atual de inadimplência, é possível ofertar limites melhores (maior produção financeira)?
- Mantendo o patamar atual de oferta, é possível reduzir a inadimplência esperada?

---

## 4. Definições e Variáveis

### 4.1. Índices

| Símbolo | Descrição |
|---|---|
| $i$ | Índice do cliente, com $i \in \{1, 2, \ldots, N\}$ |
| $N$ | Total de clientes elegíveis na base |

### 4.2. Parâmetros

| Símbolo | Descrição | Valor / Fonte |
|---|---|---|
| $PD_i$ | Probabilidade de inadimplência do cliente $i$ | `pd_produto` |
| $p_i$ | Probabilidade de conversão do cliente $i$ dado que recebe oferta | `score_propensao_contrato` (normalizado para [0,1]) |
| $F_i$ | Flag de restrição dura de concessão: $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa sobre o volume transacionado | **0,0175** (1,75%) |
| $u$ | Taxa de utilização média do limite (fração do limite efetivamente usada) | **0,75** (75%) |
| $LGD$ | Loss Given Default — fração do limite perdida em caso de default | **0,60** (provisório; será substituído pelo valor fornecido pelo parceiro) |
| $\overline{PD}^{\text{ref}}$ | Teto de inadimplência física da carteira — valor único fornecido pelo parceiro | Fornecido pelo parceiro |
| $\overline{PD}^{\text{fin,ref}}$ | Teto de inadimplência financeira ponderada — valor único a ser fornecido pelo parceiro | Fornecido pelo parceiro |
| $L_{\min}$ | Limite mínimo de concessão | **R$ 200** |
| $L_{\max}$ | Limite máximo de concessão | **R$ 25.000** |

### 4.3. Variáveis de decisão

| Símbolo | Domínio | Descrição |
|---|---|---|
| $L_i$ | $\mathbb{R}_{+}$ | Limite de crédito contínuo atribuído ao cliente $i$ |

---

## 5. Fluxo de Decisão: Pré-processamento, Otimização e Pós-processamento

Para manter a escalabilidade computacional e focar o modelo estritamente em Programação Linear, a tomada de decisão foi dividida em três etapas sequenciais:

### 5.1 Pré-processamento (Filtros de Entrada)

Antes de enviar os dados ao solver, aplicamos regras de exclusão para reduzir a dimensionalidade do problema e garantir o cumprimento de políticas inegociáveis do banco:

1. **Filtro de Elegibilidade (Antiga R1):** Clientes com perfil restrito (`flag_filtros = 1`) são sumariamente removidos da base de candidatos.
2. **Filtro de Retorno Esperado Negativo:** A rentabilidade esperada de um cliente $i$ que recebe um limite $L_i$ é composta pela receita esperada de interchange ($r \cdot u \cdot L_i$) menos a perda esperada por inadimplência ($PD_i \cdot LGD \cdot L_i$). A rentabilidade líquida esperada por unidade de limite é portanto:
$$\pi_i = r \cdot u - PD_i \cdot LGD$$
Nota-se que $\pi_i > 0$ somente quando $PD_i < \frac{r \cdot u}{LGD}$. Clientes que não satisfazem essa equação geram prejuízo marginal e são excluídos previamente.

O conjunto resultante de clientes elegíveis enviados ao solver será denotado por $S$.

### 5.2 Formulação matemática da Otimização (Modelo LP)

A **função objetivo** agora atua apenas sobre o subconjunto $S$ de clientes pré-aprovados e busca maximizar o retorno, ponderado pela propensão de conversão $p_i$:

$$\max \sum_{i \in S} p_i \cdot \pi_i \cdot L_i$$

---

## 6. Restrições LP que impactam a solução ótima

Com a remoção das variáveis binárias, o modelo de otimização passa a lidar apenas com restrições contínuas, sendo muito mais rápido e resolúvel para grandes bases.

**R1 — Teto da Capacidade de Pagamento e Limite Máximo**

O limite concedido não pode ultrapassar a estimativa interna da capacidade de pagamento mensal do cliente ($C_i$), tampouco o limite máximo de concessão de R$ 25.000.

$$L_i \leq \min(C_i, 25000) \quad \forall\ i \in S$$

*Justificativa econômica:* Corrige a falha de atribuir limites massivos a clientes altamente rentáveis, mas sem lastro financeiro. O crédito agora está ancorado na realidade financeira individual de cada cliente.

**R2 — Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$. Reorganizando a equação para o padrão linear de solvers:

$$\sum_{i \in S} (PD_i - \overline{PD}^{\text{fin,ref}}) \cdot L_i \leq 0$$

*Justificativa econômica:* Controla a exposição financeira ao risco, impedindo

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada e o resultado do modelo para cada perfil avaliado.

Parâmetros adotados neste exemplo: $r = 0{,}0175$ (1,75% de interchange), $u = 0{,}75$ (75% de utilização), $LGD = 0{,}60$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{ref}} = 0{,}08$.

| Cliente | PD_i | C_i (R$) | p_i | π_i = r·u − PD·LGD  | Limite ótimo L_i* (R$) |
|---|---|---|---|---|---|
| A | 0,02 | 2.000 | 0,75 | +0,00113 | 25.000 |
| B | 0,05 | 1.500 | 0,60 | −0,01688 | 0 (não ofertado) |
| C | 0,03 | 3.000 | 0,80 | −0,00488 | 0 (não ofertado) |
| D | 0,01 | 5.000 | 0,90 | +0,00713 | 25.000 |
| E | 0,08 | 1.000 | 0,50 | −0,03488 | 0 (não ofertado) |
| F | 0,02 | 4.000 | 0,85 | +0,00113 | 25.000 |

**Interpretação:** Com $r \cdot u = 0{,}013125$, o limiar de rentabilidade é $PD_i < 0{,}013125 / 0{,}60 \approx 0{,}0219$. Clientes B, C e E têm $\pi_i < 0$ e são excluídos da oferta pela função objetivo. Clientes rentáveis (A, D, F) recebem o maior limite possível dentro dos bounds de R5, ou seja, $L_{\max} = 25.000$, pois o modelo não possui restrição intermediária de alavancagem por faixa de risco. A PD média dos ofertados (≈ 0,0167) está bem abaixo de $\overline{PD}^{\text{ref}} = 0{,}08$, indicando que a restrição de inadimplência física (R3) não é ativa neste exemplo.

## 8. Análise crítica

O modelo é consistente com o escopo de otimização linear, mas possui limitações relevantes: (i) usa um $u$ fixo e um $LGD$ único, ignorando heterogeneidade de comportamento e de recuperação; (ii) assume estabilidade de $PD_i$ e $p_i$ dentro da safra, embora esses scores possam sofrer drift temporal e viés amostral.

Outra limitação é que a base histórica de limites ofertados é pequena e restrita, o que dificulta calibrar com precisão os parâmetros de referência e validar o modelo em toda a carteira elegível.

Como próximo passo da modelagem, recomenda-se incorporar a capacidade de pagamento do cliente ($C_i$) de forma explícita na formulação, de modo a substituir a decisão puramente binária por uma relação mais aderente ao perfil financeiro do cliente, sem abandonar a estrutura linear do modelo.

Quanto à sensibilidade, se $LGD$ aumentar ou $u$ cair, o termo $r \cdot u - PD_i \cdot LGD$ diminui, reduzindo o número de clientes rentáveis e, em geral, o volume aprovado; já uma queda em $LGD$ ou aumento em $u$ tende a ampliar a produção financeira, mas exige reforço no controle de risco. Ambas situações podem exigir da empresa recalibrações periódicas, sob risco de aprovar uma carteira cuja perda esperada real supere o tolerado pelas restrições R3 e R4.

---

## 9. Análise de Sensibilidade

### 9.1 Aplicação prática

### 9.2 Variações na função objetivo

### 9.3 Restrições e preços sombra

### 9.4 Tomada de decisão em ambiente real

## Referências

HILLIER, F. S.; LIEBERMAN, G. J. **Introduction to Operations Research**. 10. ed. New York: McGraw-Hill, 2015.

BERTSIMAS, D.; TSITSIKLIS, J. N. **Introduction to Linear Optimization**. Belmont: Athena Scientific, 1997.

BASEL COMMITTEE ON BANKING SUPERVISION. **International Convergence of Capital Measurement and Capital Standards: A Revised Framework** (Basel II). Bank for International Settlements, 2004.

SIDDIQI, N. **Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring**. New Jersey: John Wiley & Sons, 2006.

THOMAS, L. C.; EDELMAN, D. B.; CROOK, J. N. **Credit Scoring and Its Applications**. Philadelphia: SIAM, 2002.

ANDERSON, R. **The Credit Scoring Toolkit: Theory and Practice for Retail Credit Risk Management**. Oxford: Oxford University Press, 2007.

MORO, S.; CORTEZ, P.; RITA, P. A data-driven approach to predict the success of bank telemarketing. **Decision Support Systems**, v. 62, p. 22–31, 2014.
