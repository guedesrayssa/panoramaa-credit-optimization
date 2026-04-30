# Entendimento da Experiência do Usuário

Esse documento contém o entendimento de UX desenvolvido inicialmente na Sprint 01. Ele possui as Personas, User Stories e Jornadas de usuário do projeto.

## Sumário

- [Introdução](#introducao)
- [Persona 1](#persona-1)

	- [User Stories da Persona 1](#user-stories-da-persona-1)

- [Persona 2](#persona-2)

	- [User Stories da Persona 2](#user-stories-da-persona-2)

- [Mapa da Jornada do Usuário](#mapa-da-jornada-do-usuario)

	- [Mapa da Jornada da Persona 1](#mapa-da-jornada-da-persona-1)

	- [Mapa da Jornada da Persona 2](#mapa-da-jornada-da-persona-2)

- [Conclusão](#conclusao)
- [Referências](#sec-referencias)

## 1. Introdução

Coloque-se na pele de outra pessoa para entender quem ela é, o que faz e por que faz.

Personas são perfis fictícios baseados em dados reais, representando os usuários que irão interagir com o sistema criado.

É importante afirmar que as informações/dados que originaram a persona foram retirados do TAPI e das falas e informações compartilhadas conosco pelos parceiros em momentos de encontro como o Onboarding e Workshop.

## 2. Persona 1
### **Joana Amorim**, 63 anos

&emsp;O Banco Pan/BTG busca definir, para cada cliente elegível, o limite pré-aprovado 
de cartão de crédito de forma ótima, equilibrando retorno esperado, risco de 
inadimplência e capacidade de pagamento. É nesse contexto que Joana atua.

&emsp;É Analista de Crédito no time de políticas de crédito do Banco Pan/BTG. Com 
formação em Economia, Joana utiliza ferramentas analíticas no dia a dia, mas não 
possui perfil técnico de desenvolvimento. Abaixo é possível conhecer mais detalhes sobre o perfil da Joana, suas dores, necessidades e como a solução a impacta.


<div align="center">
	<img src="/assets/persona-joana-descricao.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-joana-dores.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-joana-necessidades-relacao.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

### 2.1. User Stories da Persona 1

&emsp;As user stories da Persona 1 foram estruturadas a partir das dores e necessidades mapeadas no perfil de Joana Amorim, seguindo o formato padrão: *"Como [perfil], eu quero [ação] para que [benefício]"*. Cada story representa uma necessidade funcional distinta, com critérios de aceite objetivos que permitem validação sem ambiguidade. As stories seguem o método **INVEST**: são **independentes** entre si, com escopo **negociável** em detalhes de implementação, **valiosas** por reduzir dependências operacionais do time de dados, **estimáveis** em termos de esforço, de **escopo reduzido** para entrega incremental, e **testáveis** por meio de critérios mensuráveis e verificáveis.


| **ID** | **User Story** | **Critérios de Aceite** |
|:------:|:---------------|:------------------------|
| US01 | Como analista de crédito, eu quero visualizar, para cada configuração de meta que eu definir, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga fazer o teste de sanidade dos resultados antes de acatar ou rejeitar a sugestão do modelo, sem precisar solicitar ao time de Data Science que rode a comparação por mim. | - Após cada execução, o output deve apresentar lado a lado a inadimplência física e financeira da carteira otimizada versus a carteira atual. <br>- Se qualquer uma das duas métricas da carteira otimizada superar o benchmark da carteira atual, o sistema deve sinalizar visualmente o desvio. <br>- A comparação deve ser exibida sem necessidade de pós-processamento. |
| US02 | Como analista de crédito, eu quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a pd_produto em um arquivo legível sem ferramentas de programação, para que eu consiga fazer a validação conceitual dos resultados diretamente, verificando se clientes com scores mais baixos recebem limites proporcionalmente menores e se nenhum limite viola os pisos e tetos de política, sem depender de mediação do time de Data Science. | - O arquivo de output deve conter, para cada cliente aprovado: token, limite_sugerido (múltiplo de R$50, entre R$200 e o teto máximo configurado), rentabilidade_esperada e pd_produto. <br>- Nenhum valor de limite pode violar as restrições de piso e teto. <br>- O arquivo deve ser entregue em formato CSV ou Excel. |
| US03 | Como analista de crédito, eu quero ajustar, em um painel ou arquivo de configuração, as metas de produção (quantidade mínima de clientes aprovados e volume financeiro de limite ofertado), as metas de rentabilidade e os parâmetros de alavancagem por faixa de score interno, sem precisar acionar o time de Data Science para cada ajuste, para que eu possa adaptar os parâmetros da rodada às diretrizes estratégicas do banco a cada ciclo. | - Ao alterar qualquer meta ou parâmetro de alavancagem no painel e acionar a geração de resultados, os limites sugeridos devem refletir as novas configurações sem que nenhuma linha de código seja modificada. <br>- O output deve indicar explicitamente se cada meta de produção e de rentabilidade foi atendida ou não. |
| US04 | Como analista de crédito, eu quero salvar e comparar simultaneamente ao menos dois cenários de concessão com configurações de metas distintas, visualizando para cada um o volume aprovado, o limite médio ofertado, a inadimplência física e financeira projetadas e a rentabilidade agregada esperada, para que minha decisão sobre qual estratégia incorporar às políticas seja fundamentada em evidência e não em ajuste artesanal. | - O sistema deve permitir salvar e exibir simultaneamente ao menos dois cenários. <br>- As métricas de produção (número de aprovados, volume total ofertado) e risco (inadimplência física e financeira) devem estar dispostas de forma comparável em uma mesma tabela exportável. <br>- Cada cenário deve indicar se as metas configuradas foram atendidas. |


## 3. Lucas Ribeiro - Persona Auxiliar



<div align="center">
	<img src="/assets/persona-lucas.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-descricao.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-lucas-dores.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>



### 3.1. User Stories da Persona 2

<div align="center">
	<img src="/assets/user-storie-05.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 2</em></p>
</div>

<div align="center">
	<img src="/assets/user-storie-06.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 2</em></p>
</div>


<div align="center">
	<img src="/assets/user-storie-07.png" alt="Imagem da Persona 2" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 2</em></p>
</div>




## 4. Mapa da Jornada do Usuário




## 5. Conclusão

&emsp;[Escreva aqui a conclusão geral do entendimento de UX, conectando dores, necessidades e valor da solução.]

## 6. Referências

1. [Referência 1 - Preencher conforme norma adotada]
2. [Referência 2 - Preencher conforme norma adotada]
3. [Referência 3 - Preencher conforme norma adotada]
