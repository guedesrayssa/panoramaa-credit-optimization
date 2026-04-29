# Modelagem Matemática para Definição de Limites de Crédito

## 1. Contexto do problema

O problema de otimização surge no contexto da definição eficiente de limites pré-aprovados de crédito para clientes de cartão do Banco Pan. Especificamente, trata-se da necessidade de determinar, para cada cliente elegível, um limite de crédito que maximize o retorno esperado do banco, ao mesmo tempo que controla o risco de inadimplência e respeita a capacidade de pagamento do cliente.

Cada cliente possui características distintas, como score de crédito, probabilidade de inadimplência, renda estimada e capacidade de pagamento, que influenciam diretamente tanto o risco quanto o potencial de retorno associado à concessão de crédito. A decisão sobre qual limite conceder impacta não apenas a probabilidade de contratação e de uso do produto, mas também a exposição financeira do banco em caso de inadimplência.

Além disso, há restrições operacionais e de negócio que devem ser respeitadas. Entre elas, destacam-se limites mínimos e máximos de concessão, restrições de alavancagem em relação à capacidade de pagamento e a necessidade de manter o nível de risco da carteira dentro de patamares aceitáveis. Clientes com maior risco não devem receber, proporcionalmente, mais crédito do que clientes menos arriscados.

Diante disso, o desafio consiste em encontrar a atribuição ótima de limites de crédito em nível individual (ou por grupos de clientes), equilibrando retorno e risco sob múltiplas restrições. O objetivo é transformar uma decisão tradicionalmente baseada em regras empíricas em um processo estruturado, fundamentado em otimização matemática.

Esse problema se enquadra na classe de problemas de alocação de recursos com restrições de risco e capacidade, sendo altamente relevante para instituições financeiras que buscam maximizar a rentabilidade de suas carteiras de crédito de forma sustentável e controlada.

O modelo opera em regime **batch (BET)**, sendo executado tipicamente uma vez por mês sobre a base de clientes elegíveis. O tempo de processamento admissível é de até algumas horas; execuções que demandem dias são inviáveis para o ciclo de testes da equipe de políticas de crédito.

---

## 2. Dados disponíveis

A base de dados fornecida pelo Banco Pan contém informações de diferentes safras de clientes correntistas elegíveis ao cartão de crédito. Os campos são classificados abaixo em três categorias: **variáveis de entrada do modelo** (usadas na tomada de decisão), **variáveis ex-post** (disponíveis apenas após a concessão, usadas somente para validação) e **parâmetros de negócio** (fornecidos pelo banco fora da base).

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

### 2.2 Variáveis ex-post (somente para validação — não devem ser usadas como input do modelo)

| Campo | Descrição | Uso permitido |
|---|---|---|
| `limite_ofertado` | Limite ofertado pela política atual; preenchido apenas para clientes que de fato receberam oferta (~1% da base, pois a política vigente é restritiva) | **Apenas comparação:** benchmark para avaliar a solução desenvolvida frente à política manual anterior |
| `flag_contrato` | Indica se o cliente aderiu ao produto após receber a oferta (1 = contratou) | Validação empírica da taxa de conversão; não deve entrar na tomada de decisão |
| `flag_ativacao` | Indica se o cliente ativou o cartão após contratação (1 = ativou) | Validação do funil pós-concessão; base para calcular inadimplência observada |
| `over30mob3` | Atraso superior a 30 dias nas 3 primeiras parcelas, calculado apenas para quem ativou o cartão (1 = inadimplente) | Validação out-of-sample da PD estimada; campo com alto percentual nulo — esperado, pois apenas quem contratou, ativou e usou pode ter marcação |

> **Atenção:** utilizar variáveis ex-post como input de modelo constitui vazamento de dados (*data leakage*). Esses campos refletem eventos que ocorrem após a decisão de concessão e, portanto, não estariam disponíveis no momento real da tomada de decisão.

### 2.3 Parâmetros de negócio confirmados e a confirmar

| Parâmetro | Valor | Status | Fonte |
|---|---|---|---|
| `r` — taxa de interchange | **1,75%** (0,0175) | Confirmado no kickoff | Banco Pan |
| `u` — taxa de utilização média do limite | **70%** (0,70); intervalo aceitável: 70–80% | Confirmado no kickoff | Banco Pan |
| `L_min` — limite mínimo | **R$ 200** | Confirmado no TAP | Banco Pan |
| `L_max` — limite máximo | **R$ 25.000** | Confirmado no kickoff | Banco Pan |
| `LGD` — Loss Given Default | **0,60** (valor provisório em uso; substituir pelo valor fornecido pelo parceiro) | Fornecido pelo parceiro | Banco Pan |
| `PD_ref` — teto de inadimplência física | Valor único fornecido diretamente pelo parceiro por safra; não calculado pelo modelo | Fornecido pelo parceiro | Banco Pan |
| `PD_fin_ref` — teto de inadimplência financeira | Valor único fornecido diretamente pelo parceiro por safra; não calculado pelo modelo | Fornecido pelo parceiro | Banco Pan |
| `V_min` — meta mínima de produção financeira | A ser fornecido por safra | A confirmar | Banco Pan |

---

## 3. Objetivo

O objetivo do modelo é **maximizar a rentabilidade esperada total da carteira de clientes ofertados**, definida como a diferença entre a receita esperada de interchange e a perda esperada por inadimplência, ponderada pela probabilidade de conversão de cada cliente.

Em termos de negócio, busca-se responder às seguintes perguntas estratégicas do banco:
- Mantendo o patamar atual de inadimplência, é possível ofertar limites melhores (maior produção financeira)?
- Mantendo o patamar atual de oferta, é possível reduzir a inadimplência esperada?

O modelo transforma a concessão de limite de uma decisão baseada em regras empíricas em uma decisão científica e sistemática, identificando o ponto ótimo de equilíbrio entre produção e risco.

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
| $C_i$ | Capacidade de pagamento do cliente $i$ | `capacidade_pagamento` ou `delta_capacidade_pagamento` (horizonte 30 dias) |
| $p_i$ | Probabilidade de conversão do cliente $i$ dado que recebe oferta | `score_propensao_contrato` (normalizado para [0,1]) |
| $F_i$ | Flag de restrição dura de concessão: $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa sobre o volume transacionado | **0,0175** (1,75%) — confirmado no kickoff |
| $u$ | Taxa de utilização média do limite (fração do limite efetivamente usada) | **0,70** (70%) — confirmado no kickoff |
| $LGD$ | Loss Given Default — fração do limite perdida em caso de default | **0,60** (provisório; será substituído pelo valor fornecido pelo parceiro) |
| $\overline{PD}^{\text{ref}}$ | Teto de inadimplência física da carteira — valor único fornecido pelo parceiro, não calculado pelo modelo | Fornecido pelo parceiro por safra |
| $\overline{PD}^{\text{fin,ref}}$ | Teto de inadimplência financeira ponderada — valor único fornecido pelo parceiro, não calculado pelo modelo | Fornecido pelo parceiro por safra |
| $V_{\min}$ | Meta mínima de produção financeira (volume total de limite ofertado) | A ser fornecido por safra |
| $L_{\min}$ | Limite mínimo de concessão | **R$ 200** |
| $L_{\max}$ | Limite máximo de concessão | **R$ 25.000** — confirmado no kickoff |

### 4.3. Variáveis de decisão

| Símbolo | Domínio | Descrição |
|---|---|---|
| $L_i$ | $[L_{\min},\ L_{\max}] = [200,\ 25.000]$ | Limite de crédito contínuo atribuído ao cliente $i$ |
| $x_i$ | $\{0, 1\}$ | Indicador de oferta: $x_i = 1$ se o cliente $i$ recebe oferta, 0 caso contrário |

---

## 5. Formulação matemática da tomada de decisão

A rentabilidade esperada de um cliente $i$ que recebe um limite $L_i$ é composta por dois termos:

- **Receita esperada de interchange:** $r \cdot u \cdot L_i$, onde $r = 0{,}0175$ é a taxa fixa de interchange e $u = 0{,}70$ é a taxa de utilização média do limite. A introdução de $u$ corrige a superestimação da receita que ocorreria ao assumir utilização de 100% do limite. Modelar $u$ como função de $L_i$ tornaria o problema não-linear; adota-se portanto $u$ fixo, alinhado ao escopo do curso.
- **Perda esperada (Expected Loss):** $PD_i \cdot LGD \cdot L_i$, representando a fração esperada do limite que será perdida em caso de inadimplência.

Ambos os termos são lineares em $L_i$ dado que $r$, $u$, $LGD$ e $PD_i$ são constantes para cada cliente. A rentabilidade líquida esperada por unidade de limite é portanto:

$$\pi_i = r \cdot u - PD_i \cdot LGD$$

Note que $\pi_i > 0$ somente quando $PD_i < \frac{r \cdot u}{LGD}$. Clientes acima desse limiar têm $\pi_i < 0$, fazendo com que o modelo tenda a não ofertá-los ou a reduzir seus limites.

A propensão de conversão $p_i$ pondera a rentabilidade pelo fato de que o cliente precisa contratar o produto para gerar receita. A **função objetivo** é:

$$\max \sum_{i=1}^{N} p_i \cdot (r \cdot u - PD_i \cdot LGD) \cdot L_i$$

A função objetivo é linear em $L_i$ dado que $p_i$, $r$, $u$, $LGD$ e $PD_i$ são constantes para cada cliente. Não é necessária variável auxiliar: a restrição de domínio R6 já garante que $L_i = 0$ sempre que $x_i = 0$, pois impõe $L_i \leq L_{\max} \cdot x_i$. Clientes não ofertados contribuem com zero ao somatório, de modo que o acoplamento entre a decisão de oferta ($x_i$) e o limite ($L_i$) é inteiramente capturado pelo domínio das variáveis.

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

$\overline{PD}^{\text{ref}}$ é um parâmetro externo ao modelo, definido e fornecido pelo Banco Pan. O modelo o trata como constante; nenhum cálculo sobre os dados da base é necessário para obtê-lo.

*Justificativa econômica:* impede que a seleção de clientes ofertados resulte em uma carteira com perfil de risco médio pior do que o tolerado pelo banco. Controla o risco em termos de quantidade esperada de clientes inadimplentes.

---

**R4 — Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite da carteira ofertada não pode superar o teto $\overline{PD}^{\text{fin,ref}}$, valor fornecido diretamente pelo parceiro para cada safra.

$$\sum_{i=1}^{N} PD_i \cdot L_i \leq \overline{PD}^{\text{fin,ref}} \cdot \sum_{i=1}^{N} L_i$$

$\overline{PD}^{\text{fin,ref}}$ é um parâmetro externo ao modelo, definido e fornecido pelo Banco Pan. Como R6 garante $L_i = 0$ para clientes não ofertados, a somatória percorre efetivamente apenas os clientes com oferta ativa.

*Justificativa econômica:* complementa R3 ao controlar o risco ponderado pela exposição financeira. Um cliente com PD alta e limite alto representa perda esperada desproporcional em termos monetários; esta restrição impede que a carteira concentre esse perfil mesmo que a média simples de R3 seja respeitada.

---

**R5 — Meta mínima de produção financeira**

O volume total de limite ofertado deve atingir a meta mínima estabelecida para a safra.

$$\sum_{i=1}^{N} L_i \geq V_{\min}$$

Como R6 garante $L_i = 0$ para clientes não ofertados, este somatório equivale ao volume total de limites atribuídos apenas aos clientes com oferta ativa.

*Justificativa econômica:* o banco opera com objetivos estratégicos de crescimento de carteira. Uma solução matematicamente ótima que aprove muito poucos clientes pode não ser viável do ponto de vista de negócio. O valor de $V_{\min}$ será fornecido pelo banco por safra; como ponto de partida, pode-se usar a análise descritiva do volume historicamente concedido na base.

---

**R6 — Domínio e acoplamento entre oferta e limite**

O limite de cada cliente é restrito ao intervalo $[L_{\min}, L_{\max}]$ quando há oferta, e forçado a zero quando não há.

$$L_{\min} \cdot x_i \leq L_i \leq L_{\max} \cdot x_i \quad \forall\ i$$

Esta restrição cumpre dois papéis simultaneamente: impõe o limite mínimo de R$ 200 e o máximo de R$ 25.000 para clientes ofertados ($x_i = 1$), e garante $L_i = 0$ para clientes não ofertados ($x_i = 0$).

$$x_i \in \{0, 1\}, \quad L_i \geq 0 \quad \forall\ i$$

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada, o resultado do modelo e a comparação com o limite anteriormente ofertado pela política vigente.

Parâmetros adotados neste exemplo: $r = 0{,}0175$ (1,75% de interchange), $u = 0{,}70$ (70% de utilização), $LGD = 0{,}60$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{ref}} = 0{,}08$.

| Cliente | PD_i | C_i (R$) | p_i | π_i = r·u − PD·LGD | Limite atual (R$) | Limite ótimo L_i* (R$) | Variação |
|---|---|---|---|---|---|---|---|
| A | 0,02 | 2.000 | 0,75 | +0,00035 | 1.500 | 25.000 | +1567% |
| B | 0,05 | 1.500 | 0,60 | −0,01775 | 1.000 | 0 (não ofertado) | −100% |
| C | 0,03 | 3.000 | 0,80 | −0,00575 | 2.000 | 0 (não ofertado) | −100% |
| D | 0,01 | 5.000 | 0,90 | +0,00635 | 3.000 | 25.000 | +733% |
| E | 0,08 | 1.000 | 0,50 | −0,03575 | 800 | 0 (não ofertado) | −100% |
| F | 0,02 | 4.000 | 0,85 | +0,00035 | 1.200 | 25.000 | +1983% |

**Interpretação:** Com $r \cdot u = 0{,}01225$, o limiar de rentabilidade é $PD_i < 0{,}01225 / 0{,}60 \approx 0{,}0204$. Clientes B, C e E têm $\pi_i < 0$ e são excluídos da oferta pela função objetivo. Clientes rentáveis (A, D, F) recebem o maior limite possível dentro dos bounds de R6, ou seja, $L_{\max} = 25.000$, pois o modelo não possui restrição intermediária de alavancagem por faixa de risco. A PD média dos ofertados (≈ 0,013) está bem abaixo de $\overline{PD}^{\text{ref}} = 0{,}08$, indicando que a restrição de inadimplência física (R3) não é ativa neste exemplo.

## 8. Análise crítica

O problema original estabelece que a solução deve ser formulada como otimização linear, que os scores de crédito são fornecidos como dados (não ajustados pelo projeto) e que as receitas de cartão rotativo com juros estão explicitamente fora do escopo por comprometerem a linearidade. A modelagem adotada é fiel a essas diretrizes, mas implica simplificações que devem ser compreendidas antes da implantação.

A receita é modelada exclusivamente como interchange sobre o volume transacionado, a uma taxa fixa $r$ e utilização média $u$ constantes para todos os clientes. Na prática, clientes distintos utilizam o limite de formas diferentes, e a receita real de um portfólio inclui juros rotativos, anuidades e outros encargos. Essa simplificação foi deliberada para manter a linearidade, mas significa que a função objetivo subestima a receita de clientes de alto giro e pode superestimar a de clientes com uso mais esporádico.

A perda esperada é calculada como $PD_i \cdot LGD \cdot L_i$, onde $LGD$ é um parâmetro único fornecido pelo parceiro e aplicado uniformemente a toda a base. O valor provisório adotado é $LGD = 0{,}60$; ao receber o valor definitivo do Banco Pan, basta substituí-lo no modelo sem qualquer outra alteração estrutural. Vale notar que um LGD uniforme ignora a heterogeneidade de recuperação entre segmentos e safras, o que é uma simplificação consciente para manter a linearidade do problema.

Por fim, o modelo define limites ótimos assumindo que os parâmetros de entrada ($PD_i$, $p_i$) são estáveis dentro de uma safra. Na prática, scores podem apresentar deriva ao longo do tempo. Recomenda-se monitorar a estabilidade dos scores entre safras antes de utilizar os parâmetros de uma safra para calibrar restrições de outra.

## Referências

HILLIER, F. S.; LIEBERMAN, G. J. **Introduction to Operations Research**. 10. ed. New York: McGraw-Hill, 2015.

BERTSIMAS, D.; TSITSIKLIS, J. N. **Introduction to Linear Optimization**. Belmont: Athena Scientific, 1997.

BASEL COMMITTEE ON BANKING SUPERVISION. **International Convergence of Capital Measurement and Capital Standards: A Revised Framework** (Basel II). Bank for International Settlements, 2004.

SIDDIQI, N. **Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring**. New Jersey: John Wiley & Sons, 2006.

THOMAS, L. C.; EDELMAN, D. B.; CROOK, J. N. **Credit Scoring and Its Applications**. Philadelphia: SIAM, 2002.

ANDERSON, R. **The Credit Scoring Toolkit: Theory and Practice for Retail Credit Risk Management**. Oxford: Oxford University Press, 2007.

MORO, S.; CORTEZ, P.; RITA, P. A data-driven approach to predict the success of bank telemarketing. **Decision Support Systems**, v. 62, p. 22–31, 2014.
