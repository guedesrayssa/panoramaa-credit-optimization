# Protótipo do Front-End

## 1. Introdução

O projeto consiste no desenvolvimento de uma solução de otimização para definição de limites pré-aprovados de cartão de crédito. Atualmente, a concessão de limites envolve equilibrar múltiplos fatores, como potencial de rentabilidade, capacidade de pagamento e risco de inadimplência. O desafio do projeto é transformar esse processo, muitas vezes baseado em regras empíricas e análises manuais, em uma tomada de decisão sistemática orientada por pesquisa operacional e otimização matemática.

A solução proposta tem como objetivo apoiar o time de estratégia e políticas de crédito na definição dos limites ideais para cada cliente ou grupo de clientes, respeitando restrições de risco e metas de negócio. Para isso, o sistema utilizará dados como score de crédito, probabilidade de inadimplência (`pd_produto`), capacidade de pagamento e propensão de contratação, permitindo gerar sugestões de limites mais alinhadas à rentabilidade esperada e à sustentabilidade da carteira.

O produto busca reduzir a dependência operacional do time técnico em tarefas recorrentes de simulação, comparação de cenários e validação de resultados, oferecendo maior autonomia para que os analistas consigam configurar metas, interpretar impactos e avaliar diferentes estratégias de concessão de crédito de maneira ágil e transparente.

Este documento tem como objetivo detalhar as necessidades funcionais da solução a partir das User Stories mapeadas para o projeto. As histórias descrevem os principais fluxos esperados pelos usuários, incluindo visualização de métricas de risco, revisão de limites sugeridos, configuração de metas de concessão e comparação entre cenários de otimização. Dessa forma, o documento serve como base para alinhar os requisitos do sistema com as expectativas do negócio e orientar o desenvolvimento do MVP proposto para o projeto.

---

## 2. User Stories Referenciadas

| ID    | User Story                                                                                                                                                                                                                                                                                | Prioridade |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| US-01 | Como analista de crédito, quero visualizar, para cada configuração de meta definida, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga validar os resultados do modelo antes de aprovar sua incorporação às políticas de crédito. | Alta       |
| US-02 | Como analista de crédito, quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a `pd_produto` em um arquivo legível, para que eu consiga validar conceitualmente os resultados sem depender do time de Data Science.                         | Alta       |
| US-03 | Como analista de crédito, quero ajustar metas de produção, metas de rentabilidade e parâmetros de alavancagem por faixa de score em um painel de configuração, para que eu consiga adaptar as regras da rodada de concessão sem alterar código.                                           | Média      |
| US-04 | Como analista de crédito, quero salvar e comparar diferentes cenários de concessão com metas distintas, para que eu consiga decidir qual estratégia oferece o melhor equilíbrio entre produção, risco e rentabilidade.                                                                    | Média      |

---

## 3. Jornada do Usuário

<div align="center">
    <img src="../../assets/ux-journeymap.jpg" alt="Mapa da Jornada do Usuário" style="max-width:400px;height:auto;">
</div>

---

## 4. Wireframes Iniciais

Os wireframes foram elaborados com foco na experiência do analista de crédito, priorizando clareza na visualização das métricas, facilidade de configuração dos parâmetros de concessão e autonomia na análise dos cenários gerados pelo modelo.

As telas representadas buscam traduzir as principais User Stories levantadas durante a etapa de levantamento de requisitos, contemplando funcionalidades como comparação de inadimplência entre carteiras, ajuste de metas de produção e rentabilidade, exportação de resultados e comparação entre cenários de concessão. O objetivo é demonstrar como o usuário irá interagir com o sistema e como as informações serão organizadas para apoiar a tomada de decisão.

> _Apresente os rascunhos/wireframes de baixa fidelidade produzidos antes do protótipo final. Para cada tela ou conjunto de telas, inclua: (1) a imagem do wireframe, (2) o nome da tela, e (3) uma breve descrição das decisões de layout tomadas. Use a sintaxe `![Nome da tela](caminho/imagem.png)` para inserir imagens._

### 4.1 [Nome da Tela / Grupo de Telas]

![Wireframe – Nome da Tela](./assets/wireframe_01.png)

> _Descreva o que está sendo representado neste wireframe: quais elementos de interface estão presentes, qual a hierarquia visual planejada e quais interações já foram consideradas._

### 4.2 [Nome da Tela / Grupo de Telas]

![Wireframe – Nome da Tela](./assets/wireframe_02.png)

> _Idem acima._

---

## 5. Protótipo Interativo

> _Informe o link de acesso ao protótipo interativo (Figma, Marvel, InVision, etc.) e forneça instruções básicas de navegação para quem for avaliar._

**Ferramenta utilizada:** Figma _(ou outra)_

**Link do protótipo:** [Clique aqui para acessar o protótipo](https://www.figma.com/...)

**Instruções de navegação:**

> _Explique como iniciar a navegação pelo protótipo (qual é a tela inicial, se há credenciais de acesso necessárias, se há um modo de apresentação, etc.)_

---

## 6. Fluxos de Usabilidade

> _Documente cada um dos fluxos interativos implementados no protótipo. Para cada fluxo: descreva o objetivo, indique a(s) User Story(ies) correlacionada(s), apresente imagens das telas percorridas em sequência e explique as interações disponíveis em cada tela._

---

### Fluxo 1 – [Nome do Fluxo]

**User Story correlacionada:** US-XX – _[breve descrição]_

**Objetivo do fluxo:** _Descreva o que o usuário consegue realizar ao completar este fluxo._

**Sequência de telas:**

#### Tela 1.1 – [Nome da Tela]

![Tela 1.1](./assets/fluxo1_tela1.png)

> _Descreva o que o usuário vê nesta tela, quais ações estão disponíveis e o que acontece ao interagir com cada elemento principal._

#### Tela 1.2 – [Nome da Tela]

![Tela 1.2](./assets/fluxo1_tela2.png)

> _Idem acima. Continue adicionando sub-seções conforme o número de telas do fluxo._

---

### Fluxo 2 – [Nome do Fluxo]

**User Story correlacionada:** US-XX – _[breve descrição]_

**Objetivo do fluxo:** _Descreva o que o usuário consegue realizar ao completar este fluxo._

**Sequência de telas:**

#### Tela 2.1 – [Nome da Tela]

![Tela 2.1](./assets/fluxo2_tela1.png)

> _Descrição da tela._

#### Tela 2.2 – [Nome da Tela]

![Tela 2.2](./assets/fluxo2_tela2.png)

> _Descrição da tela._

---

### Fluxo 3 – [Nome do Fluxo]

**User Story correlacionada:** US-XX – _[breve descrição]_

**Objetivo do fluxo:** _Descreva o que o usuário consegue realizar ao completar este fluxo._

**Sequência de telas:**

#### Tela 3.1 – [Nome da Tela]

![Tela 3.1](./assets/fluxo3_tela1.png)

> _Descrição da tela._

#### Tela 3.2 – [Nome da Tela]

![Tela 3.2](./assets/fluxo3_tela2.png)

> _Descrição da tela._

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
