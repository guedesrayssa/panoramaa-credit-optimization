# Interpretação Econômica do Modelo de Otimização de Limite de Crédito
---

## Introdução

<!-- 
Contextualizar brevemente o modelo desenvolvido (sem descrevê-lo tecnicamente).
Deixar claro que este documento não explica o modelo matemático, mas traduz
o que ele faz economicamente e quais decisões ele efetivamente toma.
~2–3 parágrafos.
-->

---

## 1. Interpretação Econômica da Função Objetivo

> *Peso: 25% da avaliação*

### 1.1 O que a função objetivo representa economicamente?

<!--
Responder: o modelo está maximizando receita? Minimizando perda esperada?
Qual é a grandeza econômica central que ele otimiza?
Traduzir em linguagem de negócio, não matemática.
-->

### 1.2 Lógica de geração de valor

<!--
Explicar o mecanismo pelo qual o modelo cria valor para o banco:
- Qual a proxy de rentabilidade utilizada (margem, EAD, PD, LGD...)?
- Como o modelo diferencia clientes "bons" de clientes "ruins" economicamente?
- Qual é o horizonte temporal implícito da função objetivo?
-->

### 1.3 Distorções econômicas potenciais

<!--
Identificar incentivos perversos ou limitações estruturais da função objetivo:
- O modelo incentiva risco excessivo em algum segmento?
- Há miopia de curto prazo (ignora impactos de longo prazo)?
- Existem externalidades não capturadas (ex.: impacto de inadimplência na liquidez)?
- O que a função objetivo deixa de medir que seria relevante para o banco?
-->

---

## 2. Interpretação das Restrições como Políticas de Negócio

> *Peso: 25% da avaliação*

### 2.1 Mapeamento restrição → política bancária

<!--
Para cada grupo de restrições do modelo, preencher a tabela abaixo:

| Grupo de Restrições | Política do Banco Representada | Risco Controlado |
|---------------------|-------------------------------|-----------------|
| [Restrição 1]       | [Ex.: teto de inadimplência]  | [Ex.: risco de crédito] |
| [Restrição 2]       | [...]                         | [...] |
| [Restrição 3]       | [...]                         | [...] |

Adicionar linhas conforme necessário.
-->

### 2.2 Análise de sensibilidade econômica das restrições

<!--
Para cada restrição relevante, responder:
- O que acontece economicamente se essa restrição for RELAXADA?
- O que acontece economicamente se ela for APERTADA?
- Há um custo de oportunidade mensurável associado a cada restrição?
-->

### 2.3 Trade-offs identificados

<!--
Demonstrar compreensão dos principais trade-offs do modelo.
Sugestão de estrutura:

**Rentabilidade vs. Inadimplência**
[Descrever a tensão e como o modelo a resolve/prioriza]

**Conversão vs. Risco**
[Descrever a tensão e como o modelo a resolve/prioriza]

**Escala vs. Precisão**
[Descrever a tensão e como o modelo a resolve/prioriza]

Acrescentar outros trade-offs identificados pelo grupo.
-->

---

## 3. Leitura Econômica das Decisões do Modelo

&ensp;Esta seção traduz os resultados numéricos do modelo em decisões econômicas. A análise parte da execução consolidada sobre 1.826.035 clientes documentada no artigo do projeto e das simulações de sensibilidade realizadas na modelagem matemática.

### 3.1 Perfil de cliente beneficiado pelo modelo

&ensp;A execução consolidada revela que o modelo concentra a oferta em um perfil muito específico. A Tabela 1 resume os indicadores agregados.

**Tabela 1: Indicadores agregados da execução consolidada**

| Métrica | Valor | Leitura econômica |
|---|---|---|
| Clientes processados | 1.826.035 | Base total elegível submetida ao pipeline |
| Clientes aprovados | 621.361 | Apenas 34,0% da base recebe limite |
| Clientes recusados | 1.204.674 | 66,0% são excluídos pelo filtro de risco/retorno |
| Taxa de aprovação | 34,0% | Seletividade elevada da política ótima |
| PD média da base total | 4,51% | Risco médio da população de entrada |
| PD média da carteira aprovada | 1,52% | Risco da carteira aprovada — redução de 66,3% |
| Limite médio aprovado | R$ 2.005,41 | Patamar típico de concessão |
| Limite mediano aprovado | R$ 1.350,00 | Concentração nos degraus iniciais |
| Soma dos limites aprovados | R$ 1.246.086.000,00 | Volume total ofertado |

&ensp;O perfil beneficiado é o de **baixo risco, alta capacidade de pagamento e alta propensão de contratação**. A Tabela 2 detalha como cada atributo se traduz em limite.

**Tabela 2: Determinantes do limite concedido**

| Atributo | Mecanismo no modelo | Consequência econômica |
|---|---|---|
| $PD_i$ calibrada | Define $\pi_i = T \cdot r \cdot u - PD_i \cdot LGD$ e o coeficiente $(PD_i - \overline{PD}^{\text{fin,ref}})$ na restrição R2 | Clientes com $PD_i < 2\%$ aumentam o orçamento de risco e são alocados primeiro |
| $p_i$ (propensão) | Pondera o retorno esperado na função objetivo: $c_i = p_i \cdot \pi_i$ | Clientes com maior probabilidade de converter recebem mais peso |
| $C_i$ (capacidade) | Limita $L_i \leq \alpha_{f(i)} \cdot C_i$ e, no pós-processamento, $L_i \leq C_i$ | Clientes com maior folga financeira podem receber limites maiores |
| $\alpha_{f(i)}$ | Multiplicador de risco: 1,5 para $PD \leq 2\%$, 0,3 para $PD > 20\%$ | Amplia o teto dos mais seguros e comprime o dos mais arriscados |

&ensp;Em termos de decisão, o modelo não distribui crédito de forma homogênea. Ele cria uma hierarquia: primeiro atende os clientes de risco muito baixo até seus tetos individuais; depois, se sobrar orçamento de risco, atende os clientes com a melhor relação retorno/risco ($c_i/(PD_i - \overline{PD}^{\text{fin,ref}})$). O restante é excluído.

#### Exclusão sistemática

&ensp;Clientes com $PD_i > \overline{PD}^{\text{fin,ref}}$ (2%) são sistematicamente sub-atendidos ou excluídos quando existem clientes de menor risco com capacidade suficiente para preencher a carteira. Simulações com perfis de risco moderado (PD entre 5% e 8%) mostram que esses clientes recebem limite zero enquanto os de PD abaixo de 2% recebem o teto de capacidade.

&ensp;Economicamente, isso significa que o modelo exclui perfis que seriam **rentáveis em termos unitários** ($\pi_i > 0$), só porque sua PD consome o *budget* de risco financeiro. A exclusão não se deve à falta de rentabilidade individual, mas à **política agregada de risco**.

### 3.2 Prioridade implícita do modelo

&ensp;A prioridade dominante é **segurança**, seguida por margem otimizada dentro do corset de risco. Volume é consequência residual. A Tabela 3 sistematiza o diagnóstico.

**Tabela 3: Diagnóstico da prioridade implícita por dimensão**

| Dimensão | O que o modelo faz | Evidência dos resultados | Interpretação econômica |
|---|---|---|---|
| **Volume** | Maximiza $\sum L_i$ apenas se isso aumentar o retorno esperado; não há meta mínima de produção | Taxa de aprovação de 34,0%; $V_{\min}$ removido na Sprint 1 | Volume não é objetivo; é resultado da escolha risco-retorno |
| **Margem** | Maximiza retorno esperado ponderado por $p_i$ | Função objetivo em $p_i \cdot \pi_i \cdot L_i$ | A margem é otimizada, mas somente entre os clientes que cabem no teto de 2% |
| **Segurança** | Impõe $\sum (PD_i - 2\%) \cdot L_i \leq 0$ e $\overline{PD}^{\text{ref}} = 8\%$ | PD média aprovada de 1,52%; PD física bem abaixo do teto | Segurança é o *binding constraint*; define o *frontier* da carteira |

&ensp;O teto financeiro de 2% é muito mais restritivo que o ponto de equilíbrio econômico. Com $T=12$, $r=1,75\%$, $u=75\%$ e $LGD=80\%$, o breakeven marginal é:

$$
PD^* = \frac{T \cdot r \cdot u}{LGD} = \frac{0,1575}{0,80} \approx 19,7\%
$$

&ensp;Clientes com PD de até ~19,7% ainda gerariam retorno esperado positivo. Mesmo assim, a restrição financeira os exclui quando há clientes abaixo de 2% competindo pelo mesmo orçamento de risco.

#### Trade-offs de decisão

| Decisão | Efeito no volume | Efeito no risco | Efeito na margem |
|---|---|---|---|
| Manter $\overline{PD}^{\text{fin,ref}} = 2\%$ | Baixo volume aprovado | Carteira muito segura | Margem maximizada dentro do universo restrito |
| Elevar $\overline{PD}^{\text{fin,ref}}$ para 4%–5% | Aprova mais clientes | Aumenta PD média e provisão | Ganho marginal de retorno, mas com mais perda esperada |

&ensp;O banco está usando o modelo para construir uma carteira de alta qualidade creditícia, mesmo que isso signifique deixar de conceder crédito a perfis moderadamente rentáveis. Se a estratégia do Pan for crescer a base de cartões, será necessário relaxar $\overline{PD}^{\text{fin,ref}}$ — o que, pelos preços-sombra do LP, pode ser quantificado em reais de retorno perdido ou ganho por ponto-base de ajuste.

### 3.3 Evidências de seleção adversa ou exclusão de perfis

&ensp;Há evidência clara de exclusão sistemática. A seleção adversa clássica não é efeito direto, mas aparece como risco indireto da concentração. A Tabela 4 resume as evidências.

**Tabela 4: Evidências de exclusão e seleção adversa**

| Evidência | Descrição | Implicação econômica |
|---|---|---|
| Exclusão de perfis rentáveis | Clientes com $PD_i > 2\%$ e $\pi_i > 0$ são excluídos quando há clientes $PD_i < 2\%$ | Perda de *market share* em segmentos moderadamente rentáveis |
| Concentração de risco | 66,3% da PD média da base é cortada; a carteira fica concentrada em superprime | Vulnerável a erros de calibração de PD e a choques sistêmicos |
| Seleção adversa comercial | Bons clientes podem não converter por ofertas pouco diferenciadas; maus clientes buscam concorrentes | Carteira segura, mas com risco de atrair apenas clientes sem melhores alternativas |
| Limiar artificial | $\overline{PD}^{\text{fin,ref}} = 2\%$ é política, não limiar econômico (~19,7%) | Exclusão não reflete inviabilidade real; é escolha de apetite ao risco |

&ensp;O mecanismo central pode ser descrito textualmente: à medida que a PD calibrada aumenta, a taxa de aprovação cai de forma contínua até se anular nas faixas mais altas. Na execução consolidada, o modelo praticamente não concede limite acima de aproximadamente 5,6% de PD calibrada. Isso confirma que a decisão não é um corte rígido em um único ponto de score, mas uma fronteira econômica: o solver deixa de alocar limite quando o ganho esperado marginal não compensa a perda associada ao default sob os parâmetros vigentes.

#### Risco de concentração

&ensp;A carteira aprovada tende a se concentrar em um nicho de clientes de muito baixo risco com alta capacidade. Isso cria vulnerabilidades:

- **Erros de calibração de PD:** se as PDs dos clientes "seguros" forem subestimadas, uma pequena deterioração nesse grupo pode contaminar toda a carteira.
- **Choques sistêmicos:** uma recessão ou choque macro pode afetar simultaneamente os bons pagadores, reduzindo a diversificação implícita.
- **Sensibilidade a parâmetros:** clientes na margem entre 18% e 20% de PD são extremamente sensíveis a variações em $LGD$, $r$ e $u$.

#### Seleção adversa

&ensp;O modelo não atrai risco pior no sentido clássico, porque filtra clientes com retorno esperado negativo, impõe teto de risco financeiro e aplica multiplicadores de alavancagem menores para clientes de alto risco.

&ensp;No entanto, há um risco de **seleção adversa comercial**: clientes de baixo risco e alta capacidade podem receber ofertas pouco diferenciadas de seus bancos principais e não converter; enquanto clientes de alto risco, excluídos, podem buscar crédito em concorrentes menos conservadores. O banco fica com uma carteira teoricamente segura, mas pode perder *market share* nos segmentos mais rentáveis do ponto de vista de volume.

#### Limitação crítica

&ensp;A exclusão de perfis rentáveis é, em parte, artificial: ela decorre da escolha de $\overline{PD}^{\text{fin,ref}} = 2\%$, um parâmetro de política, e não do limiar econômico de rentabilidade (~19,7%). Se o objetivo do banco for crescer com segurança, a discussão não deveria ser apenas técnica, mas estratégica: **qual é o nível de risco que o Pan está disposto a aceitar em troca de mais produção?**

---

## 4. Implicações Estratégicas para o Banco Pan

> *Peso: 25% da avaliação*

### 4.1 Posicionamento do modelo: conservador, agressivo ou balanceado?

<!--
Classificar e justificar o posicionamento do modelo no espectro risco-retorno.
Comparar com benchmarks do mercado de crédito ao consumidor brasileiro, se possível.
-->

### 4.2 Contexto de uso recomendado

<!--
Especificar em quais condições o modelo seria mais adequado:
- Ciclo econômico (expansão, recessão, incerteza)?
- Perfil de cliente-alvo do banco?
- Estratégia de portfólio do momento?

E em quais contextos ele seria inadequado ou perigoso.
-->

### 4.3 Riscos estratégicos da adoção

<!--
Listar e detalhar os principais riscos estratégicos:
- Risco de concentração de portfólio
- Risco regulatório (Banco Central, Basileia)
- Risco de modelo (model risk): o modelo se torna obsoleto? Quando?
- Risco operacional: dependência de dados de qualidade
- Risco reputacional: exclusão de públicos vulneráveis?
-->

### 4.4 Recomendação de implementação

<!--
Posição clara do grupo: recomendar ou não a implementação do modelo?

**Recomendação:** [Sim / Não / Sim, com ressalvas]

**Justificativa econômica:**
[Argumentar com base nos pontos levantados nas seções anteriores.
A justificativa deve ser econômica, não técnica.]

**Condições ou ressalvas:**
[Se aplicável: quais ajustes seriam necessários antes da adoção?]
-->

---

## Conclusão

<!--
Síntese das principais descobertas econômicas — não do modelo, mas das decisões que ele toma.
Destacar o principal insight estratégico do grupo sobre o modelo desenvolvido.
~2–3 parágrafos.
-->

---

## Referências

<!--
Listar referências utilizadas para embasar as interpretações econômicas
(literatura de crédito, risco, regulação bancária etc).
-->