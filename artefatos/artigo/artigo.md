# Otimização Linear para Definição de Limites Pré-Aprovados de Cartão de Crédito

**Autores:** Breno Silva, Lorenzo Ferrari Aggio, Pedro Jorge Alves Soares, Pedro Siqueira de Souza, Rafael Josué, Raiane Araujo Brandão, Rayssa Guedes França e Yuri Lessa Boczar

---

## Resumo (SPRINT 4)

> Quando chegar a vez: escrever entre 150 e 250 palavras cobrindo (1) o problema abordado, (2) a metodologia adotada, (3) os principais resultados obtidos e (4) a conclusão central. Sem citações. Sem subseções. Um único parágrafo denso.

---

## 1. Introdução

&ensp;&ensp;A concessão de crédito representa uma das atividades centrais das instituições financeiras, e a definição do limite pré-aprovado de cartão de crédito é uma decisão de elevada complexidade técnica e impacto estratégico. Trata-se de um problema em que a instituição deve, para cada cliente, determinar um valor de crédito que equilibre simultaneamente dois objetivos conflitantes: maximizar o retorno financeiro esperado e controlar o risco de inadimplência. Um limite excessivamente baixo reduz a atratividade do produto e a rentabilidade potencial; um limite excessivamente alto expõe a carteira a perdas por inadimplência, comprometendo a saúde financeira da organização.

&ensp;&ensp;A relevância desse problema se intensifica no contexto do crédito massificado para pessoas físicas, segmento em que a heterogeneidade do perfil dos clientes — em termos de renda, histórico de crédito e capacidade de pagamento — exige soluções individualizadas e escaláveis. A prática empírica tradicional de definição de limites, baseada em regras heurísticas ou critérios pouco formalizados, mostra-se insuficiente diante da complexidade e do volume das decisões envolvidas. A incorporação de técnicas de pesquisa operacional e otimização matemática surge, portanto, como um caminho natural para transformar esse processo em uma decisão sistemática, replicável e alinhada a metas quantitativas de negócio.

&ensp;&ensp;Do ponto de vista técnico, o problema se enquadra na área de otimização combinatória e programação linear. A definição do limite de crédito para cada cliente pode ser modelada como um problema de otimização com função objetivo de maximização do retorno esperado ajustado ao risco, sujeito a um conjunto de restrições que refletem tanto políticas internas de crédito quanto limitações regulatórias e de capacidade de pagamento dos clientes. Entre as restrições relevantes estão o controle da inadimplência física e financeira da carteira, a alavancagem máxima permitida em relação à capacidade de pagamento, metas de produção e a discretização dos limites ofertados em valores padronizados.

&ensp;&ensp;O objetivo deste trabalho é desenvolver e implementar um modelo de otimização linear capaz de apoiar a definição individualizada de limites pré-aprovados de cartão de crédito, maximizando o retorno esperado da carteira e respeitando restrições de risco e política de crédito. A justificativa para tal abordagem reside na necessidade identificada no contexto operacional do problema: a instituição financeira em questão conta com scores de crédito e variáveis de perfil de cliente previamente modelados, o que viabiliza a construção direta da função objetivo e das restrições sem necessidade de ajuste de modelos preditivos. Adicionalmente, a solução desenvolvida deve ser compatível com integração a motores internos de decisão de crédito, demandando que o modelo seja implementado em linguagem de programação amplamente adotada no ambiente de ciência de dados.

&ensp;&ensp;A contribuição esperada é dupla: sob a perspectiva acadêmica, o trabalho ilustra a aplicação concreta de programação linear em um problema real de finanças, explorando a formulação matemática de restrições econômicas complexas; sob a perspectiva prática, a solução visa a substituir uma decisão até então empírica por um processo científico e auditável, com potencial de ampliar o acesso responsável ao crédito e reduzir o risco de superendividamento dos clientes atendidos.

---

## 2. Trabalhos Relacionados

> **O que fazer:**
>
> - Abrir com um parágrafo descrevendo o protocolo de revisão sistemática utilizado (PRISMA): bases consultadas, queries aplicadas, critérios de inclusão e exclusão, e quantos trabalhos foram selecionados ao final.
> - Para cada trabalho selecionado (mínimo 3), escrever um parágrafo descritivo em citação indireta (ABNT) cobrindo: objetivo do estudo, metodologia, principais resultados, pontos positivos e limitações frente ao problema deste projeto.
> - Inserir a tabela comparativa de benchmark com colunas: Referência, Problema Abordado, Método/Algoritmo, Tipo de Dado, Restrições Modeladas, Resultado Principal, Limitação Principal. A última linha deve posicionar o presente trabalho.
> - Fechar com um parágrafo de posicionamento: como este trabalho avança ou se diferencia em relação ao estado da arte levantado.
>
> **Tamanho esperado:** 5 a 8 parágrafos + tabela.

---

## 3. Materiais e Métodos

> **O que fazer:**
>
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

> Quando chegar a vez: apresentar os resultados da execução do modelo sobre a base real. Incluir: distribuição dos limites sugeridos, comparação entre inadimplência física e financeira da carteira otimizada versus carteira atual, rentabilidade agregada esperada, volume aprovado e análise de sensibilidade dos parâmetros principais. Usar tabelas e gráficos onde aplicável.

---

## 5. Análise e Discussão (SPRINT 4)

> Quando chegar a vez: interpretar os resultados à luz do problema de negócio. Discutir o impacto das restrições ativas na solução ótima, comparar o desempenho do modelo com o benchmark da política atual, identificar limitações do modelo (LGD fixo, u fixo, ausência de não-linearidades) e propor direções futuras de evolução.

---

## 6. Conclusão (SPRINT 4)

> Quando chegar a vez: retomar o objetivo do trabalho, sintetizar os principais achados, afirmar em que medida o objetivo foi atingido e indicar os próximos passos ou limitações que merecem investigação futura. Sem introduzir informações novas. Entre 1 e 3 parágrafos.

---

## Referências Bibliográficas

> **O que fazer:**
>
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
