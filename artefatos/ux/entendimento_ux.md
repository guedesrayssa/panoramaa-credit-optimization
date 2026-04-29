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

&emsp;É Analista de Crédito no time de políticas de crédito do Banco Pan/BTG. Com formação em Economia, Joana utiliza ferramentas analíticas no dia a dia, mas não possui perfil técnico de desenvolvimento. Seu papel central na solução é receber as sugestões de limite geradas pelo modelo de otimização e decidir, com autonomia e embasamento, se as incorpora às políticas de concessão do banco.

&emsp;Suas principais dores decorrem da dependência estrutural do time de Data Science: qualquer simulação de cenário ou ajuste de parâmetro exige uma requisição técnica, gerando fila e atraso que comprometem a agilidade do time de políticas. Além disso, Joana enfrenta a ausência de um referencial comparativo estruturado entre os limites sugeridos pelo modelo e a política vigente do banco, o que dificulta o teste de sanidade e a tomada de decisão. Por fim, o equilíbrio entre metas de produção e controle de inadimplência — objetivos inversamente proporcionais — é feito de forma artesanal, sem uma ferramenta que identifique o ponto ótimo entre os dois e permita configurar metas com flexibilidade.

&emsp;A solução impacta diretamente Joana ao viabilizar a execução autônoma de testes de cenário, ao oferecer comparativos diretos entre o output do modelo e a política atual, e ao estruturar o processo de teste de sanidade antes de qualquer incorporação às políticas de concessão.

<div align="center">
	<img src="/assets/persona-joana-descricao.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

<div align="center">
	<img src="/assets/persona-joada- dores.png" alt="Imagem da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - Representação visual da Persona</em></p>
</div>

### 2.1. User Stories da Persona 1

&emsp;As user stories da Persona 1 foram estruturadas a partir das dores e necessidades mapeadas no perfil de Joana Amorim, seguindo o formato padrão: *"Como [perfil], eu quero [ação] para que [benefício]"*. Cada story representa uma necessidade funcional distinta, com critérios de aceite objetivos que permitem validação sem ambiguidade.

| **ID** | **User Story** | **Critérios de Aceite** | **Método INVEST** |
|:------:|:---------------|:------------------------|:------------------|
| US01 | Como analista de crédito, eu quero visualizar, para cada configuração de meta que eu definir, a inadimplência física e financeira da carteira otimizada comparada à carteira atual, para que eu consiga fazer o teste de sanidade dos resultados antes de acatar ou rejeitar a sugestão do modelo, sem precisar solicitar ao time de Data Science que rode a comparação por mim. | Após cada execução, o output deve apresentar lado a lado a inadimplência física e financeira da carteira otimizada versus a carteira atual. Se qualquer uma das duas métricas da carteira otimizada superar o benchmark da carteira atual, o sistema deve sinalizar visualmente o desvio. A comparação deve ser exibida sem necessidade de pós-processamento. | **I**: independente das demais stories. **N**: escopo de visualização negociável (ex: formato do comparativo). **V**: elimina dependência do Data Science para teste de sanidade. **E**: estimável — envolve output estruturado com flag visual. **S**: escopo restrito à camada de apresentação do resultado. **T**: verificável pela presença do comparativo e da sinalização de desvio. |
| US02 | Como analista de crédito, eu quero receber, para cada cliente aprovado, o token, o limite sugerido, a rentabilidade esperada e a pd_produto em um arquivo legível sem ferramentas de programação, para que eu consiga fazer a validação conceitual dos resultados diretamente — verificando se clientes com scores mais baixos recebem limites proporcionalmente menores e se nenhum limite viola os pisos e tetos de política — sem depender de mediação do time de Data Science. | O arquivo de output deve conter, para cada cliente aprovado: token, limite_sugerido (múltiplo de R$50, entre R$200 e o teto máximo configurado), rentabilidade_esperada e pd_produto. Nenhum valor de limite pode violar as restrições de piso e teto. O arquivo deve ser entregue em formato CSV ou Excel. | **I**: independente das demais stories. **N**: formato do arquivo (CSV vs. Excel) e colunas exibidas são negociáveis. **V**: permite validação conceitual autônoma pelo time de políticas. **E**: estimável — envolve geração de arquivo com campos e restrições definidos. **S**: escopo delimitado à geração e validação do arquivo de output. **T**: verificável pela conferência dos campos, formato e ausência de violações de piso/teto. |
| US03 | Como analista de crédito, eu quero ajustar, em um painel ou arquivo de configuração, as metas de produção (quantidade mínima de clientes aprovados e volume financeiro de limite ofertado), as metas de rentabilidade e os parâmetros de alavancagem por faixa de score interno, sem precisar acionar o time de Data Science para cada ajuste, para que eu possa adaptar os parâmetros da rodada às diretrizes estratégicas do banco a cada ciclo. | Ao alterar qualquer meta ou parâmetro de alavancagem no painel e acionar a geração de resultados, os limites sugeridos devem refletir as novas configurações sem que nenhuma linha de código seja modificada. O output deve indicar explicitamente se cada meta de produção e de rentabilidade foi atendida ou não. | **I**: independente das demais stories. **N**: interface do painel (formulário, arquivo de configuração, etc.) é negociável. **V**: concede autonomia operacional plena ao time de políticas. **E**: estimável — envolve camada de configuração desacoplada do código. **S**: escopo restrito à configuração de parâmetros e à leitura dos resultados. **T**: verificável ao confirmar que outputs mudam conforme configuração, sem alteração de código. |
| US04 | Como analista de crédito, eu quero salvar e comparar simultaneamente ao menos dois cenários de concessão com configurações de metas distintas — visualizando para cada um o volume aprovado, o limite médio ofertado, a inadimplência física e financeira projetadas e a rentabilidade agregada esperada — para que minha decisão sobre qual estratégia incorporar às políticas seja fundamentada em evidência e não em ajuste artesanal. | O sistema deve permitir salvar e exibir simultaneamente ao menos dois cenários, com métricas de produção (número de aprovados, volume total ofertado) e risco (inadimplência física e financeira) dispostas de forma comparável em uma mesma tabela exportável. Cada cenário deve indicar se as metas configuradas foram atendidas. | **I**: independente das demais stories, embora complemente a US03. **N**: número máximo de cenários simultâneos e formato de exportação são negociáveis. **V**: viabiliza decisão de política baseada em evidência comparativa. **E**: estimável — envolve persistência de cenários e camada de comparação. **S**: escopo delimitado à funcionalidade de salvar, comparar e exportar cenários. **T**: verificável pela exibição simultânea de ao menos dois cenários com todas as métricas requeridas. |

<div align="center">
	<img src="/assets/user-storie-01.png" alt="User Story 01 da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 1</em></p>
</div>

<div align="center">
	<img src="/assets/user-storie-02.png" alt="User Story 02 da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 1</em></p>
</div>

<div align="center">
	<img src="/assets/user-storie-03.png" alt="User Story 03 da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 1</em></p>
</div>

<div align="center">
	<img src="/assets/user-storie-04.png" alt="User Story 04 da Persona 1" style="width:400px;height:200px;">
	<p><em>Figura X - User Story da Persona 1</em></p>
</div>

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
