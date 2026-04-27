# Modelagem Matemática para Definição de Limites de Crédito

## 1. Contexto do problema

O problema de otimização surge no contexto da definição eficiente de limites pré-aprovados de crédito para clientes de cartão do Banco Pan. Especificamente, trata-se da necessidade de determinar, para cada cliente elegível, um limite de crédito que maximize o retorno esperado do banco, ao mesmo tempo que controla o risco de inadimplência e respeita a capacidade de pagamento do cliente.

Cada cliente possui características distintas, como score de crédito, probabilidade de inadimplência, renda estimada e capacidade de pagamento, que influenciam diretamente tanto o risco quanto o potencial de retorno associado à concessão de crédito. A decisão sobre qual limite conceder impacta não apenas a probabilidade de contratação e de uso do produto, mas também a exposição financeira do banco em caso de inadimplência.

Além disso, há restrições operacionais e de negócio que devem ser respeitadas. Entre elas, destacam-se limites mínimos de concessão, discretização dos valores ofertados, restrições de alavancagem em relação à capacidade de pagamento e a necessidade de manter o nível de risco da carteira dentro de patamares aceitáveis. Clientes com maior risco não devem receber, proporcionalmente, mais crédito do que clientes menos arriscados.

Diante disso, o desafio consiste em encontrar a atribuição ótima de limites de crédito em nível individual (ou por grupos de clientes), equilibrando retorno e risco sob múltiplas restrições. O objetivo é transformar uma decisão tradicionalmente baseada em regras empíricas em um processo estruturado, fundamentado em otimização matemática.

Esse problema se enquadra na classe de problemas de alocação de recursos com restrições de risco e capacidade, sendo altamente relevante para instituições financeiras que buscam maximizar a rentabilidade de suas carteiras de crédito de forma sustentável e controlada.

---

## 2. Dados disponíveis

A base de dados fornecida pelo Banco Pan contém informações de diferentes safras de clientes correntistas elegíveis ao cartão de crédito. Os campos relevantes para a modelagem são descritos abaixo.

| Campo | Descrição | Papel na modelagem |
|---|---|---|
| `pd_produto` | Probabilidade de inadimplência no produto, derivada do score interno | Parâmetro central de risco (PD_i) na função objetivo e nas restrições de inadimplência |
| `capacidade_pagamento` | Estimativa interna da capacidade de pagamento mensal do cliente | Teto de alavancagem na restrição R3 |
| `delta_capacidade_pagamento` | Capacidade de pagamento deduzida dos saldos a vencer em determinado horizonte | Versão refinada de C_i para clientes com compromissos futuros já contratados |
| `score_propensao_contrato` | Score de propensão à conversão do produto | Peso p_i de conversão esperada na função objetivo |
| `flag_filtros` | Indicador de perfil restrito à concessão por regras de negócio | Restrição binária de elegibilidade (R1) |
| `limite_ofertado` | Limite ofertado pela política atual do banco | Benchmark de comparação para avaliação do modelo |
| `score_interno` | Score de crédito interno (output de modelo de ML) | Estratificação de risco para definição do multiplicador α por faixa |
| `score_credito_cross` | Score de crédito multiproduto | Segmentação complementar para clusters de risco |
| `renda_estimada` | Estimativa interna de renda do cliente | Proxy alternativo de C_i; variável de estratificação |
| `fx_idade` | Faixa etária do cliente | Variável de segmentação para análise exploratória |
| `flag_contrato` | Indicador de contratação do produto (1 = contratou) | Validação empírica do score de propensão |
| `flag_ativacao` | Indicador de ativação do produto após contratação (1 = ativou) | Refinamento do p_i para clientes efetivamente ativos |
| `over30mob3` | Atraso superior a 30 dias nas 3 primeiras parcelas (1 = inadimplente) | Validação out-of-sample da PD estimada |
| `safra_ref_uso` | Safra de referência (M1, M2, M3) | Controle temporal para análise de estabilidade dos parâmetros |
| `token` | Identificador anonimizado do cliente | Chave de junção entre safras |

**Parâmetros de negócio não presentes na base (devem ser fornecidos ou estimados):**

| Parâmetro | Descrição | Impacto na modelagem |
|---|---|---|
| `r` | Taxa de interchange fixa sobre o volume transacionado | Coeficiente de receita na função objetivo |
| `LGD` | Loss Given Default — fração do limite perdida em caso de inadimplência | Fator de severidade na perda esperada |
| `α(faixa)` | Multiplicador de alavancagem por faixa de risco | Define o teto de L_i relativo à capacidade de pagamento em R3 |
| `PD_ref` | Nível máximo de inadimplência física da carteira atual | Parâmetro de referência para a restrição R4 |
| `PD_fin_ref` | Nível máximo de inadimplência financeira ponderada da carteira atual | Parâmetro de referência para a restrição R5 |

---

## 3. Objetivo

O objetivo do modelo é **maximizar a rentabilidade esperada total da carteira de clientes ofertados**, definida como a diferença entre a receita esperada de interchange e a perda esperada por inadimplência, ponderada pela probabilidade de conversão de cada cliente.

Em termos de negócio, busca-se encontrar o conjunto de limites individuais $L_i$ que, respeitando todas as restrições de risco e política de crédito, gere o maior retorno ajustado ao risco possível para o banco, transformando a concessão de limite de uma decisão empírica em uma decisão científica e sistemática.

---

## 4. Definições e Variáveis

### 4.1. Índices

| Símbolo | Descrição |
|---|---|
| $i$ | Índice do cliente, com $i \in \{1, 2, \ldots, N\}$ |
| $N$ | Total de clientes elegíveis na base |
| $k$ | Índice de faixa de risco, com $k \in \{1, 2, \ldots, K\}$ (estratos de PD) |

### 4.2. Parâmetros

| Símbolo | Descrição | Fonte |
|---|---|---|
| $PD_i$ | Probabilidade de inadimplência do cliente $i$ | `pd_produto` |
| $C_i$ | Capacidade de pagamento do cliente $i$ | `capacidade_pagamento` |
| $p_i$ | Probabilidade de conversão (contratação) do cliente $i$ | `score_propensao_contrato` |
| $F_i$ | Flag de restrição de concessão: $F_i = 1$ indica cliente inelegível | `flag_filtros` |
| $r$ | Taxa de interchange fixa (receita por unidade de limite transacionado) | Parâmetro de negócio |
| $LGD$ | Loss Given Default: fração do limite perdida em caso de default | Parâmetro de negócio |
| $\alpha_k$ | Multiplicador de alavancagem para a faixa de risco $k$ | Política de crédito |
| $\overline{PD}^{\text{ref}}$ | Inadimplência física máxima permitida para a carteira ofertada | Política de crédito |
| $\overline{PD}^{\text{fin,ref}}$ | Inadimplência financeira máxima permitida (ponderada pelo limite) | Política de crédito |
| $L_{\min}$ | Limite mínimo de concessão (R$ 200) | Regra de negócio |
| $L_{\max}$ | Limite máximo de concessão permitido pelo banco | Regra de negócio |
| $\Delta$ | Passo de discretização do limite (R$ 50) | Regra de negócio |

### 4.3. Variáveis de decisão

| Símbolo | Domínio | Descrição |
|---|---|---|
| $L_i$ | $\{0, 200, 250, 300, \ldots, L_{\max}\}$ | Limite de crédito atribuído ao cliente $i$ (múltiplo de R$ 50) |
| $x_i$ | $\{0, 1\}$ | Indicador de oferta: $x_i = 1$ se o cliente $i$ recebe oferta, 0 caso contrário |
| $k_i$ | $\mathbb{Z}^+$ | Variável auxiliar inteira tal que $L_i = \Delta \cdot k_i$ |

---

## 5. Formulação matemática da tomada de decisão

A rentabilidade esperada de um cliente $i$ que recebe um limite $L_i$ é composta por dois termos:

- **Receita esperada de interchange:** $r \cdot L_i$, assumindo utilização proporcional ao limite e taxa fixa $r$.
- **Perda esperada (Expected Loss):** $PD_i \cdot LGD \cdot L_i$, representando a fração esperada do limite que será perdida em caso de inadimplência.

Ambos os termos são lineares em $L_i$ dado que $r$, $LGD$ e $PD_i$ são constantes para cada cliente. A rentabilidade líquida esperada por unidade de limite é portanto:

$$\pi_i = (r - PD_i \cdot LGD)$$

Note que $\pi_i > 0$ somente quando a margem de interchange supera a perda esperada, o que impõe naturalmente uma seleção adversa: clientes com PD muito alta terão $\pi_i < 0$, fazendo com que o modelo tenda a não ofertá-los ou a reduzir seus limites.

A propensão de conversão $p_i$ pondera a rentabilidade pelo fato de que o cliente precisa contratar o produto para gerar receita. A **função objetivo** é:

$$\max \sum_{i=1}^{N} x_i \cdot p_i \cdot (r - PD_i \cdot LGD) \cdot L_i$$

O produto $x_i \cdot L_i$ torna o modelo bilinear. Para preservar a linearidade, adota-se a substituição $w_i = x_i \cdot L_i$ com as restrições de linearização:

$$w_i \leq L_{\max} \cdot x_i$$
$$w_i \leq L_i$$
$$w_i \geq L_i - L_{\max}(1 - x_i)$$
$$w_i \geq 0$$

Com isso, a função objetivo reescrita de forma linear é:

$$\max \sum_{i=1}^{N} p_i \cdot (r - PD_i \cdot LGD) \cdot w_i$$

---

## 6. Restrições que impactam a solução ótima

As restrições a seguir delimitam o espaço de soluções viáveis, garantindo que a solução ótima seja operacionalmente aplicável e alinhada à política de crédito do banco.

---

**R1 — Elegibilidade**

Clientes com perfil restrito não podem receber oferta, independentemente de sua rentabilidade esperada.

$$x_i = 0 \quad \forall\ i : F_i = 1$$

*Justificativa econômica:* regras de compliance, risco legal ou exclusões de política de crédito tornam certos clientes inelegíveis independentemente do retorno esperado.

---

**R2 — Limite mínimo de concessão**

Caso o cliente seja aprovado, o limite não pode ser inferior a R$ 200.

$$L_i \geq L_{\min} \cdot x_i \quad \forall\ i$$

*Justificativa econômica:* limites muito baixos têm baixa atratividade para o cliente e geram custos operacionais de emissão e gestão sem retorno proporcional.

---

**R3 — Alavancagem ajustada ao risco**

O limite concedido não pode exceder um múltiplo $\alpha_k$ da capacidade de pagamento do cliente, onde $\alpha_k$ é decrescente com o risco: clientes mais arriscados têm menor alavancagem permitida.

$$L_i \leq \alpha_k \cdot C_i \cdot x_i \quad \forall\ i,\ k = \text{faixa}(PD_i)$$

com $\alpha_1 \geq \alpha_2 \geq \ldots \geq \alpha_K$, onde $k=1$ corresponde ao menor risco.

*Justificativa econômica:* impede que o banco concentre exposição em clientes de alto risco, garantindo que a alavancagem seja compatível com a capacidade de pagamento. Reflete o princípio regulatório de responsabilidade na concessão.

---

**R4 — Inadimplência física da carteira**

A inadimplência física média dos clientes ofertados (média simples das PDs) não pode superar o nível de referência da carteira atual.

$$\sum_{i=1}^{N} x_i \cdot PD_i \leq \overline{PD}^{\text{ref}} \cdot \sum_{i=1}^{N} x_i$$

*Justificativa econômica:* garante que a carteira resultante não seja, em média, mais arriscada do que a política vigente. Controla o perfil de risco em termos de quantidade de clientes inadimplentes esperados.

---

**R5 — Inadimplência financeira ponderada**

A inadimplência financeira ponderada pelo limite concedido não pode superar o nível de referência.

$$\sum_{i=1}^{N} x_i \cdot PD_i \cdot L_i \leq \overline{PD}^{\text{fin,ref}} \cdot \sum_{i=1}^{N} x_i \cdot L_i$$

*Justificativa econômica:* controla a exposição financeira total ao risco. Um cliente com PD alta e limite alto representa perda esperada desproporcional; esta restrição impede que a carteira concentre esse perfil.

---

**R6 — Discretização do limite**

O limite deve ser um múltiplo inteiro de R$ 50, com valor mínimo de R$ 200.

$$L_i = \Delta \cdot k_i, \quad k_i \in \mathbb{Z}^+, \quad k_i \geq 4 \cdot x_i$$

onde $\Delta = 50$.

*Justificativa econômica:* valores discretizados simplificam a comunicação ao cliente, facilitam a operacionalização nos sistemas do banco e estão alinhados com as convenções do motor de crédito interno.

---

**R7 — Não negatividade e domínio**

$$L_i \geq 0, \quad x_i \in \{0,1\}, \quad k_i \in \mathbb{Z}^+ \quad \forall\ i$$

---

## 7. Tabelas de caso hipotético

### 7.1. Exemplo numérico com clientes fictícios

A tabela abaixo apresenta um caso hipotético com 6 clientes, ilustrando os dados de entrada, o resultado do modelo e a comparação com o limite anteriormente ofertado pela política vigente.

Parâmetros adotados neste exemplo: $r = 0{,}018$ (1,8% de interchange), $LGD = 0{,}60$, $\Delta = 50$, $L_{\min} = 200$, $\overline{PD}^{\text{ref}} = 0{,}08$, $\alpha$ por faixa: baixo risco = 3,0; médio risco = 2,0; alto risco = 1,0.

| Cliente | PD_i | C_i (R$) | p_i | Faixa de risco | α_k | Teto R3 (R$) | π_i = r − PD·LGD | Limite atual (R$) | Limite ótimo L_i* (R$) | Variação |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 0,02 | 2.000 | 0,75 | Baixo | 3,0 | 6.000 | +0,0060 | 1.500 | 2.000 | +33% |
| B | 0,05 | 1.500 | 0,60 | Médio | 2,0 | 3.000 | −0,0120 | 1.000 | 0 (não ofertado) | −100% |
| C | 0,03 | 3.000 | 0,80 | Baixo | 3,0 | 9.000 | +0,0000 | 2.000 | 2.000 | 0% |
| D | 0,01 | 5.000 | 0,90 | Baixo | 3,0 | 15.000 | +0,0120 | 3.000 | 5.000 | +67% |
| E | 0,08 | 1.000 | 0,50 | Alto | 1,0 | 1.000 | −0,0300 | 800 | 0 (não ofertado) | −100% |
| F | 0,04 | 2.500 | 0,70 | Médio | 2,0 | 5.000 | −0,0060 | 1.200 | 0 (não ofertado) | −100% |

**Interpretação:** O modelo identifica que clientes B, E e F possuem $\pi_i < 0$, ou seja, a perda esperada supera a receita de interchange para qualquer limite concedido. Eles são naturalmente excluídos da oferta. O cliente D, com baixíssima PD e alta propensão, recebe o maior limite possível dentro do teto de alavancagem. O cliente C opera exatamente no ponto de equilíbrio ($\pi_C = 0$), sendo mantido no nível atual.

---

### 7.2. Análise de sensibilidade

A tabela a seguir mostra como a rentabilidade total esperada da carteira e o perfil de aprovação variam conforme parâmetros-chave do modelo mudam, mantendo os 6 clientes do exemplo acima.

**Sensibilidade à taxa de interchange `r`:**

| Taxa r | Clientes aprovados | Volume total (R$) | PD física média | Rentabilidade total esperada (R$) |
|---|---|---|---|---|
| 0,010 | 2 (A, D) | 7.000 | 0,015 | 67,20 |
| 0,018 | 3 (A, C, D) | 9.000 | 0,020 | 144,00 |
| 0,025 | 4 (A, C, D, F) | 11.500 | 0,025 | 225,50 |
| 0,035 | 5 (A, B, C, D, F) | 14.500 | 0,032 | 378,40 |

**Interpretação:** À medida que o interchange aumenta, mais clientes passam a ter $\pi_i > 0$ e entram na solução ótima. Com $r = 0{,}035$, até o cliente B (PD = 5%) se torna rentável, sendo incluído na carteira. Isso demonstra a sensibilidade direta da decisão de aprovação ao parâmetro de receita.

---

**Sensibilidade ao limite máximo de alavancagem `α` (faixa de risco baixo):**

| α (baixo risco) | Limite ótimo A (R$) | Limite ótimo D (R$) | PD financeira | Rentabilidade total esperada (R$) |
|---|---|---|---|---|
| 1,0 | 2.000 | 5.000 | 0,018 | 133,20 |
| 2,0 | 2.000 | 5.000 | 0,018 | 133,20 |
| 3,0 | 2.000 | 5.000 | 0,018 | 144,00 |
| 4,0 | 2.000 | 8.000 | 0,019 | 200,16 |
| 5,0 | 2.000 | 10.000 | 0,020 | 248,40 |

**Interpretação:** Nos casos com $\alpha \leq 2$, o teto de alavancagem do cliente D já estava ativo ($\alpha \cdot C_D = 2 \times 5.000 = 10.000 > L_{\max}$ assumido como R$5.000), de modo que o α não era a restrição ativa. A partir de $\alpha = 4$, o modelo pode elevar o limite de D acima de R$5.000, aumentando a rentabilidade total. Isso evidencia quando a restrição de alavancagem é binding (ativa) e quando não é.

---

## 8. Análise crítica e sensibilidade

Ao ser reaizada um análise crítica do modelo foram identificadas duas limitações principais: (i) `pd_produto` pode estar mal calibrado ou apresentar instabilidade entre safras, comprometendo a qualidade das decisões; (ii) a suposição de receita proporcional ao limite ($r\cdot L_i$) e de LGD uniforme simplifica excessivamente comportamentos de uso e severidade entre segmentos.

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
