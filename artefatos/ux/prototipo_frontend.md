# Protótipo do Front-End

&emsp;O projeto consiste no desenvolvimento de uma solução de otimização para definição de limites pré-aprovados de cartão de crédito. Atualmente, a concessão de limites envolve equilibrar múltiplos fatores, como potencial de rentabilidade, capacidade de pagamento e risco de inadimplência. O desafio do projeto é transformar esse processo, muitas vezes baseado em regras empíricas e análises manuais, em uma tomada de decisão sistemática orientada por pesquisa operacional e otimização matemática.

&emsp;A solução proposta tem como objetivo apoiar o time de estratégia e políticas de crédito na definição dos limites ideais para cada cliente ou grupo de clientes, respeitando restrições de risco e metas de negócio. Para isso, o sistema utilizará dados como score de crédito, probabilidade de inadimplência (`pd_produto`), capacidade de pagamento e propensão de contratação, permitindo gerar sugestões de limites mais alinhadas à rentabilidade esperada e à sustentabilidade da carteira.

&emsp;O produto busca reduzir a dependência operacional do time técnico em tarefas recorrentes de simulação, comparação de cenários e validação de resultados, oferecendo maior autonomia para que os analistas consigam configurar metas, interpretar impactos e avaliar diferentes estratégias de concessão de crédito de maneira ágil e transparente.

&emsp;Este documento tem como objetivo detalhar as necessidades funcionais da solução a partir das User Stories mapeadas para o projeto. As histórias descrevem os principais fluxos esperados pelos usuários, incluindo visualização de métricas de risco, revisão de limites sugeridos, configuração de metas de concessão e comparação entre cenários de otimização. Dessa forma, o documento serve como base para alinhar os requisitos do sistema com as expectativas do negócio e orientar o desenvolvimento do MVP proposto para o projeto.

---

## 1. Introdução

&emsp;O desenvolvimento de um protótipo de front-end representa uma etapa fundamental em projetos de tecnologia voltados à tomada de decisão, pois é o momento em que conceitos abstratos ganham forma visual e interativa. No contexto de uma solução de otimização de limites de crédito pré-aprovados, essa materialização é especialmente valiosa: permite que analistas de crédito e times de negócio validem, ainda na fase inicial, se a interface traduz corretamente a lógica do modelo e se as informações estão organizadas de forma que realmente apoiem as decisões do dia a dia.
&emsp;O protótipo também funciona como linguagem comum entre áreas técnicas e de negócio: enquanto documentos de requisitos podem gerar interpretações divergentes, uma tela navegável comunica de forma inequívoca o fluxo esperado, os dados exibidos e as ações disponíveis ao usuário. No caso deste projeto, isso significa alinhar, de forma concreta, como o analista de crédito irá configurar metas, comparar cenários e interpretar os resultados do modelo de otimização.
&emsp;Por fim, o protótipo contribui diretamente para a autonomia dos usuários finais. Ao visualizar antecipadamente painéis de configuração, comparativos de inadimplência e exportações de resultados, o analista pode opinar sobre o design antes de a solução estar construída — garantindo que o produto entregue não apenas funcione tecnicamente, mas seja genuinamente útil para quem vai operá-lo no contexto real de concessão de crédito.

## 2. User Stories Referenciadas

| ID    | User Story                                                                                                                                                                                                                                                                                | Prioridade |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| US-01 | Como analista de crédito, quero visualizar, para cada configuração de meta definida, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga validar os resultados do modelo antes de aprovar sua incorporação às políticas de crédito. | Alta       |
| US-02 | Como analista de crédito, quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a `pd_produto` em um arquivo legível, para que eu consiga validar conceitualmente os resultados sem depender do time de Data Science.                         | Alta       |
| US-03 | Como analista de crédito, quero ajustar metas de produção, metas de rentabilidade e parâmetros de alavancagem por faixa de score em um painel de configuração, para que eu consiga adaptar as regras da rodada de concessão sem alterar código.                                           | Média      |
| US-04 | Como analista de crédito, quero salvar e comparar diferentes cenários de concessão com metas distintas, para que eu consiga decidir qual estratégia oferece o melhor equilíbrio entre produção, risco e rentabilidade.                                                                    | Média      |

---

## 3. Wireframes

&emsp;Os wireframes foram elaborados com foco na experiência do analista de crédito, priorizando clareza na visualização das métricas, facilidade de configuração dos parâmetros de concessão e autonomia na análise dos cenários gerados pelo modelo.

&emsp;As telas representadas buscam traduzir as principais User Stories levantadas durante a etapa de levantamento de requisitos, contemplando funcionalidades como validação dos tetos de inadimplência da carteira otimizada, ajuste de metas de produção, exportação de resultados e comparação entre cenários de concessão. O objetivo é demonstrar como o usuário irá interagir com o sistema e como as informações serão organizadas para apoiar a tomada de decisão.

### 3.1. Fluxos Mapeados

&ensp; Com o wireframe concluído, os fluxos de usabilidade foram estruturados para refletir a jornada da analista de crédito ao utilizar a plataforma PANorama. Cada fluxo foi desenhado a partir das User Stories mapeadas, garantindo que as ações necessárias para atingir os objetivos de cada ciclo sejam intuitivas e eficientes, minimizando a necessidade de treinamento e maximizando a autonomia operacional do usuário em relação ao time de Data Science.

&ensp; A plataforma organiza a experiência em três fluxos principais e independentes, todos com ponto de entrada no Dashboard: o primeiro conduz a analista da configuração dos parâmetros até a geração do resultado otimizado; o segundo ocorre integralmente dentro da tela de resultado, onde a validação e a exportação acontecem sem navegação adicional; o terceiro cobre o ciclo de comparação entre cenários salvos, culminando em uma decisão estratégica fundamentada em evidência.


#### 3.1.1. Fluxo 1: Configurar e Executar

&ensp; Este fluxo cobre o caminho principal da plataforma e é iniciado sempre que a analista precisa rodar uma nova execução para o ciclo corrente. O objetivo é permitir que ela configure os critérios de risco e as metas de produção de forma autônoma e dispare o modelo de otimização sem depender do time de dados.

&ensp; O fluxo parte do Dashboard, avança pela configuração dos parâmetros em duas etapas sequenciais, primeiro os critérios de risco, depois as metas de produção, e culmina no processamento do modelo, que ao término avança automaticamente para o resultado.

<div align="center">
	<img src="/assets/fluxo1.png" alt="Diagrama do fluxo 1">
	<p><em>Fonte: Autoria própria, 2026.</em></p>
</div>

#### 3.1.2. Fluxo 2: Validar e Exportar 

&ensp; Este fluxo ocorre integralmente dentro da tela de resultado e não envolve navegação para nenhuma outra tela. O objetivo é permitir que a analista interprete o resultado da execução, decida se ele é utilizável e, caso seja, envie os limites sugeridos ao motor de crédito sem nenhum retrabalho manual.

&ensp; A analista verifica se a carteira otimizada respeita os tetos de risco que definiu, consulta os indicadores de produção da execução e exporta os resultados em um único clique. Caso o resultado não seja satisfatório, ela retorna ao Fluxo 1 para ajustar os parâmetros e rodar novamente.

<div align="center">
	<img src="/assets/fluxo2.png" alt="Diagrama do fluxo 2">
	<p><em>Fonte: Autoria própria, 2026.</em></p>
</div>


#### 3.1.3. Fluxo 3: Comparar Cenários

&ensp; Este fluxo cobre o ciclo de análise comparativa entre execuções salvas. O objetivo é permitir que a analista fundamente a escolha da estratégia de concessão do ciclo com base em evidência quantitativa, comparando o desempenho de diferentes configurações lado a lado sem depender de planilhas externas ou intermediação do time de dados.

&ensp; A analista acessa os cenários salvos da safra de referência, seleciona dois para comparar e visualiza as métricas de cada um dispostas de forma comparável. Com base na comparação, ela decide qual estratégia adotar para o ciclo.

<div align="center">
	<img src="/assets/fluxo3.png" alt="Diagrama do fluxo 3">
	<p><em>Fonte: Autoria própria, 2026.</em></p>
</div>


&emsp;Os três fluxos mapeados, em conjunto com as telas do wireframe, demonstram que a plataforma PANorama cobre de forma completa o ciclo operacional da analista de crédito: da configuração dos parâmetros à exportação do resultado, passando pela comparação entre estratégias de concessão. A estrutura em fluxos independentes garante que cada objetivo de negócio mapeado nas User Stories tenha um caminho claro e direto na interface, sem etapas desnecessárias ou dependências entre fluxos.


**Ferramenta utilizada:** Figma

**Link de acesso:** https://www.figma.com/design/Y4MrkkukPraulPRbLkYSXc/PANamericanos---Figma?node-id=1-7&t=9EBH0FEtIeMcASxy-1

---

## 4. Protótipo Interativo

**Ferramenta utilizada:** Figma

**Link do protótipo:**

Os fluxos de usabilidade do sistema foram estruturados em torno das quatro User Stories mapeadas, cada uma representando uma intenção distinta do analista de crédito dentro do ciclo de concessão. A lógica geral do produto segue uma sequência natural: o analista configura os parâmetros, executa o modelo, valida os resultados e, por fim, compara cenários para tomar a decisão de política. Esse encadeamento não é arbitrário — ele reflete a ordem em que as perguntas surgem na prática, e os fluxos foram desenhados para respeitar essa progressão.

**Instruções de navegação:**

> _Explique como iniciar a navegação pelo protótipo (qual é a tela inicial, se há credenciais de acesso necessárias, se há um modo de apresentação, etc.)_

---

## 6. Fluxos de Usabilidade

> _Documente cada um dos fluxos interativos implementados no protótipo. Para cada fluxo: descreva o objetivo, indique a(s) User Story(ies) correlacionada(s), apresente imagens das telas percorridas em sequência e explique as interações disponíveis em cada tela._

---

## 7. Decisões de Design

> _Explique as principais decisões de design tomadas ao longo do processo: paleta de cores, tipografia, sistema de grid, componentes reutilizáveis, etc. Justifique cada escolha com base nas necessidades do usuário ou nas User Stories mapeadas._

### 7.1 Identidade Visual

> _Descreva a paleta de cores utilizada, a tipografia e o estilo geral (minimalista, material design, etc.)._

### 7.2 Componentes e Padrões de Interface

> _Liste os principais componentes de UI utilizados (botões, modais, cards, formulários) e descreva seu comportamento padrão._

### 7.3 Responsividade

> _Informe se o protótipo foi desenvolvido para desktop, mobile ou ambos. Descreva as adaptações de layout previstas para diferentes tamanhos de tela._

---

## 8. Alinhamento com as Heurísticas de Nielsen

> _Para cada heurística abaixo, avalie brevemente se o protótipo a respeita e, se houver alguma violação identificada, descreva como pretende corrigi-la nas próximas iterações._

| Heurística                                                          | Como foi aplicada no protótipo |
| ------------------------------------------------------------------- | ------------------------------ |
| 1. Visibilidade do status do sistema                                | _Descreva_                     |
| 2. Correspondência entre o sistema e o mundo real                   | _Descreva_                     |
| 3. Controle e liberdade do usuário                                  | _Descreva_                     |
| 4. Consistência e padrões                                           | _Descreva_                     |
| 5. Prevenção de erros                                               | _Descreva_                     |
| 6. Reconhecimento em vez de memorização                             | _Descreva_                     |
| 7. Flexibilidade e eficiência de uso                                | _Descreva_                     |
| 8. Estética e design minimalista                                    | _Descreva_                     |
| 9. Ajuda ao usuário para reconhecer, diagnosticar e recuperar erros | _Descreva_                     |
| 10. Ajuda e documentação                                            | _Descreva_                     |

---

## 9. Limitações e Próximos Passos

> _Descreva o que ainda não foi implementado no protótipo atual (ex: fluxos secundários, estados de erro, versão mobile). Indique quais melhorias estão planejadas para a próxima iteração e quais feedbacks já foram coletados._

---

## 10. Referências

> _Liste as referências utilizadas: guias de design, bibliotecas de componentes, benchmarks de produtos similares, artigos de UX, etc._

- [Nome da Referência](https://link.com)
- [Nome da Referência](https://link.com)
