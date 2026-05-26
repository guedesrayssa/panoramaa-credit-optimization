# Otimização Linear para Definição de Limites Pré-Aprovados de Cartão de Crédito
> Sugestão: "Otimização Linear para Definição de Limites Pré-Aprovados de Cartão de Crédito: Uma Abordagem de Pesquisa Operacional Aplicada ao Setor Bancário"

**Autores:** Breno Farias Gomes Da Silva, Lorenzo Ferrari Aggio, Pedro Jorge Alves Soares, Pedro Siqueira de Souza, Rafael Josué, Raiane Araujo Brandão, Rayssa Guedes França e Yuri Lessa Boczar

---

## Resumo (SPRINT 4)

>
> Quando chegar a vez: escrever entre 150 e 250 palavras cobrindo (1) o problema abordado, (2) a metodologia adotada, (3) os principais resultados obtidos e (4) a conclusão central. Sem citações. Sem subseções. Um único parágrafo denso.

---

## 1. Introdução
> **O que fazer:**
> - Abrir contextualizando o problema de concessão de crédito no setor bancário brasileiro — volume de inadimplência, crescimento do endividamento das famílias, pressão por eficiência nas decisões de crédito. Usar dados públicos recentes (ex: Banco Central, FEBRABAN, IBGE) para justificar a relevância.
> - Apresentar o problema central do trabalho: a definição de limites pré-aprovados de cartão de crédito é atualmente feita por heurísticas e matrizes empíricas, o que gera decisões subjetivas, não escaláveis e difíceis de auditar.
> - Apresentar o objetivo do trabalho: desenvolver e implementar um modelo de otimização linear que maximize o retorno esperado da carteira de crédito sujeito a restrições de risco, capacidade de pagamento e política de concessão.
> - Justificar o objetivo com base nas limitações do processo atual descritas no TAPI (sem citar o nome da empresa parceira): mencionar a necessidade de transformar uma decisão empírica em um processo científico, sistemático e integrável a motores de crédito.
> - Fechar com um parágrafo descrevendo a estrutura do artigo ("Este trabalho está organizado da seguinte forma: ...").
>

---

## 2. Trabalhos Relacionados
> **O que fazer:**
> - Abrir com um parágrafo descrevendo o protocolo de revisão sistemática utilizado (PRISMA): bases consultadas, queries aplicadas, critérios de inclusão e exclusão, e quantos trabalhos foram selecionados ao final.
> - Para cada trabalho selecionado (mínimo 3), escrever um parágrafo descritivo em citação indireta (ABNT) cobrindo: objetivo do estudo, metodologia, principais resultados, pontos positivos e limitações frente ao problema deste projeto.
> - Inserir a tabela comparativa de benchmark com colunas: Referência, Problema Abordado, Método/Algoritmo, Tipo de Dado, Restrições Modeladas, Resultado Principal, Limitação Principal. A última linha deve posicionar o presente trabalho.
> - Fechar com um parágrafo de posicionamento: como este trabalho avança ou se diferencia em relação ao estado da arte levantado.
>
> **Tamanho esperado:** 5 a 8 parágrafos + tabela.


&ensp; A definição otimizada de limites de crédito por meio de programação matemática é um problema com tradição na literatura internacional e nacional, embora a aplicação específica a cartões pré-aprovados de varejo bancário no Brasil ainda apresente espaços relevantes para contribuição. 

&ensp; Esta seção apresenta o resultado da revisão sistemática conduzida para identificar trabalhos correlatos, descrever suas abordagens e posicionar o presente trabalho em relação ao estado da arte.

### 2.1. Metodologia da Revisão
&ensp; A revisão foi conduzida seguindo o protocolo PRISMA, com pergunta de pesquisa estruturada no formato PICO adaptado: o problema investigado é a otimização de limites de crédito em carteiras de varejo bancário; a intervenção considerada é a programação linear ou outras técnicas de otimização prescritiva; e o contexto compreende instituições financeiras, gestão de risco de crédito e concessão de cartão.

#### 2.1.1. Bases Bibliográficas Consultadas

&ensp; A busca foi realizada nas seguintes bases, selecionadas por sua cobertura complementar entre trabalhos internacionais e produção científica nacional em pesquisa operacional aplicada às finanças:

- Google Scholar: agregador genérico, utilizado para identificar literatura cinzenta relevante e citações cruzadas;
- ScienceDirect: bases indexadas com cobertura ampla em pesquisa operacional aplicada a finanças;
- SciELO Brasil: base nacional de periódicos científicos brasileiros, consultada para identificar a produção em pesquisa operacional aplicada ao crédito no contexto nacional;
- arXiv: repositório de preprints, consultado para identificar produção recente ainda não publicada em revistas;

#### 2.1.2. Queries Realizadas
&ensp; Foram executadas oito queries de busca, sendo cinco em inglês e três em português, de modo a equilibrar a cobertura entre a literatura internacional consolidada e a produção brasileira. As palavras-chave foram derivadas dos eixos do PICO e refinadas iterativamente até estabilizar o conjunto de termos que retornava resultados aderentes ao escopo:
| # | Query | 
|-------|--------|
|1 | linear programming credit limit optimization bank | 
|2 | prescriptive analytics credit card limit assignment | 
|3 | portfolio optimization credit risk default probability | 
|4 | operations research credit scoring limit allocation | 
|5 | expected loss optimization retail credit portfolio | 
|6 | otimização limite de crédito programação linear | 
|7 | pesquisa operacional concessão crédito cartão | 
|8 | modelo otimização risco de crédito carteira | 

#### 2.1.3. Critérios de Inclusão e Exclusão

&ensp; Após a triagem inicial por título e resumo, dez trabalhos foram considerados elegíveis para avaliação detalhada. Desses, cinco foram selecionados para inclusão na revisão final, com base em três critérios cumulativos aplicados a cada candidato:

- **Critério 1:** Foram priorizados trabalhos que tratam de otimização prescritiva aplicada a decisões de crédito de varejo, com decisão modelada no nível do cliente ou de segmento próximo. Foram descartados trabalhos focados em logística bancária, mercado de capitais (debêntures, bonds, derivativos de crédito), risco sistêmico de carteiras institucionais e modelos puramente preditivos sem componente prescritivo.
- **Critério 2:** Foram descartados trabalhos cujas hipóteses centrais se mostraram incompatíveis com a realidade do problema do parceiro, em especial modelos restritos a clientes transactor puro e trabalhos baseados em simulação agregada sem decisão individual
- **Critério 3:** Buscou-se compor um conjunto final que cobrisse diferentes tradições metodológicas (programação linear inteira, otimização não convexa, aprendizado por reforço) e que contemplasse tanto a literatura internacional contemporânea quanto a produção nacional brasileira em pesquisa operacional aplicada ao crédito.

**Recorte Temporal**
&ensp; Priorizaram-se trabalhos publicados entre 2019 e 2025, recorte temporal comum em revisões sistemáticas da área. Foram admitidas exceções para trabalhos anteriores quando estes constituíam referências metodológicas fundamentais e não foram identificados estudos mais recentes de qualidade equivalente capazes de substituí-los. Esse critério foi aplicado a três dos cinco trabalhos selecionados: So e Thomas (2011), Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009).

#### 2.1.4 Fluxo PRISMA
&ensp; O fluxo de seleção resultante é apresentado na tabela abaixo:

```mermaid
flowchart TD
    A[Artigos elegíveis para inclusão<br/>n = 10] --> B{Avaliação detalhada<br/>via leitura completa}
    B -->|Incluídos| C[Artigos incluídos na revisão final<br/>n = 5]
    B -->|Excluídos| D[Excluídos após leitura completa<br/>n = 5]

    style A fill:#1A2D4F,color:#fff,stroke:#1A2D4F
    style B fill:#fff,stroke:#1A2D4F,color:#1A2D4F
    style C fill:#FF6B35,color:#fff,stroke:#FF6B35
    style D fill:#e0e0e0,color:#333,stroke:#999

```
### 2.2. Trabalhos Selecionados

&ensp; A seguir, cada trabalho selecionado é descrito quanto ao seu objetivo, metodologia, principais resultados e limitações frente ao escopo deste projeto.

#### 2.2.1. Ajuste de Limites por Aprendizado por Reforço
&ensp; Alfonso-Sánchez et al. (2024) tratam o ajuste de limites de cartão de crédito como um problema de otimização com dois objetivos, que são maximizar a receita e reduzir a perda esperada por inadimplência. Os autores aplicam Aprendizado por Reforço treinado sobre dados de um grande aplicativo financeiro da América Latina, em que o modelo escolhe entre manter ou aumentar o limite de cada cliente. Um diferencial relevante do trabalho é que o modelo incorpora o comportamento de crédito rotativo do cliente, fator frequentemente ausente em estudos anteriores. Os resultados indicam que a política aprendida supera estratégias estáticas tradicionais em termos de lucro esperado simulado.

- **Pontos positivos:** O trabalho captura a resposta do cliente ao longo do tempo, incorpora o uso do crédito rotativo e foi publicado em um periódico de alto impacto na área de pesquisa operacional, conferindo solidez metodológica à abordagem.
- **Pontos negativos:** O modelo tem baixa explicabilidade, o que dificulta a auditoria dos critérios de decisão, requisito fundamental em ambientes bancários regulados. As ações são binárias (manter ou aumentar), sem definição de um valor contínuo de limite. O desempenho também depende fortemente da qualidade do simulador utilizado no treinamento.

#### 2.2.2. Efeito Combinado de Limite e Taxa de Juros na Rentabilidade
&ensp; So e Thomas (2011) desenvolvem um modelo para analisar o impacto simultâneo de duas variáveis de decisão,o limite do cartão e a taxa de juros, sobre a rentabilidade da operação. Para isso, utilizam um Processo de Decisão Markoviano que acompanha a evolução do comportamento do cliente ao longo do tempo, incorporando a probabilidade de cancelamento, o uso do crédito rotativo e a utilização do limite. O resultado central do trabalho é demonstrar que tratar essas decisões de forma integrada gera mais retorno do que otimizá-las separadamente, como é feito nas abordagens tradicionais baseadas apenas em score de crédito.

- **Pontos positivos:** O artigo estabelece o conceito de receita líquida de perda esperada como função do limite atribuído, base conceitual adotada pela maioria dos estudos seguintes e pelo presente trabalho. O estudo também evidencia que a decisão sobre o limite não pode ser dissociada da política de precificação.
- **Pontos negativos:** A estimação das probabilidades de transição exige um volume elevado de dados históricos, tornando o modelo custoso de calibrar e manter atualizado. Além disso, a formulação não incorpora restrições operacionais rígidas, como limites mínimos e máximos por segmento, nem propensão do cliente a aceitar a oferta inicial. Por ser um trabalho mais antigo, sua inclusão foi uma exceção justificada por sua importância para a metodologia adotada.

#### 2.2.3. Precificação de Empréstimos Baseada em Risco de Carteira
&ensp; Sun et al. (2020) propõem um modelo de otimização para a precificação de empréstimos pessoais que considera, simultaneamente, a probabilidade de aceitação da oferta pelo cliente, a probabilidade de inadimplência, a perda dado o calote e o impacto marginal de cada novo contrato sobre o risco total da carteira. A formulação resultante é não convexa, mas os autores apresentam aproximações que viabilizam sua resolução computacional. A conclusão central é que ignorar o efeito de um novo contrato sobre o restante da carteira, prática comum em modelos mais simples, compromete o equilíbrio entre risco e retorno da operação.

- **Pontos positivos:** O trabalho introduz a probabilidade de aceitação do cliente como variável do modelo de otimização, conceito análogo ao de propensão à contratação utilizado no presente projeto. A incorporação do risco marginal de carteira representa um avanço em relação a modelos que tratam cada cliente de forma independente.
- **Pontos negativos:** O modelo é voltado a empréstimos pessoais, cuja receita principal provém dos juros, enquanto o presente trabalho trata de cartões de crédito, em que a receita central é a taxa de intercâmbio. Essa diferença estrutural impede a aplicação direta do modelo. A complexidade computacional da formulação não convexa também limita a escalabilidade para carteiras de grande volume.

#### 2.2.4. Combinação de Modelo Preditivo e Prescritivo no Contexto Brasileiro
&ensp; Publicado na Revista Pesquisa Operacional, Scarpel e Milioni (2002) propõem uma arquitetura que integra um modelo de regressão logística (Logit), para estimar a probabilidade de insolvência de empresas, com um modelo de programação linear inteira, para definir a política ótima de concessão de crédito. O objetivo é minimizar os custos de dois tipos de erro: negar crédito a um bom pagador e conceder crédito a um mau pagador. O estudo demonstra que a combinação dos dois modelos supera o desempenho de cada um aplicado isoladamente.

- **Pontos positivos:** O trabalho é referência pioneira no Brasil para a arquitetura de modelo preditivo associado a modelo prescritivo, que é a mesma base metodológica adotada no presente projeto. Sua publicação em periódico nacional indexado valida a viabilidade dessa abordagem no contexto acadêmico e de negócios brasileiro.
- **Pontos negativos:** O estudo trata de uma decisão binária de aprovação ou reprovação de crédito para pessoas jurídicas, não da definição de um valor contínuo de limite para pessoas físicas. A formulação também não incorpora propensão à contratação, receita de intercâmbio nem a distinção entre inadimplência física e financeira, que são elementos centrais do problema deste trabalho. Por ser um trabalho anterior ao recorte temporal definido, sua inclusão foi uma exceção justificada.

#### 2.2.5. Risco de Crédito e Decisão de Concessão sob Informação Assimétrica
&ensp; Brito, Assaf Neto e Corrar (2009), também publicado na Revista Pesquisa Operacional, desenvolvem um modelo de risco de crédito para empresas brasileiras estruturado em duas etapas. Na primeira, análise discriminante e regressão logística são utilizadas para demonstrar que variáveis de estrutura de capital da empresa têm poder preditivo sobre o risco de inadimplência. Na segunda, um modelo de programação linear inteira define a política ótima de concessão, equilibrando custos de oportunidade e de inadimplência sob uma política de juros determinada.

- **Pontos positivos:** O trabalho avança em relação a Scarpel e Milioni (2002) ao incorporar explicitamente o problema de informação assimétrica entre credor e tomador, cenário realista em qualquer operação de crédito. Ao validar a arquitetura preditivo-prescritiva com dados do mercado brasileiro, o estudo reforça a aplicabilidade dessa abordagem ao contexto nacional.
- **Pontos negativos:** Assim como o trabalho anterior, o modelo trata de uma decisão binária de concessão para pessoas jurídicas, não da definição de um valor contínuo de limite para pessoas físicas. A formulação não contempla propensão à contratação, receita de intercâmbio nem a restrição dual de inadimplência física e financeira, que são elementos essenciais do presente projeto. Sua inclusão foi uma exceção justificada por seu papel como base metodológica para a pesquisa nacional na área.


### 2.3. Tabela Comparativa de Benchmark

&ensp; A tabela a seguir consolida a comparação entre os cinco trabalhos selecionados e o projeto, evidenciando as dimensões em que cada abordagem se diferencia e onde se posiciona a contribuição deste trabalho.

| Referência | Problema Abordado | Método / Algoritmo | Restrições Modeladas | Resultado Principal | Limitação Frente ao projeto |
|---|---|---|---|---|---|
| Alfonso-Sánchez et al. (2024) | Ajuste (manter / aumentar) de limite de cartão de crédito | Aprendizado por reforço *offline* sobre simulador de negócio | Restrição implícita via função de recompensa adversarial (receita versus provisão) | Política aprendida supera estratégias estáticas *baseline* em lucro esperado simulado | Baixa explicabilidade; ações binárias (sem valor contínuo); auditabilidade limitada |
| So e Thomas (2011) | Limite e taxa em cartão de crédito | Processo de Decisão Markoviano sobre *behaviour score* | Dinâmica de score; *attrition* e *revolving* como transições | Abordagem integrada (limite e preço) supera *scoring* isolado em rentabilidade | Sem *bounds* operacionais; sem restrições duais de inadimplência; sem propensão à oferta inicial |
| Sun et al. (2020) | Precificação de empréstimos pessoais baseada em risco | Otimização não convexa com contribuições marginais a VaR / CVaR | Aceitação do cliente, PD, LGD, risco marginal de carteira | *Pricing* integrado melhora fronteira risco-retorno em relação ao *pricing* tradicional | Foco em empréstimo (juros), não em cartão com *interchange*; não convexidade |
| Scarpel e Milioni (2002) | Concessão de crédito a empresas | Logit somado a programação linear inteira | Política de juros; equilíbrio entre custos de oportunidade e de inadimplência | Combinação Logit + PLI elimina limitações dos modelos isolados | Decisão binária para pessoa jurídica; sem valor contínuo de limite; sem propensão |
| Brito, Assaf Neto e Corrar (2009) | Decisão de crédito a empresas em ambiente de informação assimétrica | Análise discriminante + Logit + PLI | Política de juros; custos de oportunidade versus inadimplência | Estrutura de capital sinaliza risco; PLI fornece corte ótimo | Decisão binária PJ; sem limite contínuo; sem propensão; sem dupla restrição de inadimplência |
| **Presente trabalho (2026)** | **Definição de limites pré-aprovados de cartão de crédito em carteira de varejo (PF)** | **Programação linear inteira mista; maximização de retorno esperado (interchange líquido de perda esperada)** | **Inadimplência física; inadimplência financeira ponderada; elegibilidade dura; *bounds* operacionais; acoplamento oferta-limite** | **A apurar após execução do modelo sobre as bases do parceiro** | ***u* e *LGD* fixos; ausência de heterogeneidade comportamental; horizonte estático** |


### 2.4. Posicionamento do Presente Trabalho
&ensp; A revisão sistemática evidencia que, embora o problema de otimização de limites de crédito conte com tradição metodológica consolidada, nenhum dos cinco trabalhos selecionados combina simultaneamente as quatro características que estruturam o presente projeto: maximização de receita de interchange líquida de perda esperada como função objetivo; ponderação por propensão à contratação dos clientes elegíveis; restrição dual de inadimplência (física e financeira) sobre a carteira ofertada; e acoplamento binário-contínuo entre a decisão de ofertar e a decisão do valor do limite.

&ensp; Os trabalhos brasileiros de Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009) consolidam a arquitetura "modelo preditivo somado a modelo prescritivo" no contexto nacional, mas restringem-se a decisões binárias para pessoa jurídica. So e Thomas (2011) introduzem a estrutura conceitual de receita líquida de perda como função do limite, mas adotam formulação dinâmica via Processo de Decisão Markoviano em vez de programação matemática determinística. Sun et al. (2020) integram aceitação do cliente e risco marginal de carteira, mas tratam de empréstimos com receita de juros, não de cartões com receita de interchange. Alfonso-Sánchez et al. (2024) representam a fronteira metodológica atual, mas o uso de aprendizado por reforço sacrifica a explicabilidade exigida em ambientes bancários regulados, justamente o atributo que motiva a escolha por programação linear determinística no presente trabalho.

&ensp; A contribuição deste projeto, portanto, situa-se na combinação inédita dessas quatro características em uma formulação linear, determinística e auditável, aplicada à realidade brasileira de carteira de cartão de crédito de varejo em parceria com instituição financeira.

---

## 3. Materiais e Métodos
> **O que fazer:**
> - Descrever a base de dados utilizada: origem (instituição financeira parceira, anonimizada), safras disponíveis (M1, M2, M3), campos relevantes (pd_produto, capacidade_pagamento, score_interno, flag_filtros, score_propensao_contrato etc.) e o que cada um representa na modelagem. Não expor dados sigilosos — descrever em nível conceitual.
> - Apresentar a formulação matemática do problema:
>   - Definição dos índices, parâmetros e variáveis de decisão.
>   - Função objetivo: maximização da rentabilidade esperada líquida de perda (interchange menos expected loss, ponderado pela propensão de conversão).
>   - Restrições: elegibilidade (R1), limite mínimo (R2), inadimplência física (R3), inadimplência financeira (R4), domínio e acoplamento (R5).
> - Descrever os parâmetros de negócio adotados: taxa de interchange (1,75%), taxa de utilização (75%), LGD (0,60), limite mínimo (R$200), limite máximo (R$25.000).
> - Descrever a abordagem de implementação: linguagem Python, biblioteca de otimização utilizada (ex: PuLP, scipy.optimize, OR-Tools), estrutura do código e como os resultados são entregues.
> - Mencionar as simplificações adotadas para manter a linearidade do modelo e justificá-las brevemente.
>
> **Tamanho esperado:** 5 a 8 parágrafos + equações numeradas.

---

## 4. Resultados (SPRINT 4)
>
> Quando chegar a vez: apresentar os resultados da execução do modelo sobre a base real. Incluir: distribuição dos limites sugeridos, comparação entre inadimplência física e financeira da carteira otimizada versus carteira atual, rentabilidade agregada esperada, volume aprovado e análise de sensibilidade dos parâmetros principais. Usar tabelas e gráficos onde aplicável.

---

## 5. Análise e Discussão (SPRINT 4)
>
> Quando chegar a vez: interpretar os resultados à luz do problema de negócio. Discutir o impacto das restrições ativas na solução ótima, comparar o desempenho do modelo com o benchmark da política atual, identificar limitações do modelo (LGD fixo, u fixo, ausência de não-linearidades) e propor direções futuras de evolução.

---

## 6. Conclusão (SPRINT 4)
>
> Quando chegar a vez: retomar o objetivo do trabalho, sintetizar os principais achados, afirmar em que medida o objetivo foi atingido e indicar os próximos passos ou limitações que merecem investigação futura. Sem introduzir informações novas. Entre 1 e 3 parágrafos.

---

## Referências Bibliográficas
ALFONSO-SÁNCHEZ, S.; SOLANO, J.; CORREA-BAHNSEN, A.; SENDOVA, K. P.; BRAVO, C. Optimizing credit limit adjustments under adversarial goals using reinforcement learning. European Journal of Operational Research, Amsterdam, v. 315, n. 2, p. 802–817, 2024. DOI: 10.1016/j.ejor.2023.12.025.

BRITO, G. A. S.; ASSAF NETO, A.; CORRAR, L. J. Modelo de risco e decisão de crédito baseado em estrutura de capital com informação assimétrica. Pesquisa Operacional, Rio de Janeiro, v. 29, n. 1, p. 139–160, 2009.

GEHRLEIN, W. V.; WAGNER, B. J. A two-stage least cost credit scoring model. Annals of Operations Research, v. 74, p. 159–171, 1997.

SCARPEL, R. A.; MILIONI, A. Z. Utilização conjunta de modelagem econométrica e otimização em decisões de concessão de crédito. Pesquisa Operacional, Rio de Janeiro, v. 22, n. 1, p. 61–72, 2002.

SO, M. K. C.; THOMAS, L. C. Modeling the combined effects of credit limit management and pricing actions on profitability of credit card operations. Journal of the Operational Research Society, London, v. 62, n. 12, p. 1965–1976, 2011.

SUN, Z.; YAO, J.; WANG, X.; ÇIÇEK, M. Risk-based loan pricing: portfolio optimization approach with marginal risk contribution. Computers & Operations Research, Oxford, v. 117, p. 104888, 2020.