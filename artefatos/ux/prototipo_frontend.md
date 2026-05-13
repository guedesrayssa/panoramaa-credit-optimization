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

<div align="center">
    <img src="../../assets/wireframe.png" alt="Wireframes Iniciais" style="max-width:400px;height:auto;">
</div>

&emsp;Os wireframes foram elaborados com foco na experiência do analista de crédito, priorizando clareza na visualização das métricas, facilidade de configuração dos parâmetros de concessão e autonomia na análise dos cenários gerados pelo modelo.

&emsp;As telas representadas buscam traduzir as principais User Stories levantadas durante a etapa de levantamento de requisitos, contemplando funcionalidades como validação dos tetos de inadimplência da carteira otimizada, ajuste de metas de produção, exportação de resultados e comparação entre cenários de concessão. O objetivo é demonstrar como o usuário irá interagir com o sistema e como as informações serão organizadas para apoiar a tomada de decisão.

---

## 4. Protótipo Interativo

<div align="center">
    <img src="../../assets/thumbnail.png" alt="Miniatura do Protótipo" style="max-width:400px;height:auto;">
</div>

**Ferramenta utilizada:** Figma

**Link do protótipo:** [Clique aqui para acessar o protótipo](https://www.figma.com/design/Y4MrkkukPraulPRbLkYSXc/PANamericanos---Figma?node-id=0-1&t=aa02BksrUAM5iqwd-1)

&emsp;Os fluxos de usabilidade do sistema foram estruturados em torno das User Stories mapeadas, cada uma representando uma intenção distinta do analista de crédito dentro do ciclo de concessão. A lógica geral do produto segue uma sequência natural: o analista configura os parâmetros, executa o modelo, valida os resultados e, por fim, compara cenários para tomar a decisão de política. Esse encadeamento não é arbitrário — ele reflete a ordem em que as perguntas surgem na prática, e os fluxos foram desenhados para respeitar essa progressão.

**Instruções de navegação:**

- Inicie sua navegação pela tela do dashboard
- Use a navbar para navegar entre as telas ou interaja com os botões internos.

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
    <sub>Figura 3: Fluxo de configuração e execução. Fonte: Elaboração própria (2026).</sub>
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
    <sub>Figura 4: Fluxo de processamento e tela de resultados. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A primeira tela tranquiliza o usuário mostrando o progresso (US07). Na tela seguinte, as métricas-chave de aprovação e rentabilidade são exibidas com grande destaque visual. Caso os tetos tenham sido respeitados, a analista recebe o reforço visual (check verde) e tem imediato acesso aos botões de exportação (US02) ou salvamento como cenário.

### 5.3 Fluxo 3: Comparar Cenários

**User Stories correlacionadas:**
- **US04**: Salvar e comparar simultaneamente ao menos dois cenários de concessão com metas distintas.
- **US06**: Simular de forma autônoma diferentes combinações e comparar a rentabilidade para análises de trade-off.

**Objetivo do fluxo:**
Fornecer à analista uma tabela comparativa direta e em tempo real de dois cenários previamente processados e salvos, para embasar qual carteira atende melhor às diretrizes estratégicas.

<div align="center">
    <img src="../../assets/F3.png" alt="Fluxo 3 - Comparar Cenários" style="max-width:800px;height:auto;">
    <br>
    <sub>Figura 5: Fluxo de comparação de cenários salvos. Fonte: Elaboração própria (2026).</sub>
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
    <sub>Figura 6: Fluxo de configurações avançadas do algoritmo. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A partir da tela de Metas de Produção (ou via sidebar), o usuário pode acessar os "parâmetros avançados". Esse fluxo é um facilitador para o cientista de dados e para a equipe de estratégias (Persona Secundária e Principal), transferindo o ajuste da LGD, taxa de interchange e propensão de contratação para uma interface visual. O modelo responde refletindo o impacto dessas variáveis na balança entre Retorno e Perda.

---

## 6. Decisões de Design

&emsp;As decisões de design do **PANORAMA Credit Optimizer** foram orientadas por dois eixos centrais: aderência ao ecossistema visual do Banco Pan, utilizando como referência o [Design System oficial da instituição](https://designsystem.bancopan.com.br/), e foco na experiência do analista de crédito, garantindo que a interface comunique dados complexos de forma clara e profissional.

&emsp;O Design System do Banco Pan é estruturado em torno de **tokens**, **fundamentos** e **componentes**, regido por princípios de *simplicidade*, *confiança*, *acolhimento*, *modernidade* e *encantamento*. Esses pilares nortearam cada decisão descrita a seguir, desde a escolha cromática até o comportamento animado dos elementos interativos.

### 6.1 Identidade Visual e Paleta de Cores

<div align="center">
    <img src="../../assets/Paleta.png" alt="Paleta de cores do PANORAMA" style="max-width:400px;height:auto;">
    <br>
    <sub>Figura 7: Paleta de cores utilizada no PANORAMA. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A paleta foi derivada diretamente das cores institucionais do Banco Pan, respeitando as diretrizes de equilíbrio entre *branding* e interface definidas no Design System:

- **`#00133D` (Primary Dark):** utilizado na sidebar, cabeçalhos e fundos de navegação. Transmite seriedade e confiança, atributos essenciais em um produto financeiro.
- **`#5CCFEE` (Accent Cyan):** aplicado nos botões de ação primária, barras de progresso, indicadores de status e elementos interativos. Traz modernidade e energia à interface sem comprometer a legibilidade.
- **`#FFFFFF` (Surface White):** fundo das áreas de conteúdo, cards de métricas, modais e formulários. Garante respiro visual e destaca os dados numéricos que o analista precisa consultar rapidamente.

&emsp;Essa tríade cromática segue os princípios do Design System do Pan de manter **simplicidade**, limitando a paleta a poucas cores funcionais, e **confiança**, utilizando tons sóbrios combinados com acentos vibrantes para hierarquizar informações. As variações de tonalidade criam uma hierarquia visual que guia o olhar do usuário naturalmente dos KPIs do dashboard para as ações disponíveis.

### 6.2 Componentes e Padrões de Interface

<div align="center">
    <img src="../../assets/Components.png" alt="Biblioteca de componentes do PANORAMA" style="max-width:500px;height:auto;">
    <br>
    <sub>Figura 8: Biblioteca de componentes reutilizáveis do PANORAMA. Fonte: Elaboração própria (2026).</sub>
</div>

<br>

&emsp;A biblioteca de componentes foi construída com foco na reutilização e na consistência, seguindo a mesma filosofia modular do Design System do Banco Pan. A imagem acima apresenta os principais blocos de construção da interface.

&emsp;Os **gráficos de barras horizontais** (Retorno × Perda) exibem a comparação entre retorno esperado e perda estimada da carteira, usando as cores cyan e azul escuro para diferenciação imediata. Esses gráficos são animados: as barras preenchem progressivamente com easing ao carregar os dados, simulando a entrada dos valores em tempo real (relacionados à US-01).

&emsp;A **barra de progresso segmentada** representa a evolução das etapas de processamento do modelo de otimização. Cada segmento preenche sequencialmente com transição suave, e os ícones de check são animados ao concluir cada etapa, reforçando o feedback visual para o analista durante a execução (US-07).

&emsp;O **slider de parâmetros** permite o ajuste fino de valores numéricos como tetos de crédito e multiplicadores por faixa de score. O thumb apresenta micro-interação de escala ao hover, e o tooltip de valor acompanha o movimento com animação suave (US-03, US-05).

&emsp;A **checklist de status** utiliza estados visuais de pendente (círculo cinza) e concluído (check verde), com animação de pop-in e mudança de cor ao finalizar cada etapa. Esse componente aparece no modal de processamento para comunicar o progresso do solver ao usuário (US-07).

&emsp;Os **cards de ação com ilustração** incluem título, descrição e botão CTA, além de uma ilustração 3D representativa da funcionalidade. São utilizados no dashboard para acesso rápido aos fluxos principais e possuem efeito de elevação progressivo ao hover (US-03, US-04).

&emsp;A **sidebar de navegação** é um painel lateral fixo com fundo escuro, logotipo do PANORAMA, links de navegação com ícones e avatar do usuário na base. Os itens de menu possuem highlight animado ao hover e indicador lateral cyan na página ativa.

&emsp;Os **botões CTA** utilizam fundo cyan, cantos arredondados e texto branco, com transição de cor e sombra ao hover e feedback de escala ao clique.

&emsp;Todas as micro-animações descritas acima foram inspiradas no princípio de **encantamento** do Design System do Banco Pan, que preconiza "atenção a interações suaves e fluidas". Cada animação foi projetada com propósito funcional: as barras de progresso e checklists comunicam o estado do sistema (Heurística de Nielsen #1), enquanto os efeitos de hover nos cards e botões reforçam a percepção de interatividade dos elementos.

### 6.3 Tipografia e Estilo Visual

&emsp;A interface adota um estilo clean e profissional, com tipografia sem serifa para garantir legibilidade em dashboards com dados numéricos. Os pesos tipográficos seguem uma hierarquia clara:

- **Bold**: títulos de página e valores de KPIs (ex: "47.832", "R$ 3.420")
- **Semi-bold**: subtítulos e labels de cards
- **Regular**: textos descritivos e labels de formulários
- **Light**: textos secundários e metadados (datas, status)

&emsp;Essa escolha está alinhada com as diretrizes de **modernidade** do Design System do Pan, que recomenda o equilíbrio entre estética e funcionalidade para interfaces que priorizam a leitura de dados.

---

## 7. Alinhamento com as Heurísticas de Nielsen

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

## 8. Limitações e Próximos Passos

> _Descreva o que ainda não foi implementado no protótipo atual (ex: fluxos secundários, estados de erro, versão mobile). Indique quais melhorias estão planejadas para a próxima iteração e quais feedbacks já foram coletados._

---

## 9. Referências

> _Liste as referências utilizadas: guias de design, bibliotecas de componentes, benchmarks de produtos similares, artigos de UX, etc._

- [Design System Banco Pan](https://designsystem.bancopan.com.br/)
