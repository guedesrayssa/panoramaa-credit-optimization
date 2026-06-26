# Testes de usabilidade

Este documento apresenta os testes de usabilidade realizados para avaliar a aplicação desenvolvida no projeto. O objetivo foi analisar a clareza, a navegação e a eficácia da solução a partir da interação de usuários com perfis próximos ao público esperado.

Durante o desenvolvimento dos testes, foram seguidas as melhores práticas de pesquisa de usuários em campo, conforme descrito no artigo de [dicas de usabilidade](https://www.nngroup.com/articles/tips-user-research-field/). Com esse conhecimento, foi realizada uma preparação do roteiro de testes, escolha dos participantes representativos, condução estruturada das sessões e análise dos resultados obtidos.

## Introdução

&emsp;Os testes de usabilidade foram organizados com base nas principais funcionalidades da aplicação e nas **User Stories** definidas durante a etapa de levantamento de requisitos, descritas no documento *Entendimento da Experiência do Usuário*. As tarefas propostas buscam validar, na prática, se os fluxos implementados permitem que os usuários alcancem os objetivos previstos nas histórias de usuário, especialmente aqueles relacionados ao carregamento de bases, configuração de parâmetros, execução de simulações, análise dos resultados, exportação de informações e comparação de cenários. Dessa forma, os testes complementam a validação funcional da aplicação ao avaliar não apenas se as funcionalidades existem, mas também se podem ser utilizadas de forma intuitiva e eficiente pelo público-alvo.

&emsp;Os testes foram realizados com oito participantes para a validação da solução, incluindo estudantes do segundo ano da turma de Adm Tech, professores e parceiros do projeto. Buscamos pessoas que não fossem extremamente técnicas e que tivessem maior proximidade com perspectivas de negócios e mercado, para aproximar o perfil dos testadores ao do usuário final da aplicação, especialmente alguém do time de políticas de crédito. 


## Metodologia

Os testes foram realizados individualmente com participantes compatíveis com os usuários finais do projeto. Cada participante recebeu apenas o objetivo da tarefa, sem instruções sobre como executá-la, enquanto um avaliador observava a interação e registrava dificuldades, dúvidas e ocorrências. Ao final de cada sessão também foram coletadas sugestões de melhoria. Cada sessão teve duração aproximada de 15 minutos.

### Coleta de Consentimento

Para garantir a ética e a privacidade dos participantes, o consentimento de cada usuário foi coletado por meio de um termo de consentimento pré-aprovado, conforme o [template do consentimento](https://docs.google.com/document/d/1dGIhlA665ttXDNlTPvhiZSq6LhSiYmb9/edit?usp=share_link&ouid=117624292360541108349&rtpof=true&sd=true).

Os termos de consentimento assinados não foram incluídos neste repositório GitHub para preservar a privacidade dos dados. Eles estão armazenados de forma segura em uma pasta no Google Drive, acessível através do seguinte link: [Termos de Consentimento](https://drive.google.com/drive/folders/1OQKUOlfH5j3pS-Xt9aKTxIIh2OkjqL6A?usp=sharing).


### Relação entre os testes e as User Stories

&emsp;Cada tarefa de usabilidade foi elaborada para validar uma ou mais **User Stories** definidas durante a etapa de levantamento de requisitos, descritas no documento *Entendimento da Experiência do Usuário*. Dessa forma, além de avaliar a experiência de uso da aplicação, os testes permitiram verificar se os requisitos funcionais levantados para as personas foram efetivamente atendidos pela solução desenvolvida.

&emsp;Embora a funcionalidade de importação da base de clientes seja essencial para iniciar o fluxo da aplicação, ela não foi especificada como uma User Story independente. Por esse motivo, o primeiro teste teve como objetivo validar essa etapa inicial do uso da plataforma, enquanto os demais testes foram diretamente relacionados às User Stories definidas para o projeto.

| **Teste** | **User Stories relacionadas** | **Objetivo da validação** |
|:-----------|:------------------------------|:---------------------------|
| **Teste 1 – Carregar uma base CSV** | — | Validar a funcionalidade de importação da base de clientes, etapa inicial necessária para utilização da aplicação, verificando se os usuários conseguem localizar o botão de upload e compreender o início do fluxo de execução. |
| **Teste 2 – Configurar e executar uma simulação** | **US02, US03 e US07** | Validar a configuração dos parâmetros de risco e metas de produção, a execução do modelo de otimização e o acompanhamento do processamento da simulação. |
| **Teste 3 – Validar e exportar resultados** | **US01, US04 e US05** | Avaliar a visualização dos indicadores da carteira, a interpretação dos resultados obtidos e a exportação das informações geradas pela simulação. |
| **Teste 4 – Comparar dois cenários salvos** | **US06** | Verificar se os usuários conseguem localizar, selecionar e comparar diferentes cenários de forma autônoma. |
| **Teste 5 – Ajustar parâmetros do modelo** | **US02 e US05 (Persona Auxiliar)** | Avaliar a facilidade de alterar parâmetros diretamente pela interface, garantindo autonomia ao usuário sem necessidade de alterações no código da aplicação. |

## Roteiro dos testes

Para o desenvolvimento dos testes foi elaborado um roteiro com a sequência de ações planejadas, explicação do objetivo de cada etapa e metodologia utilizada, estruturando a execução dos testes de forma consistente.

&emsp;&emsp;Durante a evolução da aplicação, algumas tarefas inicialmente planejadas foram refinadas para representar melhor os fluxos finais implementados no sistema. Assim, determinados resultados de testes preliminares foram adaptados para os fluxos atualizados, preservando as observações relacionadas à experiência do usuário e à interação com funcionalidades equivalentes. No link a seguir é possível acompanhar os testes na planilha utilizada para documentar as seções:

[Testes de usabilidade - Panorama](https://docs.google.com/spreadsheets/d/1Z_uC-7eIeKyovolTDvZIpQJ6dfArI4wxMvEaWYEQdfI/edit?usp=sharing)

### **Teste 1: Carregar uma base CSV**

**Objetivo**: Avaliar se o usuário consegue localizar e utilizar a funcionalidade de importação de dados de forma intuitiva.

**Descrição da Tarefa**: "Carregar uma base CSV de clientes na aplicação."

Etapas da tarefa:
1. Localizar o botão de upload no cabeçalho da aplicação.
2. Clicar no botão para selecionar um arquivo CSV.
3. Escolher uma base de clientes no computador.
4. Confirmar se o arquivo foi carregado com sucesso.

#### **Critérios de sucesso**

- Encontrar facilmente a funcionalidade de upload;
- Carregar a base sem erros;
- Identificar visualmente a confirmação do carregamento.


### **Teste 2: Configurar e executar uma simulação**

**Objetivo**: Avaliar se o usuário compreende o fluxo de execução da simulação.

**Descrição da Tarefa**: "Configurar parâmetros e executar uma simulação."

Etapas da tarefa:
1. Acessar a tela de Execução pelo menu lateral.
2. Ajustar parâmetros de risco e metas de produção.
3. Clicar em Executar.
4. Aguardar o processamento até a tela de Resultados.

#### **Critérios de sucesso**

- Encontrar a tela correta;
- Configurar parâmetros sem auxílio;
- Executar a simulação corretamente.


### **Teste 3: Validar e exportar resultados**

**Objetivo**: Verificar se os usuários conseguem interpretar e salvar os resultados gerados.

**Descrição da Tarefa**: "Analisar e exportar os resultados obtidos."

Etapas da tarefa:
1. Analisar indicadores da carteira.
2. Abrir detalhes dos clientes aprovados.
3. Exportar resultados em CSV.
4. Salvar cenário.

#### **Critérios de sucesso**

- Interpretar corretamente os resultados;
- Encontrar o botão de exportação;
- Salvar o cenário sem dificuldades.


### **Teste 4: Comparar dois cenários salvos**

**Objetivo**: Avaliar a compreensão das funcionalidades de comparação.

**Descrição da Tarefa**: "Comparar cenários gerados anteriormente."

Etapas da tarefa:
1. Acessar a tela de Cenários.
2. Selecionar dois cenários.
3. Clicar em Comparar.
4. Identificar diferenças entre risco e retorno.

#### **Critérios de sucesso**

- Encontrar os cenários salvos;
- Executar a comparação;
- Interpretar resultados.


### **Teste 5: Ajustar parâmetros do modelo**

**Objetivo**: Avaliar se o usuário compreende a relação entre ajustes e impactos no resultado.

**Descrição da Tarefa**: "Modificar parâmetros do modelo e observar alterações."

Etapas da tarefa:
1. Acessar Visualização/Ajustes.
2. Alterar parâmetros do modelo.
3. Observar alterações no gráfico.
4. Comparar resultados.

#### **Critérios de sucesso**

- Encontrar parâmetros corretamente;
- Compreender impacto visual;
- Relacionar alterações aos resultados.



## Tabulação dos testes

Com base nos testes realizados, na planilha são apresentados os resultados organizados por tarefa, detalhando o desempenho de cada participante e as principais dificuldades identificadas durante a execução das atividades propostas e a severidade de cada uma delas.

Para garantir a clareza e organização do procedimento, os resultados das tarefas foram registrados na tabela seguindo a seguinte classificação:
* **Sucesso**: O participante conseguiu completar a tarefa de forma autônoma e sem erros significativos.
* **Conseguiu com dificuldade**: O participante completou a tarefa, mas encontrou obstáculos, demorou mais que o esperado ou precisou de alguma pista/ajuda mínima para prosseguir.

[Testes de usabilidade - Panorama](https://docs.google.com/spreadsheets/d/1Z_uC-7eIeKyovolTDvZIpQJ6dfArI4wxMvEaWYEQdfI/edit?usp=sharing)



## Análise dos resultados

Neste momento final de aprimoramento do produto, ter realizado essas rodadas de testes de usabilidade foi essencial para o grupo entender quais seriam os pontos a serem refinados e focar nesse tipo de desenvolvimento. Com isso, a análise dos resultados dos testes revelou informações importantes sobre a usabilidade da aplicação. De forma geral, as funcionalidades principais estão funcionando adequadamente, mas foram identificadas oportunidades de melhoria em aspectos específicos da interface e experiência do usuário.

### **Pontos Positivos Identificados**

- Os usuários localizaram rapidamente as funcionalidades principais da aplicação.
- O fluxo geral de navegação foi considerado intuitivo durante a execução das tarefas.
- Os participantes conseguiram interpretar os resultados apresentados sem necessidade de orientação constante.
- Os elementos visuais e gráficos auxiliaram na compreensão dos impactos das alterações realizadas.

## Mapas de calor dos testes

Além da observação direta dos participantes durante a execução das tarefas, também foram gerados mapas de calor para identificar os pontos de maior interação em cada fluxo da aplicação. Esses mapas permitiram compreender onde os usuários concentraram seus cliques e identificar possíveis inconsistências na interface.

### **Teste 1: Carregar uma base de clientes**

<div align="center">
<img src="/assets/carregar_a_base_de_clientes.png" alt="Mapa de calor - Carregar uma base de clientes" width="700"><br>
<sup>Figura 1 - Mapa de calor do Teste 1: Carregar uma base de clientes</sup>
</div>

O mapa de calor evidencia uma melhoria necessária no fluxo inicial da aplicação. Antes de realizar o upload da base de clientes, parte dos usuários clicou primeiro em **Nova Execução**, presente no menu lateral, ou em **Ver Execuções**, disponível nos cartões da página inicial. Esse comportamento indica que o botão de upload não comunica de forma clara que representa o primeiro passo do processo, levando os usuários a acessar as telas de parametrização antes de adicionar uma base de clientes.

### **Teste 2: Testar um cenário e interpretar o impacto**

<div align="center">
<img src="/assets/testar_um_cenario_e_interpretar_o_impacto.png" alt="Mapa de calor - Configuração do cenário" width="700"><br>
<sup>Figura 2 - Mapa de calor do Teste 2 - Configuração do cenário</sup>
</div>

<div align="center">
<img src="/assets/testar_um_cenario_e_interpretar_o_impacto_2.png" alt="Mapa de calor - Interpretação do impacto" width="700"><br>
<sup>Figura 3 - Mapa de calor do Teste 2 - Interpretação do impacto</sup>
</div>

Os mapas de calor mostram que os participantes conseguiram seguir o fluxo de configuração do cenário e interpretar os resultados sem dificuldades significativas, demonstrando que o fluxo foi compreendido pelos usuários.

### **Teste 3: Salvar e recuperar um cenário**

<div align="center">
<img src="/assets/salvar_e_recuperar_um_cenario.png" alt="Mapa de calor - Salvar e recuperar um cenário" width="700"><br>
<sup>Figura 4 - Mapa de calor do Teste 3: Salvar e recuperar um cenário</sup>
</div>

O mapa de calor mostra que os participantes localizaram facilmente as funcionalidades de salvar e recuperar cenários. As interações ficaram concentradas nos controles esperados, indicando que esse fluxo foi executado de maneira intuitiva.

### **Teste 4: Comparar duas políticas e gerar material para a liderança**

<div align="center">
<img src="/assets/comparar_duas_politicas_e_gerar material_para_a_lideranca.png" alt="Mapa de calor - Comparar duas políticas e gerar material para a liderança" width="700"><br>
<sup>Figura 5 - Mapa de calor do Teste 4: Comparar duas políticas e gerar material para a liderança</sup>
</div>

Durante a comparação entre políticas, os usuários concentraram seus cliques principalmente nos indicadores financeiros e nas opções de comparação. A distribuição das interações demonstra que os participantes compreenderam a organização da interface e conseguiram realizar a análise entre os cenários de forma eficiente.

## Lista de ações de melhoria

Com base nos resultados dos testes e no feedback qualitativo dos usuários, foram identificadas oportunidades de melhoria para tornar a interface mais intuitiva, reduzir dúvidas durante a navegação e facilitar a interpretação das informações apresentadas.

### 1. Melhoria na visibilidade das ações principais

- **Gravidade:** Alta
- **Tempo estimado de correção:** 4 horas
- **Prioridade:** Alta

**Problema e Reflexão:** Alguns participantes demoraram para localizar funcionalidades importantes, principalmente o botão de upload da base de clientes. Em alguns casos, os usuários acessaram primeiro a tela de **Nova Execução** antes de realizar o upload, indicando que o fluxo inicial da aplicação não estava suficientemente claro.

**Solução:** Tornar o botão de upload mais destacado visualmente, utilizar ícones mais intuitivos e reforçar que o carregamento da base é o primeiro passo para iniciar uma nova execução.

---

### 2. Aprimoramento do feedback do sistema

- **Gravidade:** Média
- **Tempo estimado de correção:** 3 horas
- **Prioridade:** Alta

**Problema e Reflexão:** Alguns usuários demonstraram incerteza durante o carregamento da base e na configuração da execução, sem saber se o arquivo havia sido importado corretamente.

**Solução:** Adicionar indicadores de carregamento, mensagens claras de sucesso após o upload da base e informar visualmente qual base está sendo utilizada durante a execução e comparação de cenários.

---

### 3. Simplificação do fluxo de navegação

- **Gravidade:** Média
- **Tempo estimado de correção:** 6 horas
- **Prioridade:** Média

**Problema e Reflexão:** Alguns participantes precisaram revisitar telas para localizar funcionalidades e relataram excesso de espaçamento entre seções, exigindo rolagem desnecessária da página. Também houve dúvidas durante a comparação de cenários sobre qual base estava sendo utilizada.

**Solução:** Reorganizar menus, reduzir o espaçamento entre os componentes da interface, otimizar a disposição dos cards e deixar mais evidente a identificação da base e do cenário atualmente selecionados.

---

### 4. Melhoria na interpretação dos indicadores

- **Gravidade:** Baixa
- **Tempo estimado de correção:** 8 horas
- **Prioridade:** Média

**Problema e Reflexão:** Alguns indicadores e termos técnicos geraram dúvidas durante os testes. Foram observadas dificuldades para interpretar abreviações como **K** e **M**, compreender se determinados valores representavam porcentagens ou valores monetários, identificar o período da rentabilidade esperada e entender nomenclaturas como **PD Média**, **Bounded Simplex** e **OR-Tools**.

**Solução:** Padronizar a apresentação das métricas utilizando unidades e escalas explícitas, indicar períodos de referência quando necessário, revisar nomenclaturas para torná-las mais intuitivas e adicionar descrições curtas ou *tooltips* para explicar indicadores e termos técnicos.

---

### 5. Melhoria na configuração das simulações

- **Gravidade:** Média
- **Tempo estimado de correção:** 5 horas
- **Prioridade:** Média

**Problema e Reflexão:** Durante os testes, alguns participantes sugeriram recursos que tornariam a configuração das simulações mais clara e flexível.

**Solução:** Permitir a seleção do câmbio por meio de uma lista suspensa, reforçar informações sobre o modelo utilizado na execução e tornar mais explícita a possibilidade de alterar a base carregada.



Conforme os feedbacks apontados durantes os testes, a equipe começou a trabalhar em melhorias incrementais, priorizando ajustes que impactam diretamente a experiência do usuário e a eficiência da aplicação. Começamos redesenhando a interface de upload, tornando o botão mais visível e adicionando uma mensagem de confirmação clara após o carregamento bem-sucedido, tornando a primeira etapa, obrigatória, para a continuidade da execução da simulação.


---

### 6. Padronização da apresentação dos resultados

- **Gravidade:** Baixa
- **Tempo estimado de correção:** 4 horas
- **Prioridade:** Baixa

**Problema e Reflexão:** Alguns participantes relataram dificuldades para interpretar determinados indicadores apresentados nos cards, principalmente pela ausência de contexto sobre unidades, percentuais e escalas.

**Solução:** Padronizar a apresentação dos resultados utilizando percentuais, milhares e milhões de forma consistente, além de tornar os indicadores mais autoexplicativos, como substituir **"PD Média"** por **"Percentual médio de PD da carteira"** e reforçar descrições como **"Limite individual por cliente"**.

Conforme os feedbacks apontados durantes os testes, a equipe começou a trabalhar em melhorias incrementais, priorizando ajustes que impactam diretamente a experiência do usuário e a eficiência da aplicação. Começamos redesenhando a interface de upload, tornando o botão mais visível e adicionando uma mensagem de confirmação clara após o carregamento bem-sucedido, tornando a primeira etapa, obrigatória, para a continuidade da execução da simulação.

<div align="center">
<img src="/assets/tela-upload-nova.png" alt="Nova tela de upload" width="700"><br>
<sup>Figura 6 - Nova tela de upload</sup>
</div>

Dessa maneira, buscamos utilizar os resultados dos testes de usabilidade para orientar o refinamento final da aplicação, garantindo que a solução seja mais intuitiva, eficiente e alinhada às necessidades dos usuários finais.

## Fotos dos testes

Durante a realização dos testes, foram registradas fotos dos participantes interagindo com a aplicação. Essas imagens documentam o processo de teste e podem ser visualizadas abaixo:

<div align="center">
<table>
<tr>
<td align="center">
<img src="/assets/teste-1.jpeg" alt="Hugo durante teste" width="300"><br>
<sup>Figura 7 - Hugo realizando testes da aplicação</sup>
</td>
<td align="center">
<img src="/assets/teste-2.jpeg" alt="Hugo durante teste" width="300"><br>
<sup>Figura 8 - Hugo realizando testes da aplicação</sup>
</td>
</tr>
<tr>
<td align="center">
<img src="/assets/teste-3.jpeg" alt="Rafael durante teste" width="300"><br>
<sup>Figura 9 - Rafael realizando testes da aplicação</sup>
</td>
<td align="center">
<img src="/assets/teste-4.jpeg" alt="Marcelo durante teste" width="300"><br>
<sup>Figura 10 - Marcelo realizando testes da aplicação</sup>
</td>
</tr>
<tr>
<td align="center" colspan="2">
<img src="/assets/teste-5.jpeg" alt="Natália durante teste" width="300"><br>
<sup>Figura 11 - Natália realizando testes da aplicação</sup>
</td>
</tr>
</table>

<sup>Fonte: Material produzido pelos autores (2026)</sup>
</div>


## Conclusão

Os testes de usabilidade realizados permitiram validar os principais fluxos da aplicação, incluindo o carregamento de bases de clientes, a configuração e execução de simulações, a análise dos resultados e a comparação de cenários. De forma geral, os participantes conseguiram concluir as tarefas propostas, indicando que a solução apresenta um fluxo de navegação consistente e atende aos objetivos funcionais definidos para o projeto.

Além de confirmar a eficácia das funcionalidades implementadas, os testes evidenciaram oportunidades de aprimoramento relacionadas principalmente à clareza da interface. As observações dos participantes e a análise dos mapas de calor permitiram identificar pontos específicos, como a necessidade de tornar o fluxo inicial de upload mais intuitivo, melhorar a apresentação dos indicadores, esclarecer termos técnicos por meio de descrições ou tooltips e aperfeiçoar a organização visual da interface.

Os resultados obtidos servem como direcionamento para as próximas iterações do desenvolvimento, priorizando melhorias que reduzam ambiguidades, facilitem a interpretação das informações e proporcionem uma experiência de uso mais intuitiva. As ações propostas serão incorporadas ao planejamento de evolução da aplicação, contribuindo para aumentar sua usabilidade e eficiência.

Por fim, a realização dos testes reforçou a importância de envolver usuários representativos durante o desenvolvimento do sistema. O feedback qualitativo e quantitativo coletado permitiu validar decisões de projeto e identificar oportunidades de evolução que dificilmente seriam percebidas apenas pela equipe de desenvolvimento, fortalecendo o processo de construção de uma solução centrada nas necessidades dos usuários finais.