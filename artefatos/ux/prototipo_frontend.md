# Protótipo do Front-End

&emsp;O projeto consiste no desenvolvimento de uma solução de otimização para definição de limites pré-aprovados de cartão de crédito. Atualmente, a concessão de limites envolve equilibrar múltiplos fatores, como potencial de rentabilidade, capacidade de pagamento e risco de inadimplência. O desafio do projeto é transformar esse processo, muitas vezes baseado em regras empíricas e análises manuais, em uma tomada de decisão sistemática orientada por pesquisa operacional e otimização matemática.

&emsp;A solução proposta tem como objetivo apoiar o time de estratégia e políticas de crédito na definição dos limites ideais para cada cliente ou grupo de clientes, respeitando restrições de risco e metas de negócio. Para isso, o sistema utilizará dados como score de crédito, probabilidade de inadimplência (`pd_produto`), capacidade de pagamento e propensão de contratação, permitindo gerar sugestões de limites mais alinhadas à rentabilidade esperada e à sustentabilidade da carteira.

&emsp;O produto busca reduzir a dependência operacional do time técnico em tarefas recorrentes de simulação, comparação de cenários e validação de resultados, oferecendo maior autonomia para que os analistas consigam configurar metas, interpretar impactos e avaliar diferentes estratégias de concessão de crédito de maneira ágil e transparente.

&emsp;Este documento tem como objetivo detalhar as necessidades funcionais da solução a partir das User Stories mapeadas para o projeto. As histórias descrevem os principais fluxos esperados pelos usuários, incluindo visualização de métricas de risco, revisão de limites sugeridos, configuração de metas de concessão e comparação entre cenários de otimização. Dessa forma, o documento serve como base para alinhar os requisitos do sistema com as expectativas do negócio e orientar o desenvolvimento do MVP proposto para o projeto.

---

## 1. Introdução

&emsp;O desenvolvimento de um protótipo de front-end representa uma etapa fundamental em projetos de tecnologia voltados à tomada de decisão, pois é o momento em que conceitos abstratos ganham forma visual e interativa. No contexto de uma solução de otimização de limites de crédito pré-aprovados, essa materialização é especialmente valiosa: permite que analistas de crédito e times de negócio validem, ainda na fase inicial, se a interface traduz corretamente a lógica do modelo e se as informações estão organizadas de forma que realmente apoiem as decisões do dia a dia.


## 2. User Stories Referenciadas

| ID    | User Story                                                                                                                                                                                                                                                                                | Prioridade |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| US-01 | Como analista de crédito, quero visualizar, para cada configuração de meta definida, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga validar os resultados do modelo antes de aprovar sua incorporação às políticas de crédito. | Alta       |
| US-02 | Como analista de crédito, quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a `pd_produto` em um arquivo legível, para que eu consiga validar conceitualmente os resultados sem depender do time de Data Science.                         | Alta       |
| US-03 | Como analista de crédito, quero ajustar metas de produção, metas de rentabilidade e parâmetros de alavancagem por faixa de score em um painel de configuração, para que eu consiga adaptar as regras da rodada de concessão sem alterar código.                                           | Média      |
| US-04 | Como analista de crédito, quero salvar e comparar diferentes cenários de concessão com metas distintas, para que eu consiga decidir qual estratégia oferece o melhor equilíbrio entre produção, risco e rentabilidade.                                                                    | Média      |
| US-05 | Como cientista de dados, quero que parâmetros críticos do modelo (ex: capacidade de pagamento, interchange, limites) sejam configuráveis na interface, para que o time de políticas consiga ajustá-los de forma autônoma.                                                                 | Média      |
| US-06 | Como cientista de dados, quero que o time de políticas simule diferentes combinações de metas e compare cenários, para que análises de trade-off entre produção e risco deixem de depender de requisições ao time de dados.                                                             | Média      |
| US-07 | Como cientista de dados, quero que o modelo de otimização possa rodar sob demanda e obter resultados de forma ágil, para que o time de políticas consiga testar diferentes configurações na mesma sessão de trabalho.                                                                     | Alta       |

---

## 3. Wireframes

<div align="center">
    <img src="../../assets/wireframe.png" alt="Wireframes Iniciais" style="max-width:400px;height:auto;">
</div>
<div align="center">
    <br>
    <sub>Figura 1: Wireframes Iniciais. Fonte: Autoria própria (2026).</sub>
</div>
<br>

&emsp;Os wireframes foram elaborados com foco na experiência do analista de crédito, priorizando clareza na visualização das métricas, facilidade de configuração dos parâmetros de concessão e autonomia na análise dos cenários gerados pelo modelo. A evolução de baixa para alta fidelidade materializa o planejamento das telas.

<div align="center">
    <img src="../../assets/wireframe2.png" alt="Evolução dos Wireframes" style="max-width:400px;height:auto;">
</div>
<div align="center">
    <br>
    <sub>Figura 2: Evolução dos Wireframes. Fonte: Autoria própria (2026).</sub>
</div>
<br>

&emsp;As telas representadas buscam traduzir as principais User Stories levantadas durante a etapa de levantamento de requisitos, contemplando funcionalidades como validação dos tetos de inadimplência da carteira otimizada, ajuste de metas de produção, exportação de resultados e comparação entre cenários de concessão. O objetivo é demonstrar como o usuário irá interagir com o sistema e como as informações serão organizadas para apoiar a tomada de decisão.

### 3.1 Fluxos Mapeados

&ensp; Com o wireframe concluído, os fluxos de usabilidade foram estruturados para refletir a jornada da analista de crédito ao utilizar a plataforma PANorama. Cada fluxo foi desenhado a partir das User Stories mapeadas, garantindo que as ações necessárias para atingir os objetivos de cada ciclo sejam intuitivas e eficientes, minimizando a necessidade de treinamento e maximizando a autonomia operacional do usuário em relação ao time de Data Science.

&ensp; A plataforma organiza a experiência em três fluxos principais e independentes, todos com ponto de entrada no Dashboard: o primeiro conduz a analista da configuração dos parâmetros até a geração do resultado otimizado; o segundo ocorre integralmente dentro da tela de resultado, onde a validação e a exportação acontecem sem navegação adicional; o terceiro cobre o ciclo de comparação entre cenários salvos, culminando em uma decisão estratégica fundamentada em evidência. Ao fim do estudo inicial do Wireframe e após a aula sobre experimentações de visualizações, foi adicionado um novo fluxo no prototipo final.

#### 3.1.1 Fluxo 1: Configurar e Executar

&ensp; Este fluxo cobre o caminho principal da plataforma e é iniciado sempre que a analista precisa rodar uma nova execução para o ciclo corrente. O objetivo é permitir que ela configure os critérios de risco e as metas de produção de forma autônoma e dispare o modelo de otimização sem depender do time de dados.

&ensp; O fluxo parte do Dashboard, avança pela configuração dos parâmetros em duas etapas sequenciais, primeiro os critérios de risco, depois as metas de produção, e culmina no processamento do modelo, que ao término avança automaticamente para o resultado.

<div align="center">
    <img src="../../assets/fluxo1.png" alt="Diagrama do fluxo 1" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 3: Diagrama do fluxo 1. Fonte: Autoria própria (2026).</sub>
</div>

#### 3.1.2 Fluxo 2: Validar e Exportar 

&ensp; Este fluxo ocorre integralmente dentro da tela de resultado e não envolve navegação para nenhuma outra tela. O objetivo é permitir que a analista interprete o resultado da execução, decida se ele é utilizável e, caso seja, envie os limites sugeridos ao motor de crédito sem nenhum retrabalho manual.

&ensp; A analista verifica se a carteira otimizada respeita os tetos de risco que definiu, consulta os indicadores de produção da execução e exporta os resultados em um único clique. Caso o resultado não seja satisfatório, ela retorna ao Fluxo 1 para ajustar os parâmetros e rodar novamente.

<div align="center">
    <img src="../../assets/fluxo2.png" alt="Diagrama do fluxo 2" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 4: Diagrama do fluxo 2. Fonte: Autoria própria (2026).</sub>
</div>

#### 3.1.3 Fluxo 3: Comparar Cenários

&ensp; Este fluxo cobre o ciclo de análise comparativa entre execuções salvas. O objetivo é permitir que a analista fundamente a escolha da estratégia de concessão do ciclo com base em evidência quantitativa, comparando o desempenho de diferentes configurações lado a lado sem depender de planilhas externas ou intermediação do time de dados.

&ensp; A analista acessa os cenários salvos da safra de referência, seleciona dois para comparar e visualiza as métricas de cada um dispostas de forma comparável. Com base na comparação, ela decide qual estratégia adotar para o ciclo.

<div align="center">
    <img src="../../assets/fluxo3.png" alt="Diagrama do fluxo 3" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 5: Diagrama do fluxo 3. Fonte: Autoria própria (2026).</sub>
</div>

&emsp;Os três fluxos mapeados, em conjunto com as telas do wireframe, demonstram que a plataforma PANorama cobre de forma completa o ciclo operacional da analista de crédito: da configuração dos parâmetros à exportação do resultado, passando pela comparação entre estratégias de concessão. A estrutura em fluxos independentes garante que cada objetivo de negócio mapeado nas User Stories tenha um caminho claro e direto na interface, sem etapas desnecessárias ou dependências entre fluxos.


---

## 4. Protótipo Interativo

<div align="center">
    <img src="../../assets/Thumbnail.png" alt="Miniatura do Protótipo" style="max-width:400px;height:auto;">
</div>

**Ferramenta utilizada:** Figma e Figjam

**Link do protótipo:** [Clique aqui para acessar o protótipo](https://www.figma.com/design/Y4MrkkukPraulPRbLkYSXc/PANamericanos---Figma?node-id=0-1&t=aa02BksrUAM5iqwd-1)

&emsp;Os fluxos de usabilidade do sistema foram estruturados em torno das User Stories mapeadas, cada uma representando uma intenção distinta do analista de crédito dentro do ciclo de concessão. A lógica geral do produto segue uma sequência natural: o analista configura os parâmetros, executa o modelo, valida os resultados e, por fim, compara cenários para tomar a decisão de política. Esse encadeamento não é arbitrário, ele reflete a ordem em que as perguntas surgem na prática, e os fluxos foram desenhados para respeitar essa progressão.

**Instruções de navegação:**

- Inicie sua navegação pela tela do dashboard
- Use a navbar para navegar entre as telas ou interaja com os botões internos.
- Algumas telas possuem animações automáticas, aguarde para ver todos os detalhes.
- A tela de ajustar parametros que possui sliders é iterativa, interaja com os sliders para ver a modificação.

---

## 5. Fluxos de Usabilidade

&emsp;Os fluxos de usabilidade do sistema foram estruturados em torno das User Stories mapeadas no artefato de entendimento de UX. Eles representam as intenções e necessidades tanto da analista de crédito (Persona Principal) quanto do cientista de dados (Persona Auxiliar). A lógica foi dividida em quatro fluxos principais para cobrir toda a jornada de tomada de decisão.

### 5.1 Fluxo 1: Configurar e Executar

**User Stories correlacionadas:**
- **US03**: Ajustar metas de produção e parâmetros de alavancagem em um painel sem alterar código.
- **US07**: Rodar o modelo sob demanda e com respostas rápidas para testar configurações de forma autônoma.

**Objetivo do fluxo:**
Permitir que a analista inicie uma nova execução a partir do Dashboard, definindo de forma clara e sequencial os limites de risco aceitáveis (como teto de inadimplência) e, em seguida, as metas de produção esperadas (mínimo de clientes e volume financeiro).

<div align="center">
    <img src="../../assets/F1.png" alt="Fluxo 1 - Configurar e Executar" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 6: Fluxo de configuração e execução. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A partir do clique em "Ver Execução" no Dashboard, o usuário é direcionado para os painéis de configuração. As etapas foram quebradas em telas limpas para reduzir a carga cognitiva, garantindo que os parâmetros de risco sejam pensados separadamente das metas de produção, refletindo diretamente as necessidades de autonomia apontadas na US03.

### 5.2 Fluxo 2: Processar, Validar e Exportar

**User Stories correlacionadas:**
- **US01**: Visualizar a inadimplência e validar os resultados do modelo antes de acatar.
- **US02**: Receber os limites sugeridos e métricas (token, rentabilidade, PD) em formato legível como CSV/Excel.

**Objetivo do fluxo:**
Exibir o status do modelo enquanto os cálculos ocorrem e, após o término, apresentar os resultados consolidados da carteira otimizada, permitindo ao analista decidir se aprova e exporta os dados ou se descarta a rodada.

<div align="center">
    <img src="../../assets/F2.png" alt="Fluxo 2 - Processar, Validar e Exportar" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 7: Fluxo de processamento e tela de resultados. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A primeira tela retorna um feedback para  o usuário mostrando o progresso (US07), já indicando uma heuristica de Nielsen, que será abordado posteriormente. Na tela seguinte, as métricas-chave de aprovação e rentabilidade são exibidas com grande destaque visual. Caso os tetos tenham sido respeitados, a analista recebe o reforço visual (check verde) e tem imediato acesso aos botões de exportação (US02) ou salvamento como cenário. A tela está prototipada com o carregamento pensado para transmitir a experiência do usuário de "rodar" o modelo.

### 5.3 Fluxo 3: Comparar Cenários

**User Stories correlacionadas:**
- **US04**: Salvar e comparar simultaneamente ao menos dois cenários de concessão com metas distintas.
- **US06**: Simular de forma autônoma diferentes combinações e comparar a rentabilidade para análises de trade-off.

**Objetivo do fluxo:**
Fornecer à analista uma tabela comparativa direta e em tempo real de dois cenários previamente processados e salvos, para embasar qual carteira atende melhor às diretrizes estratégicas.

<div align="center">
    <img src="../../assets/F3.png" alt="Fluxo 3 - Comparar Cenários" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 8: Fluxo de comparação de cenários salvos. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A analista marca os cenários que deseja colocar em evidência, e um modal exibe as métricas de ambos lado a lado, com highlights (estrelas azuis) indicando quem teve a melhor performance por linha. O sistema também exibe uma conclusão automática rápida ("A escolha depende do apetite de risco..."), ajudando na tomada de decisão sem exigir cálculos manuais fora do sistema.

### 5.4 Fluxo 4: Ajustes no Algoritmo

**User Stories correlacionadas:**
- **US05**: Configurar fora do código os parâmetros críticos do modelo (PD, propensão, capacidade, interchange) para desonerar o time de Data Science.

**Objetivo do fluxo:**
Oferecer uma interface de parâmetros avançados para a calibragem fina da balança de decisão do modelo matemático de crédito.

<div align="center">
    <img src="../../assets/F4.png" alt="Fluxo 4 - Ajustes no Algoritmo" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 9: Fluxo de configurações avançadas do algoritmo. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A partir da tela de Metas de Produção (ou via sidebar), o usuário pode acessar os "parâmetros avançados". Esse fluxo é um facilitador para o cientista de dados e para a equipe de estratégias (Persona Secundária e Principal), transferindo o ajuste da LGD, taxa de interchange e propensão de contratação para uma interface visual. O modelo responde refletindo o impacto dessas variáveis na balança entre Retorno e Perda. Os sliders estão prototipados de forma interativa.

---

## 6. Decisões de Design

&emsp;As decisões de design do **PANORAMA** foram orientadas por dois eixos centrais: aderência ao ecossistema visual do Banco Pan, utilizando como referência o [Design System oficial da instituição](https://designsystem.bancopan.com.br/), e foco na experiência do analista de crédito, garantindo que a interface comunique dados complexos de forma clara e profissional.

&emsp;O Design System do Banco Pan é estruturado em torno de, **fundamentos** e **componentes**, regido por princípios de *simplicidade*, *confiança*, *acolhimento* e *modernidade*. 

### 6.1 Identidade Visual e Paleta de Cores

<div align="center">
    <img src="../../assets/Paleta.png" alt="Paleta de cores do PANORAMA" style="max-width:400px;height:auto;">
    <br>
    <sub>Figura 10: Paleta de cores utilizada no PANORAMA. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A paleta foi derivada diretamente das cores institucionais do Banco Pan, respeitando as diretrizes de equilíbrio entre *branding* e interface definidas no Design System:

- **`#00133D` (Primary Dark):** utilizado na sidebar, cabeçalhos e fundos de navegação. Transmite seriedade e confiança, atributos essenciais em um produto financeiro.
- **`#5CCFEE` (Accent Cyan):** aplicado nos botões de ação primária, barras de progresso, indicadores de status e elementos interativos. Traz modernidade e energia à interface sem comprometer a legibilidade.
- **`#FFFFFF` (Surface White):** fundo das áreas de conteúdo, cards de métricas, modais e formulários. Garante respiro visual e destaca os dados numéricos que o analista precisa consultar rapidamente.

&emsp;Essas tres cores segue mos princípios do Design System do Pan de manter **simplicidade**, limitando a paleta a poucas cores funcionais, e **confiança**, utilizando tons sóbrios combinados com acentos vibrantes para hierarquizar informações. As variações de tonalidade criam uma hierarquia visual que guia o olhar do usuário naturalmente dos KPIs do dashboard para as ações disponíveis.

### 6.2 Componentes e Padrões de Interface

<div align="center">
    <img src="../../assets/Components.png" alt="Biblioteca de componentes do PANORAMA" style="max-width:500px;height:auto;">
    <br>
    <sub>Figura 11: Biblioteca de componentes reutilizáveis do PANORAMA. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A biblioteca foi construída com foco em reutilização e consistência, seguindo a filosofia do Design System do Banco Pan. Os principais componentes incluem:

- **Gráficos de barras (Retorno × Perda)**: Exibem comparações com animações progressivas para entrada de dados em tempo real (US-01).
- **Barra de progresso e Checklist**: Comunicam visualmente e passo a passo a evolução do solver, utilizando transições suaves e mudanças de cor para reforçar feedback (Heurística #1, US-07).
- **Slider de parâmetros**: Permite o ajuste fino de tetos e multiplicadores, contando com micro-interações de escala ao hover e tooltips dinâmicos (US-03, US-05).
- **Cards com ilustração e Sidebar**: Elementos de navegação que utilizam elevação progressiva e highlights para guiar as ações principais do usuário de forma intuitiva.
- **Botões CTA**: Padrão de fundo cyan com texto branco, com transição de sombra ao hover para maior percepção de interatividade.

&emsp;Todas as micro-animações foram inspiradas no princípio de **encantamento** do Banco Pan, garantindo não apenas apelo estético, mas também propósito funcional claro na orientação do analista.

### 6.3 Tipografia e Estilo Visual

&emsp;A interface adota um estilo clean e profissional, com tipografia sem serifa para garantir legibilidade em dashboards com dados numéricos. Os pesos tipográficos seguem uma hierarquia clara:

- **Bold**: títulos de página e valores de KPIs (ex: "47.832", "R$ 3.420")
- **Semi-bold**: subtítulos e labels de cards
- **Regular**: textos descritivos e labels de formulários
- **Light**: textos secundários e metadados (datas, status)

&emsp;Essa escolha está alinhada com as diretrizes de **modernidade** do Design System do Pan, que recomenda o equilíbrio entre estética e funcionalidade para interfaces que priorizam a leitura de dados.

---

## 7. Alinhamento com as Heurísticas de Nielsen

| Heurística                                                          | Como foi aplicada no protótipo |
| ------------------------------------------------------------------- | ------------------------------ |
| **1. Visibilidade do status do sistema**                            | Barra de progresso clara e checklist ("Processando...") informam o analista sobre o andamento da execução do modelo (Fluxo 2). Há indicadores de etapa ativa na configuração (Fluxo 1). |
| **2. Correspondência com o mundo real**                             | Uso de vocabulário de negócios familiar aos analistas do Banco Pan ("PD", "LGD", "Taxa de Interchange", "Retorno x Perda", "Safra M3"). |
| **3. Controle e liberdade do usuário**                              | Presença contínua de botões "Voltar" (ex: na tela de Metas de Produção). Capacidade de rodar o modelo sob demanda e cancelar/descartar cenários insatisfatórios (Fluxo 2). Além de Cancelar ações enquanto estão em andamento. |
| **4. Consistência e padrões**                                       | Aplicação rigorosa dos tokens de cor, tipografia e espaçamento do Design System do Banco Pan em todas as telas, criando previsibilidade visual (ex: botões de ação sempre em Cyan). |
| **5. Prevenção de erros**                                           | Uso de *sliders* com limites mínimos e máximos predefinidos para parâmetros críticos, impedindo a inserção de valores matematicamente inválidos antes de executar o modelo (Fluxos 1 e 4). |
| **6. Reconhecimento em vez de memorização**                         | A comparação de cenários (Fluxo 3) exibe as métricas de duas safras/execuções lado a lado em uma única tela, poupando a memória de curto prazo do usuário. |
| **7. Flexibilidade e eficiência de uso**                            | Funcionalidades avançadas (Ajustes no Algoritmo / Balança de Decisão) ficam ocultas sob o menu de "Parâmetros avançados" (Fluxo 4), mantendo o fluxo principal simples para novatos e ágil para experts. |
| **8. Estética e design minimalista**                                | Layout limpo focando em dados primários e gráficos essenciais, validado pelos testes preditivos do *Attention Insight* que mostraram foco adequado da visão sem poluição de informações. |
| **9. Ajuda ao usuário para recuperar erros**                        | A tela de resultados aponta visualmente (via indicadores de cor e status) se as restrições de teto de risco foram ou não respeitadas, indicando claramente quando a execução precisa ser reajustada. |
| **10. Ajuda e documentação**                                        | *Tooltips* interativos acompanham os *sliders* de configuração (Fluxos 1 e 4) e representações visuais na "Balança de Decisão" ajudam a documentar instantaneamente como as variáveis afetam o modelo. |

---

## 8. Limitações e Próximos Passos

&emsp;Neste primeiro momento, o protótipo focou na estruturação dos fluxos principais, garantindo que as User Stories prioritárias pudessem ser validadas conceitualmente. No entanto, o projeto possui as seguintes limitações e evoluções planejadas para a próxima iteração:

### 8.1 Implementação de Microinterações com p5.js
&emsp;Para a próxima sprint, planejamos enriquecer a experiência do usuário por meio da biblioteca **p5.js**. O objetivo é implementar componentes visuais dinâmicos e animações gráficas mais ricas que ajudem a comunicar a complexidade dos algoritmos matemáticos de otimização de crédito. 

### 8.2 Estudo de Atenção Visual (Attention Insight)
&emsp;Como parte do processo de refinamento contínuo, as telas iniciais foram submetidas a uma análise preditiva utilizando a plataforma **Attention Insight**. Este site utiliza modelos de Inteligência Artificial baseados em dados massivos de rastreamento ocular (*eye-tracking*) para simular a visão humana. O modelo calcula e gera instantaneamente "mapas de calor" preditivos, indicando onde a atenção do usuário se concentrará nos primeiros segundos de contato com a interface.

&emsp;Os testes retornaram uma média de nota (Clarity Score) entre **55 e 57** para as telas da plataforma, indicando um nível de clareza visual médio/bom (dentro do intervalo ideal de legibilidade e sem saturação de informações). Os mapas confirmaram que a hierarquia de cores e a tipografia estão direcionando os olhos do analista corretamente para os KPIs mais críticos e para os botões primários de ação, conforme planejado nas Decisões de Design.

<br>

<p align="center">
    <img src="../../assets/A1.jpg" alt="Heatmap do Dashboard" width="30%">
    <img src="../../assets/A2.jpg" alt="Heatmap de Execução" width="30%">
    <img src="../../assets/A3.jpg" alt="Heatmap de Resultados" width="30%">
</p>
<div align="center">
    <br>
    <sub>Figura 12: Análises de calor preditivas das interfaces. Fonte: Attention Insight (2026).</sub>
</div>

<br>

&emsp;Para as próximas etapas, essas métricas servirão de base para aprimoramentos. Com a adoção das simulações do p5.js e com os refinamentos de contraste sugeridos pela plataforma, o objetivo é elevar a nota média de clareza para a casa dos 65+, garantindo assim uma absorção imediata da estratégia de crédito por parte da usuária final.

---

## 9. Referências

- [Análise de atenção visual - Attention Insight cenários](https://app.attentioninsight.com/single-analysis/share/DnXZ47b5K1lYDxkw16Nv)
- [Análise de atenção visual - Attention Insight execução](https://app.attentioninsight.com/single-analysis/share/R13edglxVk7dmJQmMPzv)
- [Design System Banco Pan](https://designsystem.bancopan.com.br/)

---

## 10. Atualizações da Interface

### Tabela Completa de Resultados (Modal)
* **Descrição**: Adicionado um modal de visualização contendo uma tabela interativa demonstrativa com 30 clientes da carteira e suas respectivas informações detalhadas (ID, Nome do Cliente, Renda Mensal, Score, Limite Atual, Limite Sugerido e Status).
* **Objetivo**: Auxiliar a equipe de políticas de crédito a realizar validações individuais pontuais sobre os resultados sugeridos pelo solver linear antes de exportá-los para produção.

### Painel de Visualização do Algoritmo (Balança de Decisão)
* **Descrição**: Adicionado um simulador interativo sob a aba "Visualização" onde os analistas podem mover sliders de PD, Propensão, Capacidade, Interchange e LGD.
* **Objetivo**: Fornecer um meio visual em tempo real (gráfico de barras dinâmico de Retorno e Perda) para entender a sensibilidade do algoritmo e o impacto das regras de negócio no Retorno Unitário esperado (Pi Unitário).

---

## 11. Melhorias com Base em Feedback de Usabilidade

Com base nos testes de usabilidade e feedbacks coletados, implementamos os seguintes refinamentos detalhados para aumentar a clareza analítica do protótipo:
- **Resultados e Dados Parciais**: Acréscimo de modais com tabelas e dados parciais das simulações, permitindo que a analista audite clientes individualmente. O modal exibe colunas detalhadas como ID, Nome Completo, Renda Mensal (BRL), Score de Crédito, Limite Atual (BRL), Limite Sugerido (BRL) e o Status.
- **Detalhamento de Cenários**: Possibilidade de abrir um modal com os dados de modelagem específicos de cada cenário clicando em "Ver detalhes do cenário". Este modal traz a fundo os parâmetros de entrada (interchange, LGD, safra), as restrições (tetos de inadimplência física e financeira) e o resumo de métricas gerais da carteira simulada.
- **Clareza nos Ajustes do Algoritmo**:
  - Conversão das barras do gráfico de vertical para horizontal para facilitação do contraste de tamanho.
  - Inclusão das unidades de medida em cada parâmetro (%, R$).
  - Inclusão do contêiner explicativo "Contexto de Uso" sobre a aplicação da Balança de Decisão.




