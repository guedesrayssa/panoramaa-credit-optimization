# Modelagem Matemática para Definição de Limites de Crédito

## Índice

- [1. Contexto do problema](#1-contexto-do-problema)
- [2. Dados disponíveis](#2-dados-disponíveis)
- [3. Objetivo](#3-objetivo)
- [4. Definições e Variáveis](#4-definições-e-variáveis)
- [5. Fluxo de Decisão: Pré-processamento, Otimização e Pós-processamento](#5-fluxo-de-decisão-pré-processamento-otimização-e-pós-processamento)
- [6. Restrições LP que impactam a solução ótima](#6-restrições-lp-que-impactam-a-solução-ótima)
- [7. Tabelas de caso hipotético](#7-tabelas-de-caso-hipotético)
- [8. Análise crítica](#8-análise-crítica)
- [9. Análise de Sensibilidade](#9-análise-de-sensibilidade)
  - [9.1 Aplicação prática](#91-aplicação-prática)
  - [9.2 Variações na função objetivo](#92-variações-na-função-objetivo)
  - [9.3 Restrições e preços-sombra](#93-restrições-e-preços-sombra)
  - [9.4 Tomada de decisão em ambiente real](#94-tomada-de-decisão-em-ambiente-real)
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
| `pd_produto` | Probabilidade de inadimplência no produto cartão, derivada do `score_interno` via transformação `PD = 1 − score/1000` (aprox.) | Parâmetro central de risco PD_i na função objetivo e nas restrições R3/R4 (utilizado após recalibração descrita em 5.1.2) |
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
| `r` (taxa de interchange) | **1,75%** (0,0175) | Confirmado no kickoff | Banco Pan |
| `u` (taxa de utilização média do limite) | **75%** (0,75); intervalo aceitável: 70–80% | Confirmado no kickoff | Banco Pan |
| `L_min` (limite mínimo) | **R$ 200** | Confirmado no TAP | Banco Pan |
| `L_max` (limite máximo) | **R$ 25.000** | Confirmado no kickoff | Banco Pan |
| `LGD` (Loss Given Default) | **0,80** | Fornecido pelo parceiro | Banco Pan |
| `T` (horizonte de anualização) | **12 meses** | Definição padrão Y1 (ver 5.3) | Definição interna do modelo |
| `PD_ref` (teto de inadimplência física) | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |
| `PD_fin_ref` (teto de inadimplência financeira) | Valor único fornecido diretamente pelo parceiro por safra | Fornecido pelo parceiro | Banco Pan |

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
| $f(i)$ | Função que mapeia o cliente $i$ à sua faixa de risco (bucket) usada para definir $\alpha_{f(i)}$ |

### 4.2. Parâmetros

| Símbolo | Descrição | Valor / Fonte |
|---|---|---|
| $PD_i$ | Probabilidade de inadimplência **anual** (Y1) do cliente $i$, obtida pela recalibração da `pd_produto` bruta (ver 5.1.2) | `pd_produto` recalibrada |
| $p_i$ | Probabilidade de conversão do cliente $i$ dado que recebe oferta | `score_propensao_contrato` (normalizado para [0,1]) |
| $F_i$ | Flag de restrição dura de concessão: $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa sobre o volume transacionado (mensal) | **0,0175** (1,75%) |
| $u$ | Taxa de utilização média do limite (fração do limite efetivamente usada) | **0,75** (75%) |
| $T$ | Horizonte de anualização da receita, em meses | **12** (ver 5.3) |
| $LGD$ | Loss Given Default, fração do limite perdida em caso de default | **0,80** (valor confirmado pelo parceiro) |
| $C_i$ | Capacidade de pagamento mensal do cliente $i$ | `delta_capacidade_pagamento` (preferência); fallback para `capacidade_pagamento` quando a coluna delta não estiver presente |
| $\alpha_{f(i)}$ | Multiplicador de alavancagem de risco do cliente $i$, função da sua faixa de risco | Tabela com 5 níveis em $[0{,}3;\ 1{,}5]$ (ver 5.1.3) |
| $\overline{PD}^{\text{ref}}$ | Teto de inadimplência física da carteira | Fornecido pelo parceiro |
| $\overline{PD}^{\text{fin,ref}}$ | Teto de inadimplência financeira ponderada | Fornecido pelo parceiro |
| $L_{\min}$ | Limite mínimo de concessão | **R$ 200** |
| $L_{\max}$ | Limite máximo de concessão | **R$ 25.000** |

### 4.3. Variáveis de decisão

| Símbolo | Domínio | Descrição |
|---|---|---|
| $L_i$ | $\mathbb{R}_{+}$ | Limite de crédito contínuo atribuído ao cliente $i$ |

---

## 5. Fluxo de Decisão: Pré-processamento, Otimização e Pós-processamento

Para manter a escalabilidade computacional e focar o modelo estritamente em Programação Linear, a tomada de decisão foi dividida em três etapas sequenciais. Todos os ajustes que dependem de dados do cliente (recalibração da PD, cálculo do multiplicador $\alpha$ e resolução do $\min$ que define o teto de R1) são realizados **antes** do solver, em pré-processamento determinístico. O LP recebe, portanto, apenas coeficientes constantes multiplicando as variáveis $L_i$, satisfazendo a condição de linearidade em sentido estrito: a função objetivo é uma combinação linear das variáveis de decisão e cada restrição é uma desigualdade linear $a^\top L \leq b$ com $a$ e $b$ constantes.

### 5.1 Pré-processamento

Antes de enviar os dados ao solver, aplicamos quatro etapas sequenciais que reduzem a dimensionalidade do problema, ajustam parâmetros de risco e garantem o cumprimento de políticas inegociáveis do banco.

#### 5.1.1 Filtro de elegibilidade

Clientes com perfil restrito (`flag_filtros = 1`) são removidos da base de candidatos.

#### 5.1.2 Recalibração da PD

A `pd_produto` bruta apresenta superestimação na faixa baixa e subestimação na faixa alta quando comparada à inadimplência observada nas safras históricas. Aplicamos, portanto, uma função de recalibração determinística que mapeia cada faixa de `pd_produto` bruta a uma PD calibrada anual (Y1), usada como $PD_i$ no restante do pipeline.

A recalibração opera como um dicionário de faixas (buckets):

| `pd_produto` bruta | PD calibrada Y1 ($PD_i$) |
|---|---|
| 0,02 a 0,04 | 0,00% |
| 0,05 a 0,14 | 1,96% |
| 0,15 | 2,73% |
| 0,16 a 0,17 | 3,89% |
| 0,18 a 0,20 | 4,12% |
| 0,21 a 0,24 | 4,62% a 4,69% |
| 0,25 a 0,28 | 5,75% |
| 0,29 a 0,30 | 6,56% |
| 0,31 a 0,36 | 7,70% a 8,19% |
| 0,37 a 0,43 | 9,57% |
| 0,44 a 0,45 | 14,10% |
| 0,46 a 0,57 | 21,43% a 21,54% |
| 0,58 a 0,61 | 25,00% |
| 0,62 | 26,19% |
| $\geq$ 0,63 | 28,57% (saturação) |

Como a recalibração é aplicada antes da otimização e produz um valor numérico fixo por cliente, o LP recebe $PD_i$ como constante, e a linearidade do modelo é preservada.

#### 5.1.3 Multiplicador de alavancagem de risco $\alpha_{f(i)}$

Cada cliente recebe um multiplicador $\alpha_{f(i)} \in [0{,}3;\ 1{,}5]$ em função da sua faixa de PD calibrada. Esse multiplicador modula a fração da capacidade de pagamento que pode ser efetivamente concedida como limite, permitindo maior alavancagem para clientes de menor risco e cortando alavancagem para clientes de maior risco.

| Faixa de $PD_i$ (PD calibrada Y1) | Nível de risco $f(i)$ | $\alpha_{f(i)}$ |
|---|---|---|
| $[0\%;\ 2\%]$ | Muito baixo | **1,50** |
| $(2\%;\ 5\%]$ | Baixo | **1,20** |
| $(5\%;\ 10\%]$ | Médio | **1,00** |
| $(10\%;\ 20\%]$ | Alto | **0,60** |
| $> 20\%$ | Muito alto | **0,30** |

O multiplicador é calculado em pré-processamento e tratado como constante por cliente. A função $f(i)$ que mapeia o cliente à sua faixa de risco depende exclusivamente de $PD_i$ (já recalibrada e fixa antes do solver), não da variável de decisão $L_i$. Portanto $\alpha_{f(i)}$ é um número conhecido no momento da otimização, e o produto $\alpha_{f(i)} \cdot C_i$ é uma constante numérica que entra no lado direito de R1. Não há produto entre variáveis de decisão, nem entre variáveis e parâmetros desconhecidos no momento da otimização, nem dependência circular entre $\alpha$ e $L_i$. A linearidade do LP é integralmente preservada.

#### 5.1.4 Filtro de retorno esperado negativo

A rentabilidade esperada **anual** de um cliente $i$ que recebe um limite $L_i$ é composta pela receita anual esperada de interchange ($T \cdot r \cdot u \cdot L_i$) menos a perda esperada anual por inadimplência ($PD_i \cdot LGD \cdot L_i$). A rentabilidade líquida esperada por unidade de limite é portanto:

$$\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$$

Nota-se que $\pi_i > 0$ somente quando $PD_i < \frac{T \cdot r \cdot u}{LGD}$. Clientes que não satisfazem essa condição geram prejuízo marginal e são excluídos previamente.

O conjunto resultante de clientes elegíveis enviados ao solver será denotado por $S$.

### 5.2 Formulação matemática da Otimização (Modelo LP)

A **função objetivo** atua sobre o subconjunto $S$ de clientes pré-aprovados e busca maximizar o retorno **anual esperado** da carteira, ponderado pela propensão de conversão $p_i$:

$$\max \sum_{i \in S} p_i \cdot (T \cdot r \cdot u - PD_i \cdot LGD) \cdot L_i$$

Equivalentemente, usando $\pi_i$ definido em 5.1.4:

$$\max \sum_{i \in S} p_i \cdot \pi_i \cdot L_i$$

O termo $T \cdot r \cdot u$ representa a receita anual por unidade de limite ($r \cdot u$ é a receita mensal, multiplicada pelos $T = 12$ meses do horizonte de PD). Como $T$, $r$, $u$, $PD_i$ e $LGD$ são constantes no momento da otimização, o coeficiente $p_i \cdot (T \cdot r \cdot u - PD_i \cdot LGD)$ é fixo por cliente, e a função objetivo é uma combinação linear das variáveis de decisão $L_i$.

### 5.3 Horizonte de anualização $T = 12$ meses

A variável $T$ existe para colocar receita e perda esperada **no mesmo horizonte temporal**. O termo $r \cdot u$ representa a receita mensal de interchange por unidade de limite, enquanto $PD_i$ é, por convenção do banco e padrão regulatório, a probabilidade de inadimplência anual (Y1). Sem essa correção, o modelo compararia magnitudes de horizontes diferentes e subestimaria a receita.

O parceiro recomendou inicialmente usar 22 meses (tempo médio de uso), mas a análise desta seção mostrou melhor aderência com $T = 12$.

A escolha de $T = 12$ é justificada empiricamente pela aderência da janela Y1 à razão receita/perda observada na base histórica. A tabela abaixo compara diferentes janelas hipotéticas com a razão observada (4,28):

| Janela hipotética da `pd_produto` | Razão esperada | $\Delta$ vs. observado (4,28) |
|---|---|---|
| 3 meses | 1,00 | rejeitada |
| 6 meses | 1,93 | rejeitada |
| **12 meses (Y1)** | **3,58** | **+0,70** |
| 15 meses | 4,46 | $-$0,18 (mais próximo) |
| 18 meses | 4,99 | $-$0,71 |
| 22 meses (tempo médio de uso) | 5,82 | $-$1,54 |
| 24 meses | 6,20 | $-$1,92 |
| 36 meses | 8,12 | rejeitada |
| 48 meses | 9,54 | rejeitada |

Embora a janela de 15 meses produza a razão mais próxima do observado em termos absolutos, optamos por $T = 12$ (Y1) por três razões: (i) é o horizonte padrão de probabilidade de default em risco de crédito, alinhado a Basileia II e à prática regulatória; (ii) é a janela na qual o modelo de `pd_produto` foi originalmente treinado; (iii) entrega aderência razoável ao observado ($\Delta = +0{,}70$), sem introduzir um horizonte não-padrão que dificultaria comunicação com áreas de Política e Risco. A diferença residual entre 12 e 15 meses é absorvida pelo passo de recalibração descrito em 5.1.2.

---

## 6. Restrições LP que impactam a solução ótima

Com a remoção das variáveis binárias, o modelo de otimização passa a lidar apenas com restrições contínuas, sendo muito mais rápido e resolúvel para grandes bases.

**R1. Capacidade de pagamento ajustada por risco e limite máximo**

O limite concedido não pode ultrapassar o produto entre a capacidade de pagamento mensal do cliente ($C_i$) e o multiplicador de alavancagem de risco ($\alpha_{f(i)}$), tampouco o limite máximo de concessão ($L_{\max}$):

$$L_i \leq \min(\alpha_{f(i)} \cdot C_i,\ L_{\max}) \quad \forall\ i \in S$$

*Observação sobre linearidade.* A operação $\min(\cdot,\cdot)$ não é linear em geral. No entanto, neste modelo ambos os argumentos do $\min$ são constantes no momento do solver: $\alpha_{f(i)}$ vem do pré-processamento (5.1.3) e $C_i$ e $L_{\max}$ são parâmetros fixos. Portanto, o $\min$ é resolvido em pré-processamento, produzindo um único valor numérico $b_i = \min(\alpha_{f(i)} \cdot C_i,\ L_{\max})$ por cliente. A restrição efetivamente entregue ao solver é a desigualdade linear:

$$L_i \leq b_i \quad \forall\ i \in S$$

Isso preserva a estrutura LP integralmente, evitando o uso de variáveis binárias ou disjunções que seriam necessárias caso $\alpha_{f(i)}$ dependesse de $L_i$.

*Justificativa econômica:* a restrição ancora o crédito na realidade financeira individual de cada cliente e, ao mesmo tempo, calibra a alavancagem em função do nível de risco. Clientes de risco muito baixo recebem permissão de alavancagem de até 1,5x sua capacidade comprovada, refletindo o uso típico de cartão de crédito (em que o limite pode legitimamente superar a capacidade mensal, dado que a fatura é paga a cada ciclo). Clientes de risco muito alto têm a alavancagem cortada para até 0,3x, impedindo que o produto cresça desproporcionalmente em segmentos voláteis.

**R2. Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$. Reorganizando a equação para o padrão linear de solvers:

$$\sum_{i \in S} (PD_i - \overline{PD}^{\text{fin,ref}}) \cdot L_i \leq 0$$

*Justificativa econômica:* controla a exposição financeira ao risco, impedindo que a carteira concentre volume em clientes acima do apetite de risco definido pela Política.

**R3. Não-negatividade**

$$L_i \geq 0 \quad \forall\ i \in S$$

*Nota sobre Inadimplência Física:* a restrição física (não superar o teto $\overline{PD}^{\text{ref}}$) não pode ser perfeitamente controlada de forma endógena em um modelo LP sem variáveis inteiras. Ela passa a ser monitorada no pós-processamento.

### 6.1 Pós-processamento (Tratamento de Limites e Ajustes Finais)

Após o solver retornar os valores ótimos de $L_i$ para cada cliente do conjunto $S$, aplicamos as seguintes regras para adequação ao negócio:

1. **Aplicação do limite mínimo (piso):** o limite mínimo de concessão é R$ 200. Caso o solver retorne um valor ótimo no intervalo $0 < L_i < 200$ (geralmente por aperto em R2 ou baixa $\alpha_{f(i)} \cdot C_i$), esse limite é **zerado** ($L_i = 0$). Limites muito baixos têm baixa atratividade e geram custos operacionais sem retorno proporcional.
2. **Validação da inadimplência física:** avalia-se a média simples de $PD_i$ dos clientes que restaram com $L_i \geq 200$. Caso a métrica ultrapasse $\overline{PD}^{\text{ref}}$ (o que é improvável, dado o filtro de retorno positivo na etapa 5.1.4), a base sofrerá um corte bottom-up removendo os clientes de maior $PD_i$ até o cumprimento da meta.

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada e o resultado do modelo para cada perfil avaliado sob a formulação atual (com recalibração de PD, multiplicador $\alpha$ e horizonte $T = 12$).

Parâmetros adotados: $r = 0{,}0175$, $u = 0{,}75$, $LGD = 0{,}80$, $T = 12$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{ref}} = 0{,}08$. Com esses valores, $T \cdot r \cdot u = 0{,}1575$ e o limiar de rentabilidade é $PD^* = T \cdot r \cdot u / LGD \approx 19{,}69\%$.

| Cliente | `pd_produto` bruta | $PD_i$ (calibrada Y1) | $C_i$ (R$) | $\alpha_{f(i)}$ | $p_i$ | $\pi_i = T r u - PD_i \cdot LGD$ | Limite ótimo $L_i^*$ (R$) |
|---|---|---|---|---|---|---|---|
| A | 0,20 | 4,12% | 2.000 | 1,20 | 0,75 | +0,12454 | **2.400** (limitado por $\alpha \cdot C_i$) |
| B | 0,45 | 14,10% | 1.500 | 0,60 | 0,60 | +0,04470 | **900** (limitado por $\alpha \cdot C_i$) |
| C | 0,30 | 6,56% | 3.000 | 1,00 | 0,80 | +0,10502 | **3.000** (limitado por $\alpha \cdot C_i$) |
| D | 0,10 | 1,96% | 5.000 | 1,50 | 0,90 | +0,14182 | **7.500** (limitado por $\alpha \cdot C_i$) |
| E | 0,60 | 25,00% | 1.000 | 0,30 | 0,50 | $-$0,04250 | 0 (filtrado em 5.1.4) |
| F | 0,25 | 5,75% | 4.000 | 1,00 | 0,85 | +0,11150 | **4.000** (limitado por $\alpha \cdot C_i$) |

**Interpretação:** com $T \cdot r \cdot u = 0{,}1575$ e $LGD = 0{,}80$, o limiar de rentabilidade marginal é $PD^* \approx 19{,}69\%$. Apenas o cliente E, com $PD_i$ calibrada de 25,00%, fica acima desse limiar e é excluído no filtro de retorno esperado negativo (5.1.4). Os demais clientes entram no solver com $\pi_i > 0$. Como nenhum cliente individual ativa as restrições R2 ou $L_{\max}$ neste exemplo simplificado, a solução ótima leva todos ao teto de R1 ($\alpha_{f(i)} \cdot C_i$): note que A e D ultrapassam suas capacidades nominais ($C_A = 2.000 \to L_A^* = 2.400$; $C_D = 5.000 \to L_D^* = 7.500$) porque seu baixo risco autoriza alavancagem $\alpha > 1$; B, por contrário, tem o limite cortado para 60% da capacidade ($C_B = 1.500 \to L_B^* = 900$) porque seu risco alto exige $\alpha = 0{,}6$. O multiplicador $\alpha$ produz, na prática, uma estratificação direta do risco no momento da concessão, sem comprometer a linearidade do modelo.

---

## 8. Análise crítica

### 8.1 Evolução em relação à Sprint 1

A formulação atual passou por revisões substanciais em relação à versão entregue na Sprint 1. Abaixo estão listadas todas as mudanças realizadas, organizadas por categoria. Todas preservam a linearidade do modelo.

1. **Anualização explícita da receita ($T = 12$).** A Sprint 1 comparava receita mensal com perda anual, o que subestimava sistematicamente o retorno por unidade de limite em uma ordem de magnitude. A introdução de $T$ corrige a inconsistência de horizonte temporal sem alterar a estrutura do problema.
2. **Recalibração da PD (5.1.2).** A `pd_produto` bruta apresenta erro sistemático conhecido (superestimação na faixa baixa, subestimação na faixa alta). Mapeá-la para a PD calibrada Y1 antes do solver melhora a aderência empírica e mantém $PD_i$ como constante na FO.
3. **Multiplicador de alavancagem $\alpha_{f(i)}$ (5.1.3).** Substituiu o teto rígido $L_i \leq C_i$ por uma alavancagem variável segundo o risco, alinhando o produto à prática de cartão de crédito (limite pode legitimamente exceder a capacidade mensal para clientes confiáveis) e cortando exposição em segmentos voláteis.
4. **Eliminação das variáveis binárias $x_i$.** A Sprint 1 utilizava variáveis de decisão binárias $x_i \in \{0, 1\}$ para indicar se cada cliente recebia oferta, acopladas ao limite via a restrição R7 ($L_{\min} \cdot x_i \leq L_i \leq L_{\max} \cdot x_i$). Essa formulação configurava um problema de Programação Linear Inteira Mista (MILP), computacionalmente mais caro. A versão atual remove $x_i$ inteiramente: a decisão de ofertar ou não é absorvida pelo pré-processamento (filtros de elegibilidade, retorno negativo) e pelo pós-processamento (aplicação do piso $L_{\min}$). O modelo passa a ser LP puro, com variável de decisão $L_i \in \mathbb{R}_{+}$, resolvendo grandes safras em segundos.
5. **Remoção da restrição R6 (meta mínima de produção financeira $V_{\min}$).** A Sprint 1 incluía uma restrição $\sum L_i \geq V_{\min}$ que impunha um volume mínimo de produção por safra. Essa restrição foi removida na versão atual por dois motivos: (i) o banco não forneceu um valor de referência para $V_{\min}$; (ii) em cenários de aperto de risco, forçar um piso de volume poderia obrigar o solver a conceder crédito a clientes não rentáveis, conflitando com a função objetivo.
6. **Consolidação das restrições de domínio.** Na Sprint 1, havia 7 restrições explícitas (R1–R7), incluindo restrições separadas para limite mínimo (R2), domínio e acoplamento (R7) e inadimplência física (R4). Na versão atual, o número de restrições do LP foi reduzido para 3 (R1 — capacidade ajustada por risco, R2 — inadimplência financeira ponderada, R3 — não-negatividade): a elegibilidade (antiga R1) e o filtro de retorno negativo (novo) foram movidos para o pré-processamento; o limite mínimo (antigo R2) passou ao pós-processamento; a inadimplência física (antiga R4) é monitorada ex-post; e o acoplamento (antiga R7) tornou-se desnecessário com a remoção de $x_i$.
7. **Confirmação do $LGD$ em 0,80.** Na Sprint 1, o LGD era listado como parâmetro pendente ("a ser fornecido pelo banco"), e os exemplos hipotéticos usavam $LGD = 0{,}60$ como placeholder. A versão atual utiliza $LGD = 0{,}80$, valor confirmado pelo parceiro. Essa mudança é significativa: o limiar de rentabilidade marginal, combinado com a anualização ($T = 12$), ficou em $PD^* = T \cdot r \cdot u / LGD \approx 19{,}69\%$, enquanto na Sprint 1, sem anualização e com $LGD = 0{,}60$, o limiar era $PD^* \approx 2{,}04\%$. A combinação dos dois ajustes (anualização + LGD confirmado) redefine completamente o perfil de seletividade da carteira.

### 8.2 Limitações estruturais do modelo

O modelo é consistente com o escopo de otimização linear, mas possui limitações relevantes:

1. **Parâmetros agregados.** Usa um $u$ fixo e um $LGD$ único, ignorando heterogeneidade de comportamento e de recuperação. Modelar $u_i$ e $LGD_i$ individualizados manteria a linearidade, mas exigiria estimadores adicionais que o parceiro ainda não fornece.
2. **Drift temporal.** Assume estabilidade de $PD_i$ e $p_i$ dentro da safra, embora esses scores possam sofrer drift e viés amostral. A recalibração descrita em 5.1.2 mitiga parcialmente o problema, mas depende de revisão periódica das faixas conforme a inadimplência observada evolui.
3. **Calibração de $\alpha$ e das faixas.** A escolha das 5 fronteiras e dos valores 0,3 a 1,5 é um parâmetro de política, não derivado endogenamente. Variações nessas escolhas alteram diretamente o equilíbrio entre produção financeira e risco e exigem validação periódica conjunta com a área de Política.
4. **PD física monitorada ex-post.** A restrição $\overline{PD}^{\text{ref}}$ não é endógena ao LP (exigiria binárias) e é tratada no pós-processamento. Em cenários de aperto regulatório, isso pode levar a cortes bottom-up grandes após a otimização, com perda de retorno não-prevista pelo solver.

### 8.3 Impacto na tomada de decisão

A combinação de pré-processamento determinístico com LP puro tem três consequências práticas relevantes para o time de crédito:

**Tempo de resposta.** O LP resolve grandes safras em segundos. Recalcular $\alpha$ ou recalibrar PD não requer re-treinamento, apenas reaplicar a tabela do dicionário. Isso permite reotimização semanal ou mensal sem ônus computacional, dando ao banco capacidade de reação a mudanças macroeconômicas que o desenho original (binárias) inviabilizaria.

**Diagnóstico via dualidade.** Por ser LP, o modelo entrega gratuitamente os preços-sombra das restrições (ver seção 9.3), traduzindo cada restrição ativa em valor monetário. Isso permite que decisões sobre relaxamento de política (subir $L_{\max}$, afrouxar $\overline{PD}^{\text{fin,ref}}$) sejam tomadas com base no impacto marginal em retorno esperado, não em intuição.

**Pontos de atenção sob sensibilidade.** Se $LGD$ aumentar ou $u$ cair, o termo $T \cdot r \cdot u - PD_i \cdot LGD$ diminui, reduzindo o número de clientes rentáveis e o volume aprovado. Uma queda em $LGD$ ou aumento em $u$ tende a ampliar a produção financeira, mas exige reforço no controle de risco para que a inadimplência observada não supere $\overline{PD}^{\text{ref}}$ na carteira efetivamente ofertada. A análise formal dessas sensibilidades é desenvolvida na seção 9.

---

## 9. Análise de Sensibilidade

### 9.1 Aplicação prática

A análise de sensibilidade responde à pergunta fundamental de qualquer modelo de otimização aplicado a negócios: *até onde os parâmetros podem variar antes de a decisão ótima mudar?* No contexto de concessão de crédito, isso tem consequência direta na operação — os parâmetros do LP ($r$, $u$, $LGD$, $PD_i$, $p_i$, $C_i$ e os tetos de risco) não são constantes: variam com o ciclo econômico, com revisões de política interna e com a evolução do comportamento das safras.

Com a função objetivo reformulada para incluir o horizonte de anualização $T = 12$:

$$\pi_i = T \cdot r \cdot u - PD_i \cdot LGD = 12 \cdot 0{,}0175 \cdot 0{,}75 - PD_i \cdot 0{,}80 = 0{,}1575 - 0{,}80 \cdot PD_i$$

o ponto de equilíbrio marginal (breakeven) passa a ser:

$$PD^* = \frac{T \cdot r \cdot u}{LGD} = \frac{0{,}1575}{0{,}80} \approx 19{,}69\%$$

Esse limiar é substancialmente mais alto do que o obtido sem anualização ($\approx 1{,}64\%$ sem $T$), porque a receita agora acumula 12 meses de interchange antes de ser comparada com a perda esperada anual. Isso tem implicação direta na composição da carteira: um número muito maior de clientes passa a ter $\pi_i > 0$ com a formulação anualizada, e a análise de sensibilidade precisa ser lida nesse novo contexto.

Na prática bancária, essa análise serve a três finalidades concretas:

**1. Calibração de parâmetros provisórios.** O $LGD = 0{,}80$ é o valor confirmado pelo parceiro e o mais impactante no modelo: por ser um coeficiente global, uma variação em $LGD$ desloca $PD^*$ para toda a carteira simultaneamente. A análise de sensibilidade permite quantificar exatamente quais clientes entram ou saem da oferta para cada valor de $LGD$, sem precisar reotimizar do zero.

**2. Avaliação do custo de metas de portfólio.** O preço-sombra da restrição R2 (inadimplência financeira) informa quanto de retorno esperado é sacrificado para cada ponto-base de aperto no teto $\overline{PD}^{\text{fin,ref}}$ — ou quanto se ganha ao relaxá-lo. Isso transforma a negociação entre Data Science e Política de Crédito de subjetiva em quantitativa.

**3. Antecipação de mudanças na carteira.** Monitorar a distância entre $r$ vigente e o $r$ mínimo necessário para cada cliente na margem da carteira permite ao time de crédito antecipar quais clientes seriam excluídos caso o interchange caia — antes que a mudança aconteça.

**Impacto concreto do LGD oficial (0,80) na concessão**

Com $LGD = 0{,}80$ e $T \cdot r \cdot u = 0{,}1575$, o breakeven está em $PD^* \approx 19{,}69\%$. Um cliente com PD calibrada de 20% gera $\pi_i = 0{,}1575 - 0{,}20 \cdot 0{,}80 = -0{,}0025 < 0$ e é removido no pré-processamento (etapa 5.1.4). Se o banco conseguisse reduzir $LGD$ para $0{,}60$ via melhoria nas políticas de cobrança, o breakeven subiria para $PD^* = 0{,}1575 / 0{,}60 = 26{,}25\%$, reincorporando à carteira todos os clientes com PD calibrada entre 19,69% e 26,25%. A diferença é expressiva: clientes que hoje são filtrados por uma margem estreita passariam a gerar retorno esperado positivo.

O gráfico abaixo ilustra como $\pi_i$ varia com $PD_i$ para três cenários de $LGD$:

![Rentabilidade marginal π_i por PD calibrada — três cenários de LGD](../../assets/grafico_9_1_pi_vs_pd.png)

> **Leitura do gráfico:** cada linha representa a rentabilidade por unidade de limite $\pi_i$ em função da PD calibrada do cliente, para um dado $LGD$. As linhas verticais tracejadas marcam o ponto de equilíbrio $PD^*$ de cada cenário. Clientes à direita do breakeven têm $\pi_i < 0$ e são removidos antes do solver. O deslocamento do breakeven de 19,69% (LGD oficial) para 26,25% (LGD otimista) ilustra a faixa de clientes que seriam reincorporados à carteira com melhoria nas políticas de cobrança.

### 9.2 Variações na função objetivo

A função objetivo do modelo é:

$$\max \sum_{i \in S} p_i \cdot \pi_i \cdot L_i, \qquad \pi_i = T \cdot r \cdot u - PD_i \cdot LGD$$

Com a eliminação de $x_i$ (modelo LP puro), o coeficiente de cada cliente na FO é $c_i = p_i \cdot \pi_i$, um número fixo calculado em pré-processamento. A análise de sensibilidade da função objetivo determina o **intervalo de otimalidade**: o intervalo dentro do qual um coeficiente pode variar sem que a decisão sobre quais clientes recebem limite se altere.

#### 9.2.1 Classificação dos coeficientes por criticidade

| Coeficiente | Escopo | Criticidade | Justificativa |
|---|---|---|---|
| $LGD$ | Global | **Muito alta** | Coeficiente com maior alavancagem sistêmica: uma variação de 0,10 no $LGD$ desloca $PD^*$ em $\approx 1{,}2$ p.p., podendo expulsar ou reincorporar fatias inteiras da carteira |
| $PD_i$ | Individual | **Alta** | Determina $\pi_i$ de cada cliente; pequenas variações definem quem está na margem |
| $r$ | Global | **Alta** | Afeta todos os clientes simultaneamente; sujeito a variações regulatórias das bandeiras |
| $T$ | Global | **Alta** | Define o horizonte de acumulação da receita; calibração incorreta distorce o breakeven |
| $u$ | Global | Média | Relativamente estável; varia por comportamento sazonal e perfil de safra |
| $p_i$ | Individual | Média | Pondera o retorno por cliente mas não altera o limiar $\pi_i > 0$; não muda quem entra na carteira, só o peso relativo de cada cliente na FO |

Os coeficientes globais ($LGD$, $r$, $u$, $T$) atuam como **choques sistêmicos**: quando variam, o breakeven $PD^* = T \cdot r \cdot u / LGD$ se desloca para toda a base ao mesmo tempo. Já $PD_i$ é individual e é o que efetivamente diferencia quem está na margem da carteira.

#### 9.2.2 Intervalo de otimalidade de $r$ por cliente

Um cliente $i$ permanece na carteira enquanto $\pi_i > 0$, ou seja:

$$r > r_{\min,i} = \frac{PD_i \cdot LGD}{T \cdot u}$$

Abaixo de $r_{\min,i}$, o cliente passa a gerar retorno negativo e é removido da oferta. O gráfico abaixo mostra $r_{\min,i}$ para uma faixa de PDs calibradas, com o valor atual de $r = 1{,}75\%$ como referência:

![Intervalo de otimalidade de r por cliente — com T=12, LGD=0,80](../../assets/grafico_9_2_rmin_por_pd.png)

> **Leitura do gráfico:** a linha azul mostra o interchange mínimo necessário ($r_{\min,i}$) para cada nível de PD calibrada. A linha vermelha tracejada indica o $r$ atual de 1,75%. Clientes cuja PD calibrada está à esquerda da interseção entre as duas linhas estão aprovados — seu $r_{\min,i}$ é inferior ao $r$ vigente. A linha pontilhada verde marca o breakeven $PD^* \approx 19{,}69\%$, além do qual nenhum cliente é rentável com os parâmetros atuais. Os pontos marcados correspondem aos clientes do exemplo numérico.

#### 9.2.3 Exemplo numérico — intervalo de otimalidade por cliente

Parâmetros base: $T = 12$, $r = 0{,}0175$, $u = 0{,}75$, $LGD = 0{,}80$, logo $T \cdot r \cdot u = 0{,}1575$ e $PD^* \approx 19{,}69\%$.

| Cliente | $PD_i$ (calibrada) | $p_i$ | $\pi_i = 0{,}1575 - 0{,}80 \cdot PD_i$ | $c_i = p_i \cdot \pi_i$ | $r_{\min,i}$ | Folga em $r$ | Status |
|---|---|---|---|---|---|---|---|
| D | 1,00% | 0,90 | +0,14950 | +0,13455 | 0,089% | +1,661 p.p. | **Aprovado — robusto** |
| G | 1,50% | 0,80 | +0,14550 | +0,11640 | 0,133% | +1,617 p.p. | **Aprovado — robusto** |
| H | 1,80% | 0,75 | +0,14310 | +0,10733 | 0,160% | +1,590 p.p. | **Aprovado — robusto** |
| E | 25,00% | 0,50 | −0,04250 | −0,02125 | 2,222% | −0,472 p.p. | **Rejeitado** |

> **Nota:** com $T = 12$ e $LGD = 0{,}80$, o breakeven sobe para $\approx 19{,}69\%$. Os clientes D, G e H são robustamente aprovados — seus $r_{\min}$ estão muito abaixo do $r$ vigente. O cliente E, com PD calibrada de 25%, permanece rejeitado com folga negativa de 0,472 p.p.

**Interpretação da robustez por cliente:**

- **Cliente D** ($PD = 1\%$): $r_{\min} = 0{,}089\%$. O interchange atual de 1,75% tem uma folga de **1,661 p.p.** antes de D ser excluído.
- **Cliente H** ($PD = 1{,}8\%$): $r_{\min} = 0{,}160\%$. Folga de **1,590 p.p.**. Também robusto, com margem ligeiramente menor que D.
- **Cliente E** ($PD = 25\%$): $r_{\min} = 2{,}222\%$. Para entrar na carteira, o interchange precisaria subir de 1,75% para mais de 2,22% — variação improvável dado o contexto regulatório.

![Análise de sensibilidade da função objetivo — parâmetros T=12, LGD=0,80](../../assets/grafico_9_2_coeficientes.png)

> **Leitura dos gráficos:** à esquerda, o coeficiente $c_i$ de cada cliente na função objetivo — barras positivas indicam clientes que contribuem para a maximização; negativa indica cliente excluído antes do solver. À direita, a folga de cada cliente em relação ao interchange mínimo: barras verdes indicam aprovados (com margem de segurança); vermelha indica rejeitado e o quanto o interchange precisaria subir para incluí-lo.

#### 9.2.4 Sensibilidade de $LGD$ — o coeficiente de maior alavancagem sistêmica

Uma variação em $LGD$ desloca $PD^*$ para toda a carteira simultaneamente. Para quantificar esse impacto sem recorrer a cálculo diferencial, a análise é conduzida diretamente por **tableau de cenários**: avalia-se o breakeven $PD^* = T \cdot r \cdot u / LGD$ para um conjunto discreto de valores de $LGD$, observando o deslocamento absoluto e relativo a cada passo.

**Tableau de sensibilidade de $LGD$**

| $LGD$ | $PD^* = 0{,}1575 / LGD$ | $\Delta PD^*$ vs. cenário anterior | Clientes reincorporados / expulsos |
|--------|--------------------------|-------------------------------------|------------------------------------|
| 0,50 | 31,50% | — | referência otimista extremo |
| 0,55 | 28,64% | −2,86 p.p. | expulsa clientes com PD entre 28,6% e 31,5% |
| 0,60 | 26,25% | −2,39 p.p. | expulsa clientes com PD entre 26,3% e 28,6% |
| 0,65 | 24,23% | −2,02 p.p. | expulsa clientes com PD entre 24,2% e 26,3% |
| 0,70 | 22,50% | −1,73 p.p. | expulsa clientes com PD entre 22,5% e 24,2% |
| 0,75 | 21,00% | −1,50 p.p. | expulsa clientes com PD entre 21,0% e 22,5% |
| **0,80** | **19,69%** | **−1,31 p.p.** | **valor oficial — referência atual** |
| 0,85 | 18,53% | −1,16 p.p. | expulsa clientes com PD entre 18,5% e 19,7% |
| 0,90 | 17,50% | −1,03 p.p. | expulsa clientes com PD entre 17,5% e 18,5% |
| 0,95 | 16,58% | −0,92 p.p. | expulsa clientes com PD entre 16,6% e 17,5% |
| 1,00 | 15,75% | −0,83 p.p. | expulsa clientes com PD entre 15,8% e 16,6% |

**Leitura do tableau:** cada linha representa um cenário de $LGD$. A coluna $\Delta PD^*$ mostra o deslocamento do breakeven causado por um incremento fixo de 0,05 em $LGD$. A progressão decrescente dos $\Delta$ — de 2,86 p.p. na faixa baixa para 0,83 p.p. na faixa alta — evidencia o **caráter hiperbólico da relação**: o mesmo aumento de 0,05 em $LGD$ tem impacto muito maior sobre o breakeven quando $LGD$ está próximo de 0,50 do que quando está próximo de 1,00. Isso ocorre porque o breakeven é inversamente proporcional a $LGD$: a margem de redução absoluta comprime à medida que $LGD$ cresce.

**Implicação operacional:** com $LGD$ oficial em 0,80 ($PD^* \approx 19{,}69\%$), uma melhoria de 0,10 na recuperação de crédito — reduzindo $LGD$ de 0,80 para 0,70 — elevaria o breakeven de 19,69% para 22,50%, reincorporando à carteira todos os clientes com PD calibrada nessa faixa. Inversamente, uma deterioração de 0,10 (de 0,80 para 0,90) derrubaria o breakeven para 17,50%, expulsando os clientes com PD entre 17,5% e 19,7%. O tableau deixa claro que **cada variação de 0,05 em $LGD$ equivale a um choque sistêmico de aproximadamente 1 a 1,5 p.p. no critério de elegibilidade de toda a base**, tornando $LGD$ o parâmetro de maior alavancagem do modelo.

![Breakeven PD* em função do LGD — sensibilidade sistêmica](../../assets/grafico_9_2_lgd_breakeven.png)

> **Leitura do gráfico:** o eixo horizontal é o $LGD$ e o eixo vertical é o breakeven $PD^*$ resultante. O ponto vermelho marca o valor oficial (LGD=0,80, PD\*≈19,7%). O ponto verde mostra o cenário otimista (LGD=0,60, PD\*≈26,3%). A curvatura da hipérbole é mais acentuada à esquerda: reduções de LGD na faixa baixa (próxima de 0,4) têm efeito maior no breakeven do que reduções equivalentes na faixa alta (próxima de 1,0).

**Conclusão gerencial da seção 9.2**

A análise do intervalo de otimalidade revela três perfis distintos na carteira atual:

- **Clientes robustos** (D, G, H com PD < 15%): a decisão de aprová-los é estável para qualquer variação razoável de $r$ ou $LGD$. O modelo pode ser executado com confiança para esses clientes.
- **Clientes rejeitados distantes** (E com PD ≈ 25%): a exclusão também é robusta — incluí-los exigiria mudanças estruturais nos parâmetros (interchange acima de 2,22% ou LGD abaixo de 0,63%), ambas fora do horizonte operacional.
- **Clientes marginais** (PD entre 18% e 20%): são os mais sensíveis a variações em $LGD$ e $r$. Para esses, o modelo recomenda validação adicional antes da oferta — uma variação de 0,05 em $LGD$ pode incluí-los ou excluí-los completamente.

O monitoramento contínuo da distância entre $r$ vigente e $r_{\min,i}$, e entre $PD_i$ e $PD^*$, para os clientes na margem é o que permite ao time de crédito antecipar mudanças na composição da carteira antes que elas ocorram.


### 9.3 Restrições e preços-sombra

Enquanto a seção 9.2 analisou a sensibilidade dos **coeficientes da função objetivo** (até onde $r$, $LGD$ ou $PD_i$ podem variar sem mudar a solução ótima), esta seção analisa a face complementar da análise dual: a sensibilidade do **lado direito das restrições**. Resolver o LP entrega a solução primal, isto é, quanto ofertar a cada cliente. A análise dual responde quanto vale relaxar cada restrição na margem e o que falta para clientes rejeitados entrarem na carteira. Três objetos suportam essa leitura: as folgas das restrições, os preços-sombra e os custos reduzidos.

#### 9.3.1 Limites das restrições e folgas

A folga de uma restrição $a_j^\top L \leq b_j$ é $s_j = b_j - a_j^\top L^*$. Restrições com $s_j = 0$ são **ativas** (*binding*); pelo teorema das folgas complementares, apenas estas podem ter preço-sombra estritamente positivo (Bertsimas; Tsitsiklis, 1997).

| Restrição | Folga | Leitura de negócio quando ativa |
|-----------|-------|---------------------------------|
| R1: $L_i \leq \alpha_{f(i)} \cdot C_i$ | $\alpha_{f(i)} \cdot C_i - L_i^*$ | A capacidade ajustada ao risco do cliente $i$ é o gargalo. |
| $L_i \leq L_{\max}$ | $L_{\max} - L_i^*$ | O teto de política é o gargalo, não a capacidade. |
| R2 (PD financeira) | $\overline{PD}^{\text{fin,ref}} \cdot \sum_i L_i^* - \sum_i PD_i \cdot L_i^*$ | O apetite de risco da carteira é o gargalo. |

Identificar quais restrições estão ativas é um diagnóstico imediato de **onde a carteira está pressionada**, e portanto de qual alavanca, capacidade, política ou apetite de risco, tem maior potencial de destrancar valor. O *ranging* do lado direito (RHS), fornecido pelo tableau do solver, delimita o intervalo no qual o preço-sombra associado permanece válido; fora dele, é preciso reotimizar.

#### 9.3.2 Preços-sombra

O preço-sombra de uma restrição indica **quanto o valor ótimo $Z^*$ melhora para cada unidade adicional de folga concedida naquela restrição**, dentro do intervalo de validade reportado pelo tableau. Em palavras: quantos reais de retorno esperado o banco ganha para cada R\$ 1 (ou unidade) de afrouxamento da restrição, mantidos os demais parâmetros. O valor é lido diretamente na coluna de preços-sombra do relatório de sensibilidade gerado pelo solver (PuLP/SciPy ou equivalente). Não requer cálculo adicional, apenas interpretação do tableau.

No nosso modelo, isso fornece três ferramentas de diagnóstico:

1. **Priorização de capacidade.** O preço-sombra $y_i^{C}$ de cada R1 ativa ranqueia clientes pelo valor marginal de R\$ 1 extra de capacidade comprovada. É útil para campanhas de atualização cadastral, comprovação de renda ou redução de saldos a vencer (que aumentam $\Delta C_i$, e portanto expandem o teto de R1).
2. **Custo do controle de risco.** O preço-sombra $y^{R2}$ da restrição de inadimplência financeira (R2) traduz cada ponto-base de aperto em $\overline{PD}^{\text{fin,ref}}$ em reais de produção financeira perdida. É a base quantitativa para a conversa entre Data Science e Política sobre apetite de risco.
3. **Custo reduzido dos rejeitados.** Para clientes com $L_i^* = 0$, o custo reduzido $\bar{c}_i = p_i \cdot (T \cdot r \cdot u - PD_i \cdot LGD)$ informa quanto o coeficiente da função objetivo precisaria melhorar para o cliente entrar na carteira. É a contraparte, vista do lado das restrições, da análise de $r_{\min,i}$ feita em 9.2: enquanto 9.2 calcula a taxa $r$ mínima para manter um cliente aprovado, o custo reduzido quantifica o gap entre o coeficiente atual e o ponto onde o cliente passaria a ser ofertado, individualizado por perfil.

#### 9.3.3 Aplicação aos dados da carteira

O exemplo a seguir utiliza três clientes da base (D, G e H), posicionados na **região crítica** em torno do limiar de rentabilidade $PD^* \approx 1{,}64\%$, conforme identificado na análise de 9.1. Esses são os clientes cuja sensibilidade às restrições é mais informativa para a política de crédito.

Para preservar a continuidade com o exemplo da seção 7.1 e com a análise de 9.2, o exemplo a seguir aproveita o cliente D (único rentável aos parâmetros atuais) e adiciona dois clientes complementares, G e H, posicionados na **região crítica** entre $PD^* \approx 1{,}64\%$ e o limiar antigo de 2,19%. Esses são exatamente os clientes que, segundo a análise de 9.1, foram expulsos da carteira pelo aperto do LGD de 0,60 para 0,80 e cuja sensibilidade marginal é mais informativa.

| Cliente | $PD_i$ | $C_i$ (R\$) | $p_i$ | $\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$ | $c_i = p_i \cdot \pi_i$ |
|---------|--------|-------------|-------|--------------------------------|-------------------------|
| D | 1,0% | 5.000 | 0,90 | +0,005125 | +0,004613 |
| G | 1,5% | 8.000 | 0,80 | +0,001125 | +0,000900 |
| H | 1,8% | 4.000 | 0,75 | $-$0,001275 | $-$0,000956 |

O cliente H apresenta $\pi_H < 0$ e é eliminado no pré-processamento (5.1.4). Considerando $\overline{PD}^{\text{fin,ref}} = 0{,}015$ (R2 inativa neste recorte), o solver leva D e G ao teto de suas respectivas restrições R1:

$$L_D^* = 5.000, \quad L_G^* = 8.000, \quad L_H^* = 0, \quad Z^* \approx R\$\ 1.603{,}95$$

**Folgas e preços-sombra lidos no tableau:**

| Restrição | $b_j$ (RHS) | $a_j^\top L^*$ | Folga $s_j$ | Preço-sombra $y_j^*$ |
|-----------|-------------|----------------|-------------|----------------------|
| R1: cliente D | 5.000 | 5.000 | 0 (ativa) | 0,004613 |
| R1: cliente G | 8.000 | 8.000 | 0 (ativa) | 0,000900 |
| R1: cliente H | 4.000 | 0 | 4.000 (folgada) | 0 |
| R2 ($\overline{PD}^{\text{fin,ref}} = 1{,}5\%$) | 0 | $-$0,00188 | 0,00188 (folgada) | 0 |

Cada R\$ 1 adicional de capacidade comprovada do cliente D gera R\$ 0,0046 de retorno esperado; para G, R\$ 0,0009. Para H, capacidade adicional não vale nada na margem, pois o cliente é estruturalmente não rentável aos parâmetros vigentes. Sua R1 está folgada e o preço-sombra é zero.

Esse ranking, lido diretamente do tableau, diz ao time de crédito que, se for investir em atualização cadastral ou comprovação de renda, **D tem cinco vezes mais valor marginal por real adicional de capacidade do que G**.

**Custo reduzido de H:** $\bar{c}_H = -0{,}000956$. Para H entrar na carteira, seu coeficiente na função objetivo precisaria aumentar em pelo menos 0,000956. Traduzindo em parâmetros operacionais: $PD_H$ teria que cair de 1,8% para no máximo 1,64% (o limiar de rentabilidade $PD^*$), ou $r$ teria que subir de 1,75% para cerca de 1,92%. Esse último valor conversa diretamente com o $r_{\min,i}$ calculado em 9.2, confirmando que H está muito mais próximo da margem da carteira do que o cliente E daquela seção, cujo $r_{\min}$ exigia 2,22%.

**Cenário com R2 ativa.** Se o teto de risco for mais restritivo (por exemplo, $\overline{PD}^{\text{fin,ref}} = 0{,}012$), a solução acima passaria a violar R2, pois a inadimplência financeira ponderada da carteira seria:

$$\frac{0{,}010 \cdot 5.000 + 0{,}015 \cdot 8.000}{13.000} \approx 1{,}31\%$$

O solver rebalancearia cortando $L_G^*$ (cliente com maior $PD_i$ entre os ofertados) até atingir o teto, derrubando $Z^*$. A queda no retorno corresponderia ao custo total do aperto, e o preço-sombra $y^{R2}$ lido no tableau quantificaria esse custo na margem. Esse valor fornece o número que sustenta a discussão sobre calibração de $\overline{PD}^{\text{fin,ref}}$ com a área de Política.

Essa leitura, o que vale relaxar, em quanto e até onde, transforma o LP de uma caixa de otimização em um instrumento de diagnóstico estratégico da carteira.

---

### 9.4 Tomada de decisão em ambiente real

Os parâmetros do LP ($PD_i$, $LGD$, $u$, $C_i$, $p_i$ e os tetos de risco) não são fixos: variam com o ciclo macroeconômico, o perfil das safras e a postura regulatória. Esta seção articula o LP determinístico construído com a operação real de crédito do Banco Pan.

**Recalibração periódica como rotina.** A separação institucional entre Data Science (que produz $PD_i$, $p_i$, $C_i$) e Política (que define $\overline{PD}^{\text{ref}}$, $\overline{PD}^{\text{fin,ref}}$, $L_{\max}$, $LGD$), citada pelo parceiro no kickoff, é uma escolha voltada justamente a esta dinâmica. O modelo deve ser reotimizado a cada safra, e o tableau dual regenerado para detectar mudanças no gargalo: quando o conjunto de restrições ativas muda entre safras, a leitura estratégica da carteira muda junto, indicando, por exemplo, que a capacidade de pagamento deixou de ser o limitante e que o apetite de risco passou a ser o gargalo dominante.

**Cenários de estresse via reotimização.** Sem recorrer a programação estocástica (fora do escopo), a incerteza é tratada pela execução do LP com parâmetros perturbados em três famílias:

- *Estresse de risco*: aumentar $LGD$ e $PD_i$. A seção 9.1 já apresentou a instância concreta deste exercício, mostrando que o limiar de rentabilidade cai de $PD < 2{,}19\%$ para $PD < 1{,}64\%$ quando $LGD$ sobe de 0,60 para 0,80, expulsando fatias inteiras da base elegível.
- *Estresse de demanda*: reduzir $u$ e $p_i$, comprimindo o lado da receita.
- *Estresse de capacidade*: reduzir $C_i$ globalmente. Os preços-sombra das R1 ativas no tableau mostram exatamente quais clientes mais sofrem em retorno esperado quando a capacidade se contrai.

A composição da carteira sob cada cenário (quem entra, quem sai, quem tem limite cortado) é lida diretamente nos tableaux gerados por cada reotimização, sem necessidade de recalcular manualmente as soluções. Isso permite ao time de Data Science conduzir análises de estresse de forma sistemática e reprodutível.

**Negociação quantitativa do apetite de risco.** O preço-sombra de R2, lido no tableau, traduz política em dinheiro: cada ponto-base de relaxamento da inadimplência financeira tolerada se converte em volume monetário concreto de produção. Inversamente, quando $y^{R2}$ é próximo de zero, a restrição não está pressionando a solução e há espaço para apertá-la sem custo material para o retorno esperado. A análise dual serve, neste sentido, como linguagem comum entre áreas técnicas e estratégicas, complementando a análise de coeficientes da seção 9.2: 9.2 informa quanto cada parâmetro pode variar antes de mudar a decisão de oferta; 9.3 informa quanto vale a pena relaxar cada restrição quando a iniciativa de mudança parte do próprio banco.

**Limitações e direções de evolução.** O LP usa parâmetros pontuais, sem representar a distribuição da qual são estimativas. Soluções podem ser frágeis sob realizações adversas dos parâmetros (Bertsimas; Sim, 2004). Extensões naturais, fora do escopo do projeto, incluem: otimização robusta (preserva linearidade), programação estocástica de dois estágios e reotimização *rolling-horizon* com atualização dos parâmetros a cada nova safra.

**Síntese operacional.** O modelo entrega três produtos para a tomada de decisão, cada um com horizonte e usuário específicos:

| Horizonte | Produto do LP | Decisão suportada | Usuário |
|-----------|---------------|-------------------|---------|
| Mensal (safra) | $L_i^*$ por cliente | Atribuição de limite pré-aprovado | Esteira de concessão |
| Mensal a trimestral | Preços-sombra e custos reduzidos (tableau) | Priorização de melhorias (cadastro, cross-sell, recalibração) | Data Science / Crédito |
| Trimestral a anual | Análise de cenários e estresse por reotimização | Calibração de apetite de risco e tetos de política | Política de Crédito / Liderança |

A força do modelo está em fornecer uma gramática estruturada para que cada nível da organização raciocine sobre crédito a partir de um mesmo objeto matemático: da oferta individual ao cliente, no horizonte operacional, à calibração estratégica do apetite de risco da instituição, no horizonte tático.

---

## Planilha de Análise de Sensibilidade

A planilha a seguir contém os cálculos detalhados da análise de sensibilidade, incluindo os tableaux de variação de $LGD$, os intervalos de otimalidade de $r$ por cliente e os cenários de preços-sombra apresentados na seção 9:

🔗 [Planilha de Análise de Sensibilidade — Google Sheets](https://1drv.ms/x/c/ae1a85164efc8bae/IQBAS9omvVHZTLJhkuqz3nOyAXSKZ_SBG1AWlJpQ7SxRGQs?e=FdHX4q)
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