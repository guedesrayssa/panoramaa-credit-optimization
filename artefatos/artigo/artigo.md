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
| # | Query | Idioma |
|-------|--------|-------------------|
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
- **Critério 3:** Buscamos compor um conjunto final que cobrisse diferentes tradições metodológicas (programação linear inteira, otimização não convexa, aprendizado por reforço) e que contemplasse tanto a literatura internacional contemporânea quanto a produção nacional brasileira em pesquisa operacional aplicada ao crédito.

**Recorte Temporal**
&ensp; Para a nossa revisão, demos preferência a trabalhos publicados entre 2019 e 2025, um período comum para este tipo de estudo. No entanto, abrimos exceções para alguns trabalhos mais antigos que são considerados fundamentais para a metodologia do nosso projeto. Essa exceção só foi aplicada quando o trabalho era uma referência essencial e não encontramos nenhum artigo mais recente que o substituísse com a mesma qualidade. Isso aconteceu em três dos cinco trabalhos que selecionamos, são eles: So e Thomas (2011), Scarpel e Milioni (2002) e Brito, Assaf Neto e Corrar (2009).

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
> **O que fazer:**
> - Listar todas as referências citadas ao longo do artigo em ordem alfabética pelo sobrenome do primeiro autor, formatadas em ABNT NBR 6023:2018.
> - Priorizar fontes dos últimos 5 anos (2021–2026). Para referências clássicas fora desse intervalo (ex: Hillier & Lieberman, Bertsimas & Tsitsiklis, Basel II), incluir justificativa explícita no corpo do texto — ex: "obra de referência consolidada na área de programação linear" ou "norma regulatória ainda em vigor".
> - Todas as referências listadas aqui devem ter pelo menos uma chamada no texto do artigo. Referências órfãs devem ser removidas antes da entrega.
> - Fontes aceitas: artigos científicos de conferências ou revistas indexadas (IEEE, ACM, Elsevier, Springer, SBPO etc.), livros técnicos reconhecidos, normas regulatórias. Evitar blogs, relatórios sem autoria e fontes não rastreáveis.
>
> **Formato ABNT — exemplos de estrutura:**
>
> SOBRENOME, Nome. **Título do livro em negrito**. Edição. Cidade: Editora, Ano.
>
> SOBRENOME, Nome; SOBRENOME2, Nome2. Título do artigo. **Nome do Periódico**, v. X, n. Y, p. Z–W, Ano.