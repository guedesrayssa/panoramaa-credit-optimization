# Entendimento da Experiência do Usuário

&emsp;[Escreva aqui uma visão geral do entendimento da experiência do usuário no contexto do projeto.]

## Sumário

1. [Introdução](#1-introdução)
2. [Persona 1](#2-persona-1)

	2.1. [User Stories da Persona 1](#21-user-stories-da-persona-1)

	2.2. [Mapa da Jornada da Persona 1](#22-mapa-da-jornada-da-persona-1)

3. [Persona 2](#3-persona-2)

	3.1. [User Stories da Persona 2](#31-user-stories-da-persona-2)

	3.2. [Mapa da Jornada da Persona 2](#32-mapa-da-jornada-da-persona-2)

4. [Conclusão](#4-conclusão)
5. [Anexos](#5-anexos)
6. [Referências](#6-referências)

## 1. Introdução

&emsp;Este documento apresenta o entendimento da experiência do usuário para a solução de otimização de limites de crédito desenvolvida para o Banco Pan/BTG. A compreensão aprofundada do perfil, das dores e das necessidades dos usuários é fundamental para garantir que a solução entregue valor real ao negócio e seja adotada com confiança pelo time de políticas de crédito.

&emsp;Para estruturar esse entendimento, foram utilizadas três metodologias complementares: personas, que representam arquétipos dos usuários reais com base em perfis, comportamentos e dores mapeados; user stories, que traduzem as necessidades dos usuários em requisitos funcionais orientados a valor; e jornadas do usuário, que mapeiam as rotinas de ocorrência do problema e de uso da solução, contribuindo para o alinhamento do time e dos stakeholders e norteando o desenvolvimento em relação às interações necessárias para o sucesso do usuário. As user stories foram validadas pelo método INVEST, garantindo que sejam Independentes, Negociáveis, Valiosas, Estimáveis, Small (pequenas) e Testáveis.

## 2. Persona 1
### **Joana Amorim**, 63 anos

&emsp;É Analista de Crédito no time de políticas de crédito do Banco Pan/BTG. Com formação em Economia, Joana utiliza ferramentas analíticas no dia a dia, mas não possui perfil técnico de desenvolvimento. Seu papel central na solução é receber as sugestões de limite geradas pelo modelo de otimização e decidir, com autonomia e embasamento, se as incorpora às políticas de concessão do banco.

&emsp;Suas principais dores decorrem da dependência estrutural do time de Data Science: qualquer simulação de cenário ou ajuste de parâmetro exige uma requisição técnica, gerando fila e atraso que comprometem a agilidade do time de políticas. Além disso, Joana enfrenta a ausência de um referencial comparativo estruturado entre os limites sugeridos pelo modelo e a política vigente do banco, o que dificulta o teste de sanidade e a tomada de decisão. Por fim, o equilíbrio entre metas de produção e controle de inadimplência — objetivos inversamente proporcionais — é feito de forma artesanal, sem uma ferramenta que identifique o ponto ótimo entre os dois e permita configurar metas com flexibilidade.

&emsp;A solução impacta diretamente Joana ao viabilizar a execução autônoma de testes de cenário, ao oferecer comparativos diretos entre o output do modelo e a política atual, e ao estruturar o processo de teste de sanidade antes de qualquer incorporação às políticas de concessão.

### 2.1. User Stories da Persona 1

&emsp;As user stories da Persona 1 foram estruturadas a partir das dores e necessidades mapeadas no perfil de Joana Amorim, seguindo o formato padrão: *"Como [perfil], eu quero [ação] para que [benefício]"*. Cada story representa uma necessidade funcional distinta, com critérios de aceite objetivos que permitem validação sem ambiguidade.

&emsp;O método INVEST foi aplicado para garantir a qualidade de cada user story: **I**ndependente (pode ser desenvolvida sem depender de outra), **N**egociável (o escopo pode ser ajustado em diálogo com o time), **V**aliosa (entrega valor direto ao usuário), **E**stimável (é possível dimensionar o esforço de implementação), **S**mall (tem escopo delimitado e entregável em um ciclo), e **T**estável (os critérios de aceite permitem verificação objetiva).

| **ID** | **User Story** | **Critérios de Aceite** | **Método INVEST** |
|:------:|:---------------|:------------------------|:------------------|
| US01 | Como analista de crédito, eu quero visualizar, para cada configuração de meta que eu definir, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga fazer o teste de sanidade dos resultados antes de acatar ou rejeitar a sugestão do modelo, sem precisar solicitar ao time de Data Science que rode a comparação por mim. | Após cada execução, o output deve apresentar lado a lado a inadimplência física e financeira da carteira otimizada versus a carteira atual. Se qualquer uma das duas métricas da carteira otimizada superar o benchmark da carteira atual, o sistema deve sinalizar visualmente o desvio. A comparação deve ser exibida sem necessidade de pós-processamento. | **I**: independente das demais stories. **N**: escopo de visualização negociável (ex: formato do comparativo). **V**: elimina dependência do Data Science para teste de sanidade. **E**: estimável — envolve output estruturado com flag visual. **S**: escopo restrito à camada de apresentação do resultado. **T**: verificável pela presença do comparativo e da sinalização de desvio. |
| US02 | Como analista de crédito, eu quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a pd_produto em um arquivo legível sem ferramentas de programação, para que eu consiga fazer a validação conceitual dos resultados diretamente — verificando se clientes com scores mais baixos recebem limites proporcionalmente menores e se nenhum limite viola os pisos e tetos de política — sem depender de mediação do time de Data Science. | O arquivo de output deve conter, para cada cliente aprovado: token, limite_sugerido (múltiplo de R$50, entre R$200 e o teto máximo configurado), rentabilidade_esperada e pd_produto. Nenhum valor de limite pode violar as restrições de piso e teto. O arquivo deve ser entregue em formato CSV ou Excel. | **I**: independente das demais stories. **N**: formato do arquivo (CSV vs. Excel) e colunas exibidas são negociáveis. **V**: permite validação conceitual autônoma pelo time de políticas. **E**: estimável — envolve geração de arquivo com campos e restrições definidos. **S**: escopo delimitado à geração e validação do arquivo de output. **T**: verificável pela conferência dos campos, formato e ausência de violações de piso/teto. |
| US03 | Como analista de crédito, eu quero ajustar, em um painel ou arquivo de configuração, as metas de produção (quantidade mínima de clientes aprovados e volume financeiro de limite ofertado), as metas de rentabilidade e os parâmetros de alavancagem por faixa de score interno, sem precisar acionar o time de Data Science para cada ajuste, para que eu possa adaptar os parâmetros da rodada às diretrizes estratégicas do banco a cada ciclo. | Ao alterar qualquer meta ou parâmetro de alavancagem no painel e acionar a geração de resultados, os limites sugeridos devem refletir as novas configurações sem que nenhuma linha de código seja modificada. O output deve indicar explicitamente se cada meta de produção e de rentabilidade foi atendida ou não. | **I**: independente das demais stories. **N**: interface do painel (formulário, arquivo de configuração, etc.) é negociável. **V**: concede autonomia operacional plena ao time de políticas. **E**: estimável — envolve camada de configuração desacoplada do código. **S**: escopo restrito à configuração de parâmetros e à leitura dos resultados. **T**: verificável ao confirmar que outputs mudam conforme configuração, sem alteração de código. |
| US04 | Como analista de crédito, eu quero salvar e comparar simultaneamente ao menos dois cenários de concessão com configurações de metas distintas — visualizando para cada um o volume aprovado, o limite médio ofertado, a inadimplência física e financeira projetadas e a rentabilidade agregada esperada — para que minha decisão sobre qual estratégia incorporar às políticas seja fundamentada em evidência e não em ajuste artesanal. | O sistema deve permitir salvar e exibir simultaneamente ao menos dois cenários, com métricas de produção (número de aprovados, volume total ofertado) e risco (inadimplência física e financeira) dispostas de forma comparável em uma mesma tabela exportável. Cada cenário deve indicar se as metas configuradas foram atendidas. | **I**: independente das demais stories, embora complemente a US03. **N**: número máximo de cenários simultâneos e formato de exportação são negociáveis. **V**: viabiliza decisão de política baseada em evidência comparativa. **E**: estimável — envolve persistência de cenários e camada de comparação. **S**: escopo delimitado à funcionalidade de salvar, comparar e exportar cenários. **T**: verificável pela exibição simultânea de ao menos dois cenários com todas as métricas requeridas. |

&emsp;Em conjunto, as quatro user stories de Joana Amorim cobrem os três eixos centrais de sua atuação: **visibilidade** (US01 e US02), que garante acesso a comparativos e outputs legíveis para teste de sanidade; **autonomia operacional** (US03), que elimina a dependência do time de Data Science para ajustes de parâmetro; e **suporte à decisão** (US04), que estrutura a comparação de cenários para embasar escolhas de política com evidência. A solução, ao atender a essas stories, posiciona Joana como protagonista do processo de concessão — com controle, transparência e agilidade.

### 2.2. Mapa da Jornada da Persona 1

&emsp;[Apresente aqui os elementos do mapa de jornada da Persona 1 e o objetivo da análise.]

&emsp;[Adicione aqui a síntese dos ganhos esperados para a Persona 1.]

## 3. Persona 2

&emsp;[Descreva aqui o perfil da Persona 2, incluindo responsabilidades, dores e necessidades.]


### 3.1. User Stories da Persona 2

&emsp;[Explique aqui como as user stories foram estruturadas para a Persona 2.]

| **ID** | **User Story** | **Critérios de Aceite** | **Método INVEST** |
|:------:|:---------------|:------------------------|:------------------|
| US01 | [Preencher] | [Preencher] | [Preencher] |
| US02 | [Preencher] | [Preencher] | [Preencher] |
| US03 | [Preencher] | [Preencher] | [Preencher] |
| US04 | [Preencher] | [Preencher] | [Preencher] |
| US05 | [Preencher] | [Preencher] | [Preencher] |
| US06 | [Preencher] | [Preencher] | [Preencher] |

&emsp;[Adicione aqui uma síntese das user stories da Persona 2.]

### 3.2. Mapa da Jornada da Persona 2

&emsp;[Apresente aqui os elementos do mapa de jornada da Persona 2 e o objetivo da análise.]


&emsp;[Adicione aqui a síntese dos ganhos esperados para a persona.]

## 4. Conclusão

&emsp;[Escreva aqui a conclusão geral do entendimento de UX, conectando dores, necessidades e valor da solução.]

## 5. Anexos

[Anexo 1 - Mapa da Jornada do Usuário](#)

[Anexo 2 - Material Complementar](#)

## <a id="sec-referencias"></a> 6. Referências

1. [Referência 1 - Preencher conforme norma adotada]
2. [Referência 2 - Preencher conforme norma adotada]
3. [Referência 3 - Preencher conforme norma adotada]
