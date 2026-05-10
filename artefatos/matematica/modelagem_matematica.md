# Modelagem Matemática para Definição de Limites de Crédito

## Índice

- [Contexto do problema](#1-contexto-do-problema)
- [Dados disponíveis](#2-dados-disponíveis)
- [Objetivo](#3-objetivo)
- [Definições e Variáveis](#4-definições-e-variáveis)
- [Formulação matemática da tomada de decisão](#5-formulação-matemática-da-tomada-de-decisão)
- [Restrições que impactam a solução ótima](#6-restrições-que-impactam-a-solução-ótima)
- [Tabelas de caso hipotético](#7-tabelas-de-caso-hipotético)
- [Análise crítica](#8-análise-crítica)
- [Análise de Sensibilidade](#9-análise-de-sensibilidade)
  - [Aplicação prática](#91-aplicação-prática)
  - [Variações na função objetivo](#92-variações-na-função-objetivo)
  - [Restrições e preços sombra](#93-restrições-e-preços-sombra)
  - [Tomada de decisão em ambiente real](#94-tomada-de-decisão-em-ambiente-real)
- [Referências](#referências)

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
| $L_i$ | $[L_{\min},\ L_{\max}] = [200,\ 25.000]$ | Limite de crédito contínuo atribuído ao cliente $i$ |
| $x_i$ | $\{0, 1\}$ | Indicador de oferta: $x_i = 1$ se o cliente $i$ recebe oferta, 0 caso contrário |

---

## 5. Formulação matemática da tomada de decisão

A rentabilidade esperada de um cliente $i$ que recebe um limite $L_i$ é composta por dois termos:

- **Receita esperada de interchange:** $r \cdot u \cdot L_i$, onde $r = 0{,}0175$ é a taxa fixa de interchange e $u = 0{,}75$ é a taxa de utilização média do limite.
- **Perda esperada (Expected Loss):** $PD_i \cdot LGD \cdot L_i$, representando a fração esperada do limite que será perdida em caso de inadimplência.

Ambos os termos são lineares em $L_i$ dado que $r$, $u$, $LGD$ e $PD_i$ são constantes para cada cliente. A rentabilidade líquida esperada por unidade de limite é portanto:

$$\pi_i = r \cdot u - PD_i \cdot LGD$$

Nota-se que $\pi_i > 0$ somente quando $PD_i < \frac{r \cdot u}{LGD}$. Clientes acima desse limiar têm $\pi_i < 0$, fazendo com que o modelo tenda a não ofertá-los ou a reduzir seus limites.

A propensão de conversão $p_i$ pondera a rentabilidade pelo fato de que o cliente precisa contratar o produto para gerar receita. A **função objetivo** é:

$$\max \sum_{i=1}^{N} p_i \cdot (r \cdot u - PD_i \cdot LGD) \cdot L_i$$

---

## 6. Restrições que impactam a solução ótima

As restrições a seguir delimitam o espaço de soluções viáveis, garantindo que a solução ótima seja operacionalmente aplicável e alinhada à política de crédito do banco.

---

**R1 — Elegibilidade (filtro duro)**

Clientes com perfil restrito não podem receber oferta, independentemente de sua rentabilidade esperada.

$$x_i = 0 \quad \forall\ i : F_i = 1$$

*Justificativa econômica:* o campo `flag_filtros` representa exclusões de política de crédito (compliance, risco legal, regras de negócio). São filtros conceituais, não baseados em modelo, e devem ser respeitados como restrição dura independentemente do retorno esperado calculado.

---

**R2 — Limite mínimo de concessão**

Caso o cliente seja aprovado, o limite não pode ser inferior a R$ 200.

$$L_i \geq L_{\min} \cdot x_i \quad \forall\ i$$

*Justificativa econômica:* limites muito baixos têm baixa atratividade para o cliente e geram custos operacionais de emissão e gestão sem retorno proporcional.

---

**R3 — Inadimplência física da carteira**

A inadimplência física média da carteira ofertada não pode superar o teto $\overline{PD}^{\text{ref}}$, valor fornecido diretamente pelo parceiro para cada safra.

$$\sum_{i=1}^{N} x_i \cdot PD_i \leq \overline{PD}^{\text{ref}} \cdot \sum_{i=1}^{N} x_i$$

$\overline{PD}^{\text{ref}}$ é um parâmetro externo ao modelo, definido e fornecido pelo Banco Pan.

*Justificativa econômica:* impede que a seleção de clientes ofertados resulte em uma carteira com perfil de risco médio pior do que o tolerado pelo banco. Controla o risco em termos de quantidade esperada de clientes inadimplentes.

---

**R4 — Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$, valor fornecido diretamente pelo parceiro para cada safra.

$$\sum_{i=1}^{N} PD_i \cdot L_i \leq \overline{PD}^{\text{fin,ref}} \cdot \sum_{i=1}^{N} L_i$$

$\overline{PD}^{\text{fin,ref}}$ é um parâmetro externo ao modelo, definido e fornecido pelo Banco Pan. Como R5 garante $L_i = 0$ para clientes não ofertados, a somatória percorre efetivamente apenas os clientes com oferta ativa.

*Justificativa econômica:* complementa R3 ao controlar o risco ponderado pela exposição financeira. Um cliente com PD alta e limite alto representa perda esperada desproporcional em termos monetários; esta restrição impede que a carteira concentre esse perfil mesmo que a média simples de R3 seja respeitada.

---

**R5 — Domínio e acoplamento entre oferta e limite**

O limite de cada cliente é restrito ao intervalo $[L_{\min}, L_{\max}]$ quando há oferta, e forçado a zero quando não há.

$$L_{\min} \cdot x_i \leq L_i \leq L_{\max} \cdot x_i \quad \forall\ i$$

Esta restrição cumpre dois papéis simultaneamente: impõe o limite mínimo de R$ 200 e o máximo de R$ 25.000 para clientes ofertados ($x_i = 1$), e garante $L_i = 0$ para clientes não ofertados ($x_i = 0$).

$$x_i \in \{0, 1\}, \quad L_i \geq 0 \quad \forall\ i$$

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

### 9.3 Restrições e preços-sombra

Enquanto a seção 9.2 analisou a sensibilidade dos **coeficientes da função objetivo** (até onde $r$, $LGD$ ou $PD_i$ podem variar sem mudar a solução ótima), esta seção analisa a face complementar da análise dual: a sensibilidade do **lado direito das restrições**. Resolver o LP entrega a solução primal, isto é, quanto ofertar a cada cliente. A análise dual responde quanto vale relaxar cada restrição na margem e o que falta para clientes rejeitados entrarem na carteira. Três objetos suportam essa leitura: as folgas das restrições, os preços-sombra e os custos reduzidos.

#### 9.3.1 Limites das restrições e folgas

A folga de uma restrição $a_j^\top L \leq b_j$ é $s_j = b_j - a_j^\top L^*$. Restrições com $s_j = 0$ são **ativas** (*binding*); pelo teorema das folgas complementares, apenas estas podem ter preço-sombra estritamente positivo (Bertsimas; Tsitsiklis, 1997).

| Restrição | Folga | Leitura de negócio quando ativa |
|-----------|-------|---------------------------------|
| R1: $L_i \leq C_i$ | $C_i - L_i^*$ | A capacidade individual do cliente $i$ é o gargalo. |
| $L_i \leq L_{\max}$ | $L_{\max} - L_i^*$ | O teto de política é o gargalo, não a capacidade. |
| R4 (PD financeira) | $\overline{PD}^{\text{fin,ref}} \cdot \sum_i L_i^* - \sum_i PD_i \cdot L_i^*$ | O apetite de risco da carteira é o gargalo. |

Identificar quais restrições estão ativas é um diagnóstico imediato de **onde a carteira está pressionada**, e portanto de qual alavanca (capacidade, política, apetite de risco) tem maior potencial de destrancar valor. O *ranging* do RHS, fornecido pelo solver, delimita o intervalo no qual o preço-sombra associado permanece válido; fora dele, é preciso reotimizar.

#### 9.3.2 Preços-sombra

O preço-sombra de uma restrição é a derivada parcial do valor ótimo em relação ao seu RHS:

$$y_j^* = \frac{\partial Z^*}{\partial b_j}$$

Em palavras: quantos reais de retorno esperado o banco ganha para cada R\$ 1 (ou unidade) de afrouxamento da restrição, dentro da faixa de validade. No nosso modelo, isso fornece três ferramentas:

1. **Priorização de capacidade.** $y_i^{C}$ ranqueia clientes pelo valor marginal de R\$ 1 extra de capacidade comprovada. É útil para campanhas de atualização cadastral, comprovação de renda ou redução de saldos a vencer (que aumentam $\Delta C_i$).
2. **Custo do controle de risco.** $y^{R4}$ traduz cada ponto-base de aperto em $\overline{PD}^{\text{fin,ref}}$ em reais de produção financeira perdida. É a base quantitativa para a conversa entre Data Science e Política sobre apetite de risco.
3. **Custo reduzido dos rejeitados.** Para clientes com $L_i^* = 0$, o custo reduzido $\bar c_i = p_i (r u - PD_i \cdot LGD)$ informa quanto o coeficiente precisaria melhorar para o cliente entrar na carteira. É a contraparte, vista do lado das restrições, da análise de $r_{\min, i}$ feita em 9.2: enquanto 9.2 calcula a taxa $r$ mínima para manter um cliente aprovado, o custo reduzido quantifica o gap entre o coeficiente atual e o ponto onde o cliente passaria a ser ofertado, individualizado por perfil.

#### 9.3.3 Exemplo numérico

Para preservar a continuidade com o caso hipotético da seção 7.1 e com a análise de 9.2, o exemplo a seguir aproveita o cliente D (único rentável aos parâmetros atuais) e adiciona dois clientes complementares, G e H, posicionados na **região crítica** entre $PD^* \approx 1{,}64\%$ e o limiar antigo de 2,19%. Esses são exatamente os clientes que, segundo a análise de 9.1, foram expulsos da carteira pelo aperto do LGD de 0,60 para 0,80 e cuja sensibilidade marginal é mais informativa.

Parâmetros vigentes: $r = 0{,}0175$, $u = 0{,}75$, $LGD = 0{,}80$, logo $r u = 0{,}013125$ e $PD^* = r u / LGD \approx 1{,}64\%$.

| Cliente | $PD_i$ | $C_i$ (R\$) | $p_i$ | $\pi_i = r u - PD_i \cdot LGD$ | $c_i = p_i \cdot \pi_i$ |
|---------|--------|-------------|-------|--------------------------------|-------------------------|
| D | 0,010 | 5.000 | 0,90 | +0,005125 | +0,004613 |
| G | 0,015 | 8.000 | 0,80 | +0,001125 | +0,000900 |
| H | 0,018 | 4.000 | 0,75 | $-$0,001275 | $-$0,000956 |

Considerando $\overline{PD}^{\text{fin,ref}} = 0{,}015$ (R4 inativa neste recorte), a solução ótima leva D e G ao teto da capacidade e exclui H:

$$L_D^* = 5.000, \quad L_G^* = 8.000, \quad L_H^* = 0, \quad Z^* \approx R\$\ 30{,}27$$

**Preços-sombra das R1 ativas:**

$$y_D^{C} = 0{,}004613, \quad y_G^{C} = 0{,}000900, \quad y_H^{C} = 0$$

Cada R\$ 1 adicional de capacidade comprovada do cliente D gera R\$ 0,0046 de retorno esperado; para G, R\$ 0,0009. Para H, capacidade adicional não vale nada na margem, pois o cliente é estruturalmente não rentável aos parâmetros vigentes. Esse ranking diz ao time de crédito que, se for investir em atualização cadastral ou comprovação de renda, D tem cinco vezes mais valor marginal por real adicional de capacidade do que G.

**Custo reduzido de H:** $\bar c_H = -0{,}000956$. Para H entrar na carteira, seu coeficiente precisaria subir em pelo menos 0,000956. Traduzindo: $PD_H$ teria que cair de 1,80% para no máximo 1,64% (o limiar de rentabilidade), ou $r$ teria que subir de 1,75% para cerca de 1,92%. Esse último número conversa diretamente com o $r_{\min, i}$ de 9.2 e mostra que H está muito mais próximo da carteira do que os clientes A e F daquela seção, cujo $r_{\min}$ era 2,13%.

**Cenário com R4 ativa.** Se o teto de risco fosse mais apertado, por exemplo $\overline{PD}^{\text{fin,ref}} = 0{,}012$, a solução acima violaria R4 (PD ponderada da carteira: $\frac{0{,}010 \cdot 5000 + 0{,}015 \cdot 8000}{13.000} \approx 1{,}31\%$). O solver rebalancearia cortando $L_G^*$ (cliente com maior PD entre os ofertados) até atingir o teto, derrubando $Z^*$. A queda no retorno seria o custo total do aperto, e o preço-sombra $y^{R4}$ correspondente quantificaria esse custo na margem, fornecendo o número que sustenta a discussão sobre calibração de $\overline{PD}^{\text{fin,ref}}$ com a área de Política.

Essa leitura, o que vale relaxar, em quanto, e até onde, transforma o LP de uma caixa de otimização em um instrumento de diagnóstico estratégico da carteira.

---

### 9.4 Tomada de decisão em ambiente real

Os parâmetros do LP, $PD_i$, $LGD$, $u$, $C_i$, $p_i$ e os tetos de risco, não são fixos: variam com o ciclo macroeconômico, o perfil das safras e a postura regulatória. Esta seção articula o LP determinístico construído com a operação real de crédito.

**Recalibração periódica como rotina.** A separação institucional entre Data Science (que produz $PD_i$, $p_i$, $C_i$) e Política (que define $\overline{PD}^{\text{ref}}$, $\overline{PD}^{\text{fin,ref}}$, $L_{\max}$, $LGD$), citada pelo parceiro no kickoff, é uma escolha voltada justamente a esta dinâmica. O modelo deve ser reotimizado a cada safra, e a análise dual regenerada para detectar mudanças no gargalo: quando o conjunto de restrições ativas muda, a leitura estratégica da carteira muda junto.

**Cenários de estresse via reotimização.** Sem recorrer a programação estocástica (fora do escopo), a incerteza é tratada por execução do LP com parâmetros perturbados em três famílias:

* *Estresse de risco*: aumentar $LGD$ e $PD_i$. A seção 9.1 já apresentou a instância concreta deste exercício, mostrando que o limiar de rentabilidade cai de $PD < 2{,}19\%$ para $PD < 1{,}64\%$ quando $LGD$ sobe de 0,60 para 0,80, expulsando fatias inteiras da base elegível.
* *Estresse de demanda*: reduzir $u$ e $p_i$, comprimindo o lado da receita.
* *Estresse de capacidade*: reduzir $C_i$ globalmente. Os preços-sombra das R1 mostram exatamente quais clientes mais sofrem em retorno esperado.

A composição da carteira sob cada cenário (quem entra, quem sai, quem tem limite cortado) sustenta decisões diante da incerteza.

**Negociação quantitativa do apetite de risco.** O preço-sombra de R4 traduz política em dinheiro: cada ponto-base de relaxamento da inadimplência tolerada se converte em volume monetário concreto de produção. Inversamente, quando $y^{R4}$ é baixo, a restrição não está doendo e há espaço para apertá-la sem custo material. A dualidade LP serve, neste sentido, como linguagem comum entre áreas técnicas e estratégicas, complementando a análise de coeficientes da seção 9.2: 9.2 informa quanto cada parâmetro pode variar antes de mudar a decisão; 9.3 informa quanto vale a pena relaxar cada restrição quando a decisão de mudar parte do próprio banco.

**Limitações e direções de evolução.** O LP usa parâmetros pontuais, sem representar a distribuição da qual são estimativas. Soluções podem ser frágeis sob realizações adversas (Bertsimas; Sim, 2004). Extensões naturais, fora do escopo do projeto: otimização robusta (preserva linearidade), programação estocástica de dois estágios, e reotimização *rolling-horizon* com aprendizagem dos parâmetros a cada nova safra.

**Síntese operacional.** O modelo entrega três produtos para a tomada de decisão, cada um com horizonte e usuário específicos:

| Horizonte | Produto do LP | Decisão suportada | Usuário |
|-----------|---------------|-------------------|---------|
| Mensal (safra) | $L_i^*$ por cliente | Atribuição de limite pré-aprovado | Esteira de concessão |
| Mensal a trimestral | Preços-sombra e custos reduzidos | Priorização de melhorias (cadastro, cross-sell, recalibração) | Data Science / Crédito |
| Trimestral a anual | Análise de cenários e estresse | Calibração de apetite de risco e tetos de política | Política de Crédito / Liderança |

A força do modelo está em fornecer uma gramática estruturada para que cada nível da organização raciocine sobre crédito a partir de um mesmo objeto matemático: da oferta individual ao cliente, no horizonte operacional, à calibração estratégica do apetite de risco da instituição, no horizonte tático.

---

#### Referências adicionais

BERTSIMAS, D.; SIM, M. The price of robustness. **Operations Research**, v. 52, n. 1, p. 35–53, 2004.

BIRGE, J. R.; LOUVEAUX, F. **Introduction to Stochastic Programming**. 2. ed. New York: Springer, 2011.

## Referências

HILLIER, F. S.; LIEBERMAN, G. J. **Introduction to Operations Research**. 10. ed. New York: McGraw-Hill, 2015.

BERTSIMAS, D.; TSITSIKLIS, J. N. **Introduction to Linear Optimization**. Belmont: Athena Scientific, 1997.

BASEL COMMITTEE ON BANKING SUPERVISION. **International Convergence of Capital Measurement and Capital Standards: A Revised Framework** (Basel II). Bank for International Settlements, 2004.

SIDDIQI, N. **Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring**. New Jersey: John Wiley & Sons, 2006.

THOMAS, L. C.; EDELMAN, D. B.; CROOK, J. N. **Credit Scoring and Its Applications**. Philadelphia: SIAM, 2002.

ANDERSON, R. **The Credit Scoring Toolkit: Theory and Practice for Retail Credit Risk Management**. Oxford: Oxford University Press, 2007.

MORO, S.; CORTEZ, P.; RITA, P. A data-driven approach to predict the success of bank telemarketing. **Decision Support Systems**, v. 62, p. 22–31, 2014.

BERTSIMAS, D.; SIM, M. The price of robustness. **Operations Research**, v. 52, n. 1, p. 35–53, 2004.

BIRGE, J. R.; LOUVEAUX, F. **Introduction to Stochastic Programming**. 2. ed. New York: Springer, 2011.
