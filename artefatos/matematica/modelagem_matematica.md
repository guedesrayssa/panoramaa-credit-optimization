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
| `pd_produto` | Probabilidade de inadimplência no produto cartão, derivada do `score_interno` e recalibrada por buckets para PD anual (Y1) | Parâmetro central de risco PD_i calibrada na função objetivo e na restrição R2 |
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
| `LGD` — Loss Given Default | **0,80** | Fornecido pelo parceiro | Banco Pan |
| `PD_ref` — teto de inadimplência física | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |
| `PD_fin_ref` — teto de inadimplência financeira | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |

---

## 3. Objetivo

O objetivo do modelo é **maximizar a rentabilidade esperada total da carteira de clientes ofertados**, definida como a diferença entre a receita anualizada de interchange e a perda esperada por inadimplência, ponderada pela probabilidade de conversão de cada cliente.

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
| $PD_i$ | Probabilidade de inadimplência do cliente $i$ após recalibração anual (Y1) | `pd_produto` recalibrada |
| $p_i$ | Probabilidade de conversão do cliente $i$ dado que recebe oferta | `score_propensao_contrato` (normalizado para [0,1]) |
| $F_i$ | Flag de restrição dura de concessão, $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa sobre o volume transacionado | **0,0175** (1,75%) |
| $u$ | Taxa de utilização média do limite (fração do limite efetivamente usada) | **0,75** (75%) |
| $LGD$ | Loss Given Default, fração do limite perdida em caso de default | **0,80** Valor confirmado pelo parceiro |
| $T$ | Janela temporal em meses para anualizar a receita esperada | **12** |
| $\alpha_{f(i)}$ | Fator de alavancagem associado à faixa de risco do cliente $i$ | Definido por tabela de risco |
| $\overline{PD}^{\text{ref}}$ | Teto de inadimplência física da carteira, valor único fornecido pelo parceiro | Fornecido pelo parceiro |
| $\overline{PD}^{\text{fin,ref}}$ | Teto de inadimplência financeira ponderada, valor único a ser fornecido pelo parceiro | Fornecido pelo parceiro |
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

#### 5.1.1 Recalibração da PD

Antes dos filtros, a PD bruta `pd_produto` é recalibrada para uma PD anual (Y1) por faixas de risco. O valor calibrado substitui o PD bruto em todas as equações do modelo.

**Dicionário de recalibração**

| Faixa | Intervalo de pd_produto bruto | PD calibrada Y1 | Tipo de mapeamento |
|---|---|---|---|
| F01 | 0,02 a 0,04 | 0,00% | valor fixo |
| F02 | 0,05 a 0,14 | 1,96% | valor fixo |
| F03 | 0,15 | 2,73% | valor fixo |
| F04 | 0,16 a 0,17 | 3,89% | valor fixo |
| F05 | 0,18 a 0,20 | 4,12% | valor fixo |
| F06 | 0,21 a 0,24 | 4,62% a 4,69% | intervalo |
| F07 | 0,25 a 0,28 | 5,75% | valor fixo |
| F08 | 0,29 a 0,30 | 6,56% | valor fixo |
| F09 | 0,31 a 0,36 | 7,70% a 8,19% | intervalo |
| F10 | 0,37 a 0,43 | 9,57% | valor fixo |
| F11 | 0,44 a 0,45 | 14,10% | valor fixo |
| F12 | 0,46 a 0,57 | 21,43% a 21,54% | intervalo |
| F13 | 0,58 a 0,61 | 25,00% | valor fixo |
| F14 | 0,62 | 26,19% | valor fixo |
| F15 | >= 0,63 | 28,57% | saturacao |

Os intervalos sao aplicados de forma sequencial, garantindo mapeamento unico por cliente. Essa recalibracao alinha a PD a uma referencia anual e reduz distorcoes por faixa, o que melhora a estabilidade da restricao de risco da carteira.

#### 5.1.2 Alavancagem de risco alpha

A faixa de risco $f(i)$ e o fator $\alpha_{f(i)}$ sao calculados no pre-processamento a partir da PD calibrada. Essa classificacao define o teto efetivo de capacidade antes do solver, de modo que o valor de $\alpha$ entra como parametro constante na otimizacao e preserva a linearidade do modelo.

**Tabela de alavancagem por faixa de risco**

| Faixa de risco | Intervalo de PD calibrada | $\alpha$ | Leitura de concessao |
|---|---|---|---|
| Nivel 1 | PD <= 4% | 1,5 | expansao |
| Nivel 2 | 4% < PD <= 8% | 1,2 | expansao moderada |
| Nivel 3 | 8% < PD <= 15% | 1,0 | neutra |
| Nivel 4 | 15% < PD <= 22% | 0,7 | reducao |
| Nivel 5 | PD > 22% | 0,3 | reducao forte |

Com $\alpha$ acima de 1, a capacidade de pagamento pode ser ampliada para faixas de menor risco. Com $\alpha$ abaixo de 1, a capacidade e reduzida para conter exposicao nas faixas de maior risco.

Antes de enviar os dados ao solver, aplicamos regras de exclusão para reduzir a dimensionalidade do problema e garantir o cumprimento de políticas inegociáveis do banco:

1. **Filtro de Elegibilidade (Antiga R1):** Clientes com perfil restrito (`flag_filtros = 1`) são sumariamente removidos da base de candidatos.
2. **Filtro de Retorno Esperado Negativo:** A rentabilidade esperada de um cliente $i$ que recebe um limite $L_i$ é composta pela receita esperada de interchange anualizada ($T \cdot r \cdot u \cdot L_i$) menos a perda esperada por inadimplência ($PD_i \cdot LGD \cdot L_i$). A rentabilidade líquida esperada por unidade de limite é portanto:
$$\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$$
Nota-se que $\pi_i > 0$ somente quando $PD_i < \frac{T \cdot r \cdot u}{LGD}$. Clientes que não satisfazem essa equação geram prejuízo marginal e são excluídos previamente.

O conjunto resultante de clientes elegíveis enviados ao solver será denotado por $S$.

### 5.2 Formulação matemática da Otimização (Modelo LP)

A **função objetivo** agora atua apenas sobre o subconjunto $S$ de clientes pré-aprovados e busca maximizar o retorno, ponderado pela propensão de conversão $p_i$:

$$\max \sum_{i \in S} p_i \cdot (T \cdot r \cdot u - PD_i \cdot LGD) \cdot L_i$$

#### 5.2.1 Janela temporal T

A constante $T = 12$ representa uma janela anualizada de análise para compatibilizar a receita esperada com o PD anual do modelo. A escolha de 12 meses foi suportada pela comparação entre janelas históricas e a razão over/PD observada na carteira. A regra prática do negócio considera a razão over/PD esperada entre 24% e 25%.

**Validação da janela temporal**

| Janela hipotetica de PD | Razao esperada | Delta vs observado (4,28) | Status |
|---|---|---|---|
| 3 meses | 1,00 | nao aplicavel | rejeitada |
| 6 meses | 1,93 | nao aplicavel | rejeitada |
| 12 meses (Y1) | 3,58 | +0,70 | referencia anual |
| 15 meses | 4,46 | -0,18 | mais proxima |
| 18 meses | 4,99 | -0,71 | avaliada |
| 22 meses (tempo medio de uso) | 5,82 | -1,54 | avaliada |
| 24 meses | 6,20 | -1,92 | avaliada |
| 36 meses | 8,12 | nao aplicavel | rejeitada |
| 48 meses | 9,54 | nao aplicavel | rejeitada |

Apesar de a janela de 15 meses apresentar maior proximidade estatistica em relacao ao valor observado, a janela de 12 meses foi mantida por alinhamento metodologico com a definicao anual de PD utilizada nos modelos de risco do negocio. Essa escolha preserva comparabilidade entre safras e evita reescalar a PD para janelas nao anuais, o que poderia inflar a receita esperada sem ganho equivalente de controle de risco.

---

## 6. Restrições LP que impactam a solução ótima

Com a remoção das variáveis binárias, o modelo de otimização passa a lidar apenas com restrições contínuas, sendo muito mais rápido e resolúvel para grandes bases.

**R1: Teto da Capacidade de Pagamento com Alavancagem de Risco**

O limite concedido não pode ultrapassar a capacidade de pagamento mensal ajustada pela alavancagem de risco, nem o limite máximo de concessão.

$$L_i \leq \min(\alpha_{f(i)} \cdot C_i, L_{\max}) \quad \forall\ i \in S$$

Onde $\alpha_{f(i)}$ e definido pela faixa de risco do cliente $i$, calculada no pre-processamento a partir da PD calibrada. O solver recebe $\alpha$ como parametro constante, portanto nao altera a linearidade do modelo.

*Justificativa econômica:* Corrige a falha de atribuir limites massivos a clientes altamente rentaveis, mas sem lastro financeiro, e ajusta a concessao a faixa de risco do cliente. A regra de alavancagem induz uma relacao monotona entre risco e limite, reduzindo a exposicao nas faixas de maior PD antes mesmo da otimizacao.

**R2: Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$. Reorganizando a equação para o padrão linear de solvers:

$$\sum_{i \in S} (PD_i - \overline{PD}^{\text{fin,ref}}) \cdot L_i \leq 0$$

*Justificativa econômica:* Controla a exposição financeira ao risco, impedindo

**R3: Não-negatividade**

$$L_i \geq 0 \quad \forall\ i \in S$$

*(Nota sobre Inadimplência Física):* A restrição física (não superar o teto $\overline{PD}^{\text{ref}}$) não pode ser perfeitamente controlada de forma endógena em um modelo LP sem variáveis inteiras. Ela passa a ser monitorada no Pós-processamento.

### 6.1 Pós-processamento (Tratamento de Limites e Ajustes Finais)

Após o solver retornar os valores ótimos de $L_i$ para cada cliente do conjunto $S$, aplicamos as seguintes regras para adequação ao negócio:

1. **Aplicação do Limite Mínimo (Piso):** O limite mínimo de concessão é R$ 200. Caso o solver retorne um valor ótimo que esteja no intervalo $0 < L_i < 200$ (geralmente por aperto em R2 ou baixa capacidade de pagamento), esse limite será **zerado** ($L_i = 0$). Limites muito baixos têm baixa atratividade e geram custos operacionais sem retorno proporcional.
2. **Validação da Inadimplência Física:** Avalia-se a média simples de $PD_i$ dos clientes que restaram com $L_i \geq 200$. Caso a métrica ultrapasse $\overline{PD}^{\text{ref}}$ (o que é improvável, dado o filtro de retorno positivo na etapa 1), a base sofrerá um corte bottom-up removendo os clientes de maior $PD_i$ até o cumprimento da meta.

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada e o resultado do modelo para cada perfil avaliado sob a nova modelagem de Programação Linear contínua.

Parâmetros adotados neste exemplo: $r = 0{,}0175$ (1,75% de interchange), $u = 0{,}75$ (75% de utilização), $LGD = 0{,}80$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{ref}} = 0{,}08$.

| Cliente | PD_i | C_i (R$) | p_i | π_i = r·u − PD·LGD  | Limite ótimo L_i* (R$) |
|---|---|---|---|---|---|
| A | 0,02 | 2.000 | 0,75 | −0,00288 | 0 (Filtrado no Pré-processamento) |
| B | 0,05 | 1.500 | 0,60 | −0,02688 | 0 (Filtrado no Pré-processamento) |
| C | 0,03 | 3.000 | 0,80 | −0,01088 | 0 (Filtrado no Pré-processamento) |
| D | 0,01 | 5.000 | 0,90 | +0,00513 | **5.000** (Limitado por C_i) |
| E | 0,08 | 1.000 | 0,50 | −0,05088 | 0 (Filtrado no Pré-processamento) |
| F | 0,02 | 4.000 | 0,85 | −0,00288 | 0 (Filtrado no Pré-processamento) |

**Interpretação:** Com $r \cdot u = 0{,}013125$ e o novo LGD oficial de $0{,}80$, o limiar de rentabilidade tornou-se extremamente rigoroso, exigindo $PD_i < 0{,}013125 / 0{,}80 \approx 0{,}0164$ (1,64%). Nesse cenário, os clientes A, B, C, E e F possuem $\pi_i < 0$ e nem sequer entram no solver, sendo barrados no pré-processamento. Apenas o cliente D (com PD de 1%) apresenta retorno marginal positivo. Diferente da formulação anterior (que alocaria o teto de R$ 25.000 às cegas), a nova formulação LP restringe o limite concedido ao cliente D à sua capacidade de pagamento individual ($C_i = 5.000$).

## 8. Análise crítica

O modelo é consistente com o escopo de otimização linear, mas possui limitações relevantes: (i) usa um $u$ fixo e um $LGD$ único, ignorando heterogeneidade de comportamento e de recuperação; (ii) assume estabilidade de $PD_i$ e $p_i$ dentro da safra, embora esses scores possam sofrer drift temporal e viés amostral.

Outra limitação é que a base histórica de limites ofertados é pequena e restrita, o que dificulta calibrar com precisão os parâmetros de referência e validar o modelo em toda a carteira elegível.

Como próximo passo da modelagem, recomenda-se incorporar a capacidade de pagamento do cliente ($C_i$) de forma explícita na formulação, de modo a substituir a decisão puramente binária por uma relação mais aderente ao perfil financeiro do cliente, sem abandonar a estrutura linear do modelo.

Quanto à sensibilidade, se $LGD$ aumentar ou $u$ cair, o termo $r \cdot u - PD_i \cdot LGD$ diminui, reduzindo o número de clientes rentáveis e, em geral, o volume aprovado; já uma queda em $LGD$ ou aumento em $u$ tende a ampliar a produção financeira, mas exige reforço no controle de risco. Ambas situações podem exigir da empresa recalibrações periódicas, sob risco de aprovar uma carteira cuja perda esperada real supere o tolerado pelas restrições R3 e R4.

---

## 9. Análise de Sensibilidade

### 9.1 Aplicação prática

**Impacto Concreto do LGD Oficial (0,80) na Concessão de Crédito**

Para ilustrar a sensibilidade do modelo de forma prática, vamos analisar o impacto da taxa de perda dada a inadimplência ($LGD$). O parceiro definiu o $LGD$ oficial em **0,80**. Com a receita fixa em 1,31% do limite concedido ($r \cdot u = 1,75\% \cdot 75\%$), o ponto de equilíbrio marginal ocorre em $PD \approx 1,64\%$. Como demonstrado na tabela de caso hipotético, essa restrição é severa: clientes com $PD = 2\%$ (como os clientes A e F) geram uma perda esperada de 1,60% ($2\% \cdot 0,80$), que supera a receita de 1,31%. Logo, eles geram retorno negativo ($\pi_i < 0$) e são cortados da carteira.

No entanto, se avaliarmos um cenário otimista onde o banco consegue melhorar suas políticas de cobrança e recuperação de garantias, reduzindo o $LGD$ para **0,60**, a dinâmica muda. A perda esperada desses mesmos clientes (A e F) cairia para 1,20% ($2\% \cdot 0,60$). Como 1,20% é inferior à receita de 1,31%, a operação voltaria a ser lucrativa. O ponto de equilíbrio subiria de 1,64% para cerca de 2,19%, permitindo a aprovação de R$ 2.000 para o cliente A e R$ 4.000 para o cliente F. 

Isso demonstra como o time de crédito deve monitorar a recuperação ($LGD$) continuamente: o patamar atual de 0,80 expulsa automaticamente fatias inteiras da base elegível para proteger a rentabilidade, tornando a carteira muito mais conservadora.

### 9.2 Variações na função objetivo

A função objetivo do modelo é:

$$\max \sum_{i \in S} p_i \cdot \pi_i \cdot L_i$$

$$\pi_i = r \cdot u - PD_i \cdot LGD$$

A eliminação de $x_i$ tornou a FO estritamente linear, e a absorção da elegibilidade pelo pré-processamento tornou o impacto de cada coeficiente mais direto e interpretável.

**Classificação dos coeficientes por criticidade**

| Coeficiente | Escopo | Criticidade | Justificativa |
|---|---|---|---|
| $PD_i$ | Individual | Alta | Determina $\pi_i$ de cada cliente; pequenas variações definem quem entra ou sai da carteira na margem |
| $r$ | Global | Alta | Afeta todos os clientes simultaneamente; sujeito a variações regulatórias das bandeiras |
| $LGD$ | Global | Alta | Choque sistêmico com alavancagem direta sobre o limiar $PD^*$; uma variação de 0,20 no $LGD$ desloca o ponto de equilíbrio em ≈0,55 p.p., podendo expulsar ou reincorporar fatias inteiras da carteira |
| $u$ | Global | Média | Relativamente estável; varia por comportamento de safra |
| $p_i$ | Individual | Média | Pondera o retorno mas não altera o limiar de rentabilidade $\pi_i > 0$ |

Os coeficientes globais ($r$, $u$, $LGD$) afetam a carteira inteira como um choque sistêmico — quando variam, o ponto de equilíbrio $PD^* = \frac{r \cdot u}{LGD}$ se desloca para toda a base. Já $PD_i$ é individual e é o que efetivamente diferencia quem entra ou sai na margem.

Embora o $LGD$ já tenha sido analisado em profundidade na seção 9.1, vale reforçar seu papel na função objetivo: por ser um coeficiente global, uma variação em $LGD$ desloca o ponto de equilíbrio $PD^*$ para toda a carteira simultaneamente. Com $LGD = 0,80$, o limiar é $PD^* \approx 1,64\%$. Se o banco conseguisse reduzir para $LGD = 0,60$ — via melhoria nas políticas de cobrança e recuperação de garantias — o limiar subiria para $PD^* \approx 2,19\%$, reincorporando à carteira todos os clientes com $PD_i$ entre 1,64% e 2,19% que hoje são barrados. É o coeficiente com maior alavancagem sistêmica do modelo.


**Intervalo de otimalidade e análise formal**

Na análise de sensibilidade formal de um modelo LP, o conceito central para a função objetivo é o **intervalo de otimalidade**: o intervalo dentro do qual um coeficiente pode variar sem que a solução ótima mude — ou seja, sem que a decisão sobre quais clientes recebem limite se altere.

No modelo de vocês, o coeficiente da FO para cada cliente $i$ é $p_i \cdot \pi_i$, onde $\pi_i = r \cdot u - PD_i \cdot LGD$. A solução ótima permanece a mesma enquanto a **ordem de rentabilidade entre os clientes não muda** — isto é, enquanto nenhum cliente com $\pi_i > 0$ passa a ter $\pi_i \leq 0$, e vice-versa.

Isso torna o intervalo de otimalidade de $r$ diretamente calculável para cada cliente. Um cliente $i$ permanece na carteira enquanto:

$$r \cdot u - PD_i \cdot LGD > 0 \quad \Rightarrow \quad r > \frac{PD_i \cdot LGD}{u} = r_{\min,i}$$

Abaixo de $r_{\min,i}$, o cliente $i$ passa a gerar retorno negativo e a solução ótima muda: ele é removido da carteira.

**Exemplo numérico: intervalo de otimalidade de $r$ por cliente**

Parâmetros base: $r = 0,0175$, $u = 0,75$, $LGD = 0,80$.

| Cliente | $PD_i$ | $r_{\min,i}$ | Aprovado hoje? | $r$ mínimo para permanecer |
|---|---|---|---|---|
| A | 0,02 | ≈ 2,13% | Não ($r < r_{\min}$) | Precisaria de $r > 2{,}13\%$ |
| D | 0,01 | ≈ 1,07% | Sim | Sai da carteira se $r$ cair abaixo de 1,07% |
| F | 0,02 | ≈ 2,13% | Não ($r < r_{\min}$) | Precisaria de $r > 2{,}13\%$ |

O cliente D, único aprovado no exemplo hipotético, tem um intervalo de otimalidade de $r$ entre **1,07% e +∞**. O $r$ atual de 1,75% está confortavelmente dentro desse intervalo, com uma folga de 0,68 p.p. antes de a solução ótima mudar. Já os clientes A e F só entrariam na carteira se $r$ superasse 2,13%, o que exigiria uma revisão contratual significativa nas taxas de interchange.

**Conclusão**

A análise do intervalo de otimalidade revela que a solução atual é **robusta para o cliente D**: o interchange poderia cair até 1,07% sem alterar a decisão de aprová-lo. Por outro lado, o modelo é estruturalmente conservador para clientes com $PD_i \geq 2\%$: mesmo com folga razoável em $r$, eles não entram na carteira com os parâmetros atuais. Monitorar a distância entre $r$ vigente e $r_{\min,i}$ para os clientes na margem da carteira é o que permite ao time de crédito antecipar mudanças na composição da carteira antes que elas ocorram.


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
