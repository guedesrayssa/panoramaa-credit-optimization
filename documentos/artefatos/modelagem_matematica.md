# Modelagem Matemática para Definição de Limites de Crédito

## 1. Contexto do problema

O problema de otimização surge no contexto da definição eficiente de limites pré-aprovados de crédito para clientes de cartão do Banco Pan. Especificamente, trata-se da necessidade de determinar, para cada cliente elegível, um limite de crédito que maximize o retorno esperado do banco, ao mesmo tempo que controla o risco de inadimplência e respeita a capacidade de pagamento do cliente.

Cada cliente possui características distintas, como score de crédito, probabilidade de inadimplência, renda estimada e capacidade de pagamento, que influenciam diretamente tanto o risco quanto o potencial de retorno associado à concessão de crédito. A decisão sobre qual limite conceder impacta não apenas a probabilidade de contratação e de uso do produto, mas também a exposição financeira do banco em caso de inadimplência.

Além disso, há restrições operacionais e de negócio que devem ser respeitadas. Entre elas, destacam-se limites mínimos e máximos de concessão, restrições de alavancagem em relação à capacidade de pagamento e a necessidade de manter o nível de risco da carteira dentro de patamares aceitáveis. Clientes com maior risco não devem receber, proporcionalmente, mais crédito do que clientes menos arriscados.

O modelo retorna o limite ótimo $L_i$ como variável contínua. A conversão para valores discretos (múltiplos de R$ 50, conforme exigido operacionalmente) é realizada em etapa de pós-processamento no código, fora do escopo da formulação matemática.

Diante disso, o desafio consiste em encontrar a atribuição ótima de limites de crédito em nível individual (ou por grupos de clientes), equilibrando retorno e risco sob múltiplas restrições. O objetivo é transformar uma decisão tradicionalmente baseada em regras empíricas em um processo estruturado, fundamentado em otimização matemática.

Esse problema se enquadra na classe de problemas de alocação de recursos com restrições de risco e capacidade, sendo altamente relevante para instituições financeiras que buscam maximizar a rentabilidade de suas carteiras de crédito de forma sustentável e controlada.

O modelo opera em regime **batch (BET)**, sendo executado tipicamente uma vez por mês sobre a base de clientes elegíveis. O tempo de processamento admissível é de até algumas horas; execuções que demandem dias são inviáveis para o ciclo de testes da equipe de políticas de crédito.

---

## 2. Dados disponíveis

A base de dados fornecida pelo Banco Pan contém informações de diferentes safras de clientes correntistas elegíveis ao cartão de crédito. Os campos são classificados abaixo em três categorias: **variáveis de entrada do modelo** (usadas na tomada de decisão), **variáveis ex-post** (disponíveis apenas após a concessão, usadas somente para validação) e **parâmetros de negócio** (fornecidos pelo banco fora da base).

### 2.1 Variáveis de entrada do modelo

| Campo | Descrição | Papel na modelagem |
|---|---|---|
| `pd_produto` | Probabilidade de inadimplência no produto cartão, derivada do `score_interno` via transformação `PD = 1 − score/1000` (aprox.) | Parâmetro central de risco PD_i na função objetivo e nas restrições R4/R5 |
| `capacidade_pagamento` | Estimativa interna da capacidade de pagamento mensal do cliente | Teto de alavancagem na restrição R3 |
| `delta_capacidade_pagamento` | Capacidade de pagamento deduzida dos saldos a vencer nos próximos **30 dias** | Versão refinada de C_i que desconta compromissos financeiros já contratados no horizonte imediato |
| `score_propensao_contrato` | Score de propensão à contratação a nível banco (não específico ao produto cartão); ordena clientes pela probabilidade de aderir ao produto dado que recebem a oferta | Peso p_i de conversão esperada na função objetivo |
| `flag_filtros` | Indicador de perfil restrito à concessão por regras de negócio (filtro duro) | Restrição binária de elegibilidade R1; clientes com flag = 1 devem ser excluídos |
| `score_interno` | Score de crédito interno (0–1000), output de modelo de ML específico para o produto cartão; principal ordenador de risco no produto | Principal variável para estratificação em faixas para definição do multiplicador α_k |
| `score_generico_1` / `score_generico_2` | Scores de mercado fornecidos por bureau de crédito; ordenam risco a nível mercado, não produto | Uso secundário: criação de faixas de risco complementares; pré-filtro (score de bureau muito baixo pode dispensar avaliação pelo score interno) |
| `score_credito_cross` | Score de crédito multiproduto a nível banco | Segmentação complementar; captura risco generalizado do cliente, incluindo comportamento em outros produtos |
| `renda_estimada` | Estimativa interna de renda do cliente | Proxy alternativo de C_i para estratificação; variável de apoio em análise exploratória |
| `fx_idade` | Faixa etária do cliente | Variável de segmentação para análise exploratória |
| `safra_ref_uso` | Safra de referência (M1, M2, M3) | Controle temporal; permite calcular PD_ref e PD_fin_ref por safra para as restrições R4 e R5 |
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
| `α_k` — multiplicador de alavancagem por faixa | Baixo risco: até **1,7–1,8×** C_i; alto risco: **0,3–0,4×** C_i. Grupos devem propor a tabela completa; banco validará ao longo do projeto | A propor | Grupos → validação pelo banco |
| `LGD` — Loss Given Default | A ser fornecido pelo banco | Pendente | Banco Pan |
| `PD_ref` — teto de inadimplência física | A ser fornecido por safra | A confirmar | Banco Pan |
| `PD_fin_ref` — teto de inadimplência financeira | A ser fornecido por safra | A confirmar | Banco Pan |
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
| $k$ | Índice de faixa de risco, com $k \in \{1, 2, \ldots, K\}$ (estratos definidos a partir do `score_interno`) |

### 4.2. Parâmetros

| Símbolo | Descrição | Valor / Fonte |
|---|---|---|
| $PD_i$ | Probabilidade de inadimplência do cliente $i$ | `pd_produto` |
| $C_i$ | Capacidade de pagamento do cliente $i$ | `capacidade_pagamento` ou `delta_capacidade_pagamento` (horizonte 30 dias) |
| $p_i$ | Probabilidade de conversão do cliente $i$ dado que recebe oferta | `score_propensao_contrato` (normalizado para [0,1]) |
| $F_i$ | Flag de restrição dura de concessão: $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa sobre o volume transacionado | **0,0175** (1,75%) — confirmado no kickoff |
| $u$ | Taxa de utilização média do limite (fração do limite efetivamente usada) | **0,70** (70%) — confirmado no kickoff |
| $LGD$ | Loss Given Default — fração do limite perdida em caso de default | Pendente — a ser fornecido pelo banco |
| $\alpha_k$ | Multiplicador de alavancagem para a faixa de risco $k$; decrescente em $k$ | A propor; referência: 1,7–1,8× para baixo risco; 0,3–0,4× para alto risco |
| $\overline{PD}^{\text{ref}}$ | Inadimplência física máxima permitida para a carteira ofertada | A ser fornecido por safra |
| $\overline{PD}^{\text{fin,ref}}$ | Inadimplência financeira máxima permitida (ponderada pelo limite) | A ser fornecido por safra |
| $V_{\min}$ | Meta mínima de produção financeira (volume total de limite ofertado) | A ser fornecido por safra |
| $L_{\min}$ | Limite mínimo de concessão | **R$ 200** |
| $L_{\max}$ | Limite máximo de concessão | **R$ 25.000** — confirmado no kickoff |

### 4.3. Variáveis de decisão

| Símbolo | Domínio | Descrição |
|---|---|---|
| $L_i$ | $[L_{\min},\ L_{\max}] = [200,\ 25.000]$ | Limite de crédito contínuo atribuído ao cliente $i$; convertido a múltiplo de R$ 50 em pós-processamento no código |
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

A função objetivo é linear em $L_i$ dado que $p_i$, $r$, $u$, $LGD$ e $PD_i$ são constantes para cada cliente. Não é necessária variável auxiliar: a restrição de domínio R7 já garante que $L_i = 0$ sempre que $x_i = 0$, pois impõe $L_i \leq L_{\max} \cdot x_i$. Clientes não ofertados contribuem com zero ao somatório, de modo que o acoplamento entre a decisão de oferta ($x_i$) e o limite ($L_i$) é inteiramente capturado pelo domínio das variáveis, sem necessidade de restrições auxiliares.

O resultado do modelo é $L_i \in [L_{\min}, L_{\max}]$ como valor contínuo. A conversão para múltiplos de R$ 50 é aplicada em pós-processamento no código, após a resolução do problema de otimização.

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

**R3 — Alavancagem ajustada ao risco**

O limite concedido não pode exceder um múltiplo $\alpha_k$ da capacidade de pagamento do cliente, onde $\alpha_k$ é decrescente com o risco: clientes menos arriscados (score alto) podem ser mais alavancados; clientes mais arriscados (score baixo) têm teto menor.

$$L_i \leq \alpha_k \cdot C_i \cdot x_i \quad \forall\ i,\ k = \text{faixa}(\text{score\_interno}_i)$$

com $\alpha_1 \geq \alpha_2 \geq \ldots \geq \alpha_K$, onde $k=1$ corresponde ao menor risco.

Referência para proposta inicial: $\alpha \approx 1{,}7$–$1{,}8$ para clientes de baixo risco; $\alpha \approx 0{,}3$–$0{,}4$ para clientes de alto risco. A tabela completa de $\alpha_k$ deve ser proposta pelos grupos e será validada pelo banco ao longo do projeto.

*Justificativa econômica:* impede que o banco concentre exposição em clientes de alto risco, garantindo que a alavancagem seja compatível com a capacidade de pagamento. Reflete o princípio regulatório de responsabilidade na concessão.

---

**R4 — Inadimplência física da carteira**

A inadimplência física média dos clientes ofertados (média simples das PDs) não pode superar o nível de referência da carteira atual.

$$\sum_{i=1}^{N} x_i \cdot PD_i \leq \overline{PD}^{\text{ref}} \cdot \sum_{i=1}^{N} x_i$$

$\overline{PD}^{\text{ref}}$ pode ser estimado inicialmente como a PD média dos clientes que receberam `limite_ofertado` na base, até confirmação do banco por safra.

*Justificativa econômica:* garante que a carteira resultante não seja, em média, mais arriscada do que a política vigente. Controla o perfil de risco em termos de quantidade de clientes inadimplentes esperados.

---

**R5 — Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite concedido não pode superar o nível de referência.

$$\sum_{i=1}^{N} PD_i \cdot L_i \leq \overline{PD}^{\text{fin,ref}} \cdot \sum_{i=1}^{N} L_i$$

Como R7 garante $L_i = 0$ para clientes não ofertados, a somatória percorre efetivamente apenas os clientes com oferta ativa, sem necessidade de multiplicar por $x_i$ explicitamente.

*Justificativa econômica:* controla a exposição financeira total ao risco. Um cliente com PD alta e limite alto representa perda esperada desproporcional; esta restrição impede que a carteira concentre esse perfil.

---

**R6 — Meta mínima de produção financeira**

O volume total de limite ofertado deve atingir a meta mínima estabelecida para a safra.

$$\sum_{i=1}^{N} L_i \geq V_{\min}$$

Como R7 garante $L_i = 0$ para clientes não ofertados, este somatório equivale ao volume total de limites atribuídos apenas aos clientes com oferta ativa.

*Justificativa econômica:* o banco opera com objetivos estratégicos de crescimento de carteira. Uma solução matematicamente ótima que aprove muito poucos clientes pode não ser viável do ponto de vista de negócio. O valor de $V_{\min}$ será fornecido pelo banco por safra; como ponto de partida, pode-se usar a análise descritiva do volume historicamente concedido na base.

---

**R7 — Domínio e acoplamento entre oferta e limite**

O limite de cada cliente é restrito ao intervalo $[L_{\min}, L_{\max}]$ quando há oferta, e forçado a zero quando não há.

$$L_{\min} \cdot x_i \leq L_i \leq L_{\max} \cdot x_i \quad \forall\ i$$

Esta restrição cumpre dois papéis simultaneamente: impõe o limite mínimo de R$ 200 e o máximo de R$ 25.000 para clientes ofertados ($x_i = 1$), e garante $L_i = 0$ para clientes não ofertados ($x_i = 0$) — eliminando a necessidade de qualquer variável auxiliar na função objetivo ou nas demais restrições.

$$x_i \in \{0, 1\}, \quad L_i \geq 0 \quad \forall\ i$$

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada, o resultado do modelo e a comparação com o limite anteriormente ofertado pela política vigente.

Parâmetros adotados neste exemplo: $r = 0{,}0175$ (1,75% de interchange), $u = 0{,}70$ (70% de utilização), $LGD = 0{,}60$, $L_{\min} = 200$, $L_{\max} = 25.000$, $\overline{PD}^{\text{ref}} = 0{,}08$. Multiplicadores α: baixo risco = 1,8; médio risco = 1,0; alto risco = 0,4. Os limites ótimos apresentados são valores contínuos; a conversão para múltiplos de R$ 50 ocorre em pós-processamento.

| Cliente | PD_i | C_i (R$) | p_i | Faixa de risco | α_k | Teto R3 (R$) | π_i = r·u − PD·LGD | Limite atual (R$) | Limite ótimo L_i* (R$) | Variação |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 0,02 | 2.000 | 0,75 | Baixo | 1,8 | 3.600 | +0,00035 | 1.500 | 3.600 | +140% |
| B | 0,05 | 1.500 | 0,60 | Médio | 1,0 | 1.500 | −0,01775 | 1.000 | 0 (não ofertado) | −100% |
| C | 0,03 | 3.000 | 0,80 | Baixo | 1,8 | 5.400 | −0,00575 | 2.000 | 0 (não ofertado) | −100% |
| D | 0,01 | 5.000 | 0,90 | Baixo | 1,8 | 9.000 | +0,00635 | 3.000 | 9.000 | +200% |
| E | 0,08 | 1.000 | 0,50 | Alto | 0,4 | 400 | −0,03575 | 800 | 0 (não ofertado) | −100% |
| F | 0,02 | 4.000 | 0,85 | Baixo | 1,8 | 7.200 | +0,00035 | 1.200 | 7.200 | +500% |

**Interpretação:** Com $r \cdot u = 0{,}01225$, o limiar de rentabilidade é $PD_i < 0{,}01225 / 0{,}60 \approx 0{,}0204$. Clientes B, C e E têm $\pi_i < 0$ e são excluídos da oferta. Clientes rentáveis (A, D, F) recebem o maior limite possível dentro do teto de R3. A PD média dos ofertados (≈ 0,013) está bem abaixo de $\overline{PD}^{\text{ref}} = 0{,}08$, indicando que R4 não é a restrição ativa neste exemplo.

---

### 7.2. Análise de sensibilidade

A tabela a seguir mostra como a rentabilidade total esperada da carteira e o perfil de aprovação variam conforme parâmetros-chave do modelo mudam, mantendo os 6 clientes do exemplo acima.

**Sensibilidade à taxa de utilização `u`** (mantendo $r = 0{,}0175$, $LGD = 0{,}60$, demais parâmetros fixos):

| Taxa u | Limiar de PD rentável | Clientes aprovados | Volume total (R$) | Rentabilidade esperada total (R$) |
|---|---|---|---|---|
| 0,50 | 0,0146 | 2 (D, F) | 16.200 | 72,90 |
| 0,70 | 0,0204 | 3 (A, D, F) | 19.800 | 141,57 |
| 0,80 | 0,0233 | 3 (A, D, F) | 19.800 | 168,30 |
| 1,00 | 0,0292 | 4 (A, C, D, F) | 25.200 | 252,00 |

**Interpretação:** A taxa de utilização desloca diretamente o limiar de rentabilidade. Com $u = 0{,}70$ (valor adotado conforme kickoff), o modelo é mais conservador do que assumir 100% de utilização, excluindo corretamente clientes cuja margem de interchange não cobre a perda esperada em condições realistas de uso. Adotar $u = 1{,}00$ superestimaria a receita e poderia incluir clientes com saldo esperado negativo.

---

**Sensibilidade ao multiplicador de alavancagem `α` (faixa de risco baixo):**

| α (baixo risco) | Teto R3 — A (R$) | Teto R3 — D (R$) | Teto R3 — F (R$) | Volume total (R$) | Rentabilidade total (R$) |
|---|---|---|---|---|---|
| 0,5 | 1.000 | 2.500 | 2.000 | 5.500 | 39,16 |
| 1,0 | 2.000 | 5.000 | 4.000 | 11.000 | 78,32 |
| 1,8 | 3.600 | 9.000 | 7.200 | 19.800 | 141,57 |
| 2,5 | 5.000 | 12.500 | 10.000 | 27.500 | 195,80 |
| 3,0 | 6.000 | 15.000 | 12.000 | 33.000 | 234,96 |

**Interpretação:** Para clientes rentáveis, R3 é a restrição ativa — o modelo sempre empurra o limite até o teto permitido quando $\pi_i > 0$. Isso demonstra que a proposta e validação cuidadosa dos multiplicadores por faixa é crítica: valores conservadores (α < 1) comprimem severamente a rentabilidade, enquanto valores muito permissivos podem gerar exposição excessiva. O intervalo 1,7–1,8 confirmado no kickoff representa um equilíbrio entre crescimento de carteira e concessão responsável.

---

## 8. Análise crítica e sensibilidade

Ao ser realizada uma análise crítica do modelo foram identificadas duas limitações principais: (i) `pd_produto` pode estar mal calibrado ou apresentar instabilidade entre safras, comprometendo a qualidade das decisões; (ii) a suposição de receita proporcional ao limite ($r \cdot u \cdot L_i$) e de LGD uniforme simplifica excessivamente comportamentos de uso e severidade entre segmentos.

Outro fator importante é o impacto de variações em parâmetros relevantes, como por exemplo um aumento em `r` torna clientes de PD limítrofe economicamente rentáveis, ampliando o volume ofertado e elevando o risco médio da carteira, em contra partida uma redução em `r` tem o efeito oposto, restringindo aprovações e concentrando exposição em perfis de baixa PD. Além disso, a elevação de $\alpha_k$ permite limites maiores para faixas de menor risco, aumentando potencial de retorno, mas pode tornar ativa a restrição R5 e demandar reavaliação de $\overline{PD}^{\text{ref}}$ e de LGD.

É recomendado ficar atento durante testes e hipóteses ao comportamento dessa variáveis, podendo ser necessário recalibrar PD e LGD por segmento, incorporar uma função de uso $u_i(L)$ quando disponível e executar mais análises de cenário para `r` e $\alpha_k$ antes da implantação operacional.

## Referências

HILLIER, F. S.; LIEBERMAN, G. J. **Introduction to Operations Research**. 10. ed. New York: McGraw-Hill, 2015.

BERTSIMAS, D.; TSITSIKLIS, J. N. **Introduction to Linear Optimization**. Belmont: Athena Scientific, 1997.

BASEL COMMITTEE ON BANKING SUPERVISION. **International Convergence of Capital Measurement and Capital Standards: A Revised Framework** (Basel II). Bank for International Settlements, 2004.

SIDDIQI, N. **Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring**. New Jersey: John Wiley & Sons, 2006.

THOMAS, L. C.; EDELMAN, D. B.; CROOK, J. N. **Credit Scoring and Its Applications**. Philadelphia: SIAM, 2002.

ANDERSON, R. **The Credit Scoring Toolkit: Theory and Practice for Retail Credit Risk Management**. Oxford: Oxford University Press, 2007.

MORO, S.; CORTEZ, P.; RITA, P. A data-driven approach to predict the success of bank telemarketing. **Decision Support Systems**, v. 62, p. 22–31, 2014.
