# Interpretação Econômica do Modelo de Otimização de Limite de Crédito
---

## Introdução

&ensp; A instituição financeira parceira opera no segmento de crédito ao consumidor com uma carteira de cartões de crédito pré-aprovados cuja política de concessão, até recentemente, era definida por matrizes empíricas construídas ao longo do tempo por analistas de crédito. Esse processo, embora experiente, trata risco e retorno como dimensões sequenciais e desconectadas: primeiro filtra-se o cliente por faixas de score, depois aplica-se uma régua de limite baseada em renda declarada. O resultado é uma decisão que não é ótima por construção, ela reflete a ordem em que as regras foram aplicadas, não a combinação que maximizaria o retorno dado o risco aceito.

&ensp; O modelo desenvolvido em parceria com a instituição financeira parceira responde a esse problema formulando a concessão de limites como um problema de otimização: dado um conjunto de clientes elegíveis com perfis distintos de risco, propensão à contratação e capacidade de pagamento, o modelo determina, simultaneamente, o limite ótimo para cada cliente, maximizando o retorno esperado da carteira como um todo e respeitando tetos de inadimplência definidos pela política interna do parceiro. Não se trata de uma regra de negócio ou de um scorecard estático, é uma formulação matemática que unifica, em uma única decisão estruturada, variáveis que antes eram avaliadas separadamente, como probabilidade de default, taxa de interchange, capacidade de pagamento e apetite de risco da carteira.

&ensp; Este documento não descreve o modelo matemático nem seus aspectos computacionais. Seu objetivo é traduzir, em linguagem de negócio, o que o modelo efetivamente decide: quem recebe crédito e por quê, qual a lógica econômica por trás dessas escolhas, quais políticas da instituição financeira estão codificadas em suas restrições, e quais são as implicações estratégicas da adoção dessa abordagem para o parceiro de projeto. A análise parte dos resultados do modelo e busca responder à pergunta central de qualquer ferramenta prescritiva aplicada a crédito: o modelo toma decisões que o parceiro deveria tomar?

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

> *Peso: 25% da avaliação*

### 3.1 Perfil de cliente beneficiado pelo modelo

<!--
Com base nos resultados obtidos, responder:
- Que tipo de cliente recebe os maiores limites? Quais atributos explicam isso?
- Que tipo de cliente é sistematicamente sub-atendido ou excluído?
- Qual a lógica econômica por trás dessas escolhas?
-->

### 3.2 Prioridade implícita do modelo: volume, margem ou segurança?

<!--
Analisar se o comportamento do modelo revela uma prioridade de:
- Volume (maximizar número de clientes atendidos / total de crédito concedido)
- Margem (maximizar receita líquida por cliente)
- Segurança (minimizar perdas esperadas / inadimplência)

Justificar com evidências dos resultados.
-->

### 3.3 Evidências de seleção adversa ou exclusão de perfis

<!--
Investigar:
- O modelo exclui sistematicamente algum perfil que poderia ser rentável?
- Há risco de concentração em um nicho específico de clientes?
- Existe algum indício de seleção adversa (o modelo atraindo justamente os piores riscos)?
-->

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