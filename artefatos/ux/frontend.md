# Protótipo do Front-End Implementado

O front-end da aplicação PANorama foi desenvolvido em React utilizando o bundler Vite para otimizar o desenvolvimento local e a compilação dos arquivos estáticos. A interface implementa o padrão visual do Banco Pan e organiza os fluxos principais de uso do protótipo: autenticação, visão geral, execução do modelo, resultados, comparação de cenários e visualização do algoritmo.


<div align="center">
    <img src="../../assets/Thumbnail2.png" alt="Capa do Protótipo PANorama" style="max-width:400px;height:auto;">
</div>
<div align="center">
    <br>
    <sub>Figura 1: Capa do protótipo front-end implementado. Fonte: Autoria própria (2026).</sub>
</div>
<br>

O código-fonte do front-end está localizado na pasta [apps/frontend/](../../apps/frontend/).

---

## Sumário

1. [Setup para Iniciar o Projeto](#1-setup-para-iniciar-o-projeto)
2. [Fluxos de Usabilidade e Demonstração](#2-fluxos-de-usabilidade-e-demonstração)
3. [Novos Fluxos Desenvolvidos](#3-novos-fluxos-desenvolvidos)
4. [Mapa do Fluxo Atual](#4-mapa-do-fluxo-atual)
5. [Transição das Telas Figma para o Protótipo Atual](#5-transição-das-telas-figma-para-o-protótipo-atual)
6. [Implementação de Micro-animações com p5.js](#6-implementação-de-micro-animações-com-p5js)
7. [Novos Componentes e Adequação ao Feedback](#7-novos-componentes-e-adequação-ao-feedback)

---

## 1. Setup para Iniciar o Projeto

Siga as instruções abaixo para configurar e executar a aplicação localmente.

### Pré-requisitos

Antes de iniciar o projeto, certifique-se de ter instalado em sua máquina:
1. **Node.js**: Preferencialmente na versão 18.0.0 ou superior.
2. **npm**: Gerenciador de pacotes nativo do Node.js.

### Como Executar o Projeto

Siga os passos abaixo no terminal do seu sistema operacional ou no terminal integrado do VS Code:

1. **Navegar até o diretório do front-end**:
   ```bash
   cd apps/frontend
   ```

2. **Instalar as dependências**:
   ```bash
   npm install
   ```

3. **Iniciar o servidor de desenvolvimento**:
   ```bash
   npm run dev
   ```
   Por padrão, a aplicação estará disponível no endereço [http://localhost:5173](http://localhost:5173).

4. **Compilar para produção**:
   ```bash
   npm run build
   ```
   Os arquivos compilados serão salvos no diretório autogerado `apps/frontend/dist/`.

5. **Pré-visualizar a build de produção**:
   ```bash
   npm run preview
   ```

---

## 2. Fluxos de Usabilidade e Demonstração

Esta seção apresenta os quatro fluxos principais desenvolvidos no protótipo do front-end, mapeando as User Stories (US) correspondentes. Cada fluxo está ilustrado lado a lado com sua respectiva gravação/demonstração de funcionamento.

### Fluxo 1: Configurar e Executar
* **User Stories Relacionadas:**
  * **US03**: Ajustar metas de produção e parâmetros de alavancagem em um painel sem alterar código.
  * **US07**: Rodar o modelo sob demanda e com respostas rápidas para testar configurações de forma autônoma.
* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F1.png" alt="Fluxo 1 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama do Fluxo 1 (Figma)</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo1_gravado.gif" alt="Fluxo 1 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>

<br>

### Fluxo 2: Processar, Validar e Exportar
* **User Stories Relacionadas:**
  * **US01**: Visualizar a inadimplência e validar os resultados do modelo antes de acatar.
  * **US02**: Receber os limites sugeridos e métricas (token, rentabilidade, PD) em formato legível como CSV/Excel.
* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F2.png" alt="Fluxo 2 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama do Fluxo 2 (Figma)</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo2_gravado.gif" alt="Fluxo 2 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>

<br>

### Fluxo 3: Comparar Cenários
* **User Stories Relacionadas:**
  * **US04**: Salvar e comparar simultaneamente ao menos dois cenários de concessão com metas distintas.
  * **US06**: Simular de forma autônoma diferentes combinações e comparar a rentabilidade para análises de trade-off.
* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F3.png" alt="Fluxo 3 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama do Fluxo 3 (Figma)</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo3_gravado.gif" alt="Fluxo 3 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>

<br>

### Fluxo 4: Ajustes no Algoritmo (Balança de Decisão)
* **User Stories Relacionadas:**
  * **US05**: Configurar fora do código os parâmetros críticos do modelo (PD, propensão, capacidade, interchange) para desonerar o time de Data Science.
* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F4.png" alt="Fluxo 4 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama do Fluxo 4 (Figma)</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo4_gravado.gif" alt="Fluxo 4 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>


<br>

---

## 3. Novos Fluxos Desenvolvidos

Esta mini seção detalha os novos fluxos adicionais implementados para otimizar a experiência de multiplos usuários e a flexibilidade operacional da ferramenta PANorama.

### Fluxo 5: Upload e Seleção de Base Personalizada (Importação de CSV)
* **User Story Relacionada:**
  * **US09**: Como analista de crédito sênior, desejo realizar o upload de novas bases de clientes em formato CSV através da interface, para que eu possa rodar o modelo solver em carteiras personalizadas ou históricas sem depender do suporte de scripts ou atualizações manuais no código por parte da equipe de TI/Data Science.
* **Justificativa e Regra de Negócio:** Este fluxo oferece maior liberdade operacional e adaptabilidade para a persona da analista de crédito (como a persona Joana). Em vez de estar limitada a bases de safras fixas integradas de forma estática no sistema, a analista pode carregar arquivos CSV contendo novos grupos de clientes recém-extraídos de produção, rodar estudos em safras históricas ou realizar testes de estresse em carteiras customizadas sob medida, dando plena autonomia para a simulação de políticas de concessão de crédito.

* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F5.png" alt="Fluxo 5 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama de Telas de Autenticação</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo5_gravado.gif" alt="Fluxo 5 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>

<br>


### Fluxo 6: Autenticação de Usuário (Login e Cadastro)
* **User Story Relacionada:**
  * **US08**: Como analista ou gestor de crédito, desejo me registrar e autenticar na plataforma para que minhas execuções e cenários salvos fiquem isolados, garantindo que múltiplos usuários possam operar e rodar otimizações simultaneamente sem colisões ou interferência nos resultados.
* **Justificativa** Em um ambiente corporativo no Banco PAN, diversas analistas de políticas de crédito trabalham simultaneamente no teste e ajuste de regras. Sem uma camada de autenticação, as execuções de otimização seriam de escopo global e causariam conflitos de concorrência na escrita (por exemplo, um usuário sobrescrevendo a simulação ativa de outro). A inclusão do Login e Cadastro de Contas resolve essa dor, identificando univocamente cada analista para isolar suas sessões e bases salvas.

* **Demonstração do Fluxo:**

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/F6.png" alt="Fluxo 6 - Diagrama" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Diagrama do Fluxo de Upload de CSV</sub>
    </td>
    <td width="50%" align="center" valign="middle">
      <img src="../../assets/fluxo6_gravado.gif" alt="Fluxo 6 - Demonstração" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
      <br>
      <sub>Figura: Demonstração da Aplicação</sub>
    </td>
  </tr>
</table>

<br>

---

## 4. Mapa do Fluxo Atual

O fluxo atual do protótipo é controlado principalmente pelo componente `App.jsx`, que mantém os estados globais de sessão, página ativa e CSV selecionado. A navegação interna acontece por abas via `activeTab`, enquanto os modais são renderizados localmente nas telas de Resultados e Cenários.

É Possivel visualizar a documentação interativa e detalhada de todos os fluxos de tela no Figma Board oficial:
[Fluxos da Solução - Figma Board](https://www.figma.com/board/WUgy6s7VuNsvMd5VvNiK6R/Fluxos-da-solu%C3%A7%C3%A3o?node-id=0-1&t=jogNYz4Aavqsu44l-1)

A arquitetura é dividida em três camadas principais, detalhadas nos diagramas abaixo.

### Entrada e Navegação

Estrutura macro do app: a aplicação verifica se o usuário já está logado e redireciona para o fluxo de login/cadastro ou para a tela principal com menu lateral e navegação entre telas.

<div align="center">
    <img src="../../assets/entrada-e-navegação.png" alt="Diagrama de Entrada e Navegação">
</div>
<div align="center">
    <br>
    <sub>Figura 1: Diagrama de Entrada e Navegação. Fonte: Autoria própria (2026).</sub>
</div>
<br>

### Fluxo de Simulação e Análise
Jornada central do usuário: preenchimento dos parâmetros em dois passos, tela de carregamento com animação de progresso, visualização de indicadores e exportações, e análise comparativa de cenários.

<div align="center">
    <img src="../../assets/fluxo-de-simulacao.png" alt="Diagrama de Fluxo de Simulação e Análise">
</div>
<div align="center">
    <br>
    <sub>Figura 2: Diagrama de Fluxo de Simulação e Análise. Fonte: Autoria própria (2026).</sub>
</div>
<br>

### Início, Ajustes e Seleção de Modelo

Cobre os módulos auxiliares: a tela de Início com atalhos rápidos para as principais telas, a tela de Ajustes com controles deslizantes e prévia em tempo real, e a seleção de modelo (M1, M2 ou M3) disponível no cabeçalho.

<div align="center">
    <img src="../../assets/início-ajustes.png" alt="Diagrama de Início, Ajustes e Seleção de Modelo">
</div>
<div align="center">
    <br>
    <sub>Figura 3: Diagrama de Início, Ajustes e Seleção de Modelo. Fonte: Autoria própria (2026).</sub>
</div>
<br>

---

## 5. Transição das Telas Figma para o Protótipo Atual

&emsp;No processo de refinamento e evolução contínua da ferramenta, novos fluxos de usabilidade e telas foram primeiramente idealizados e desenhados no Figma, utilizando os princípios visuais do Banco Pan, antes de serem integrados como componentes interativos no protótipo funcional atual em React:

1. **Autenticação (Login e Cadastro):** Desenhados no Figma como um fluxo completo para gerenciar o acesso de múltiplos usuários. No protótipo React, foram integradas as páginas `Login.jsx` e `Signup.jsx` associadas ao estado global do `App.jsx`, permitindo o isolamento da sessão e dos cenários de otimização de cada analista e viabilizando o uso simultâneo sem conflitos de concorrência.
2. **Upload e Importação de Base CSV:** Concebidos no Figma como um modal interativo composto por uma zona de arraste de arquivos, feedback visual de processamento e tela de confirmação de sucesso. No protótipo React, foi incorporado um atalho de upload `📤` no cabeçalho comum (`Layout.jsx`), permitindo carregar arquivos dinâmicos no estado de React, com reset automático de status a cada reload de página (F5).

<br>

<div align="center">
    <img src="../../assets/novas_telas.png" alt="Novas Telas Figma" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
    <br>
    <sub>Figura: Novas Telas Figma integradas ao Protótipo</sub>
</div>
<br>

---

## 6. Implementação de Micro-animações com p5.js

&emsp;Para otimizar a interatividade do usuário e ilustrar visualmente a complexidade dos cálculos do solver de otimização de crédito, o protótipo incorpora **micro-animações avançadas com a biblioteca p5.js** na tela de processamento/carregamento:

* **Moeda Rotativa 3D:** No centro da tela de carregamento, um canvas p5.js desenha e rotaciona uma moeda de ouro com o símbolo `$` em um eixo horizontal, simulando rotação tridimensional por meio de transformações matemáticas trigonométricas em tempo real.
* **Fluxo de Partículas Financeiras (Cédulas e Moedas):** Um fluxo contínuo de pequenas elipses de cores verde (cédulas) e amarelo (moedas de ouro) é gerado de forma orgânica ao fundo da moeda, flutuando verticalmente com variações horizontais (senoidais) e opacidade dinâmica, simulando o processamento em tempo real da carteira.


<div align="center">
  <img src="../../assets/micro_animacoes.gif" alt="Micro Animações p5.js" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
  <br>
  <sub>Figura: Detalhe ampliado das micro-animações p5.js</sub>
</div>

<br>

### Estrutura do Código da Animação

Abaixo estão os 3 trechos fundamentais da lógica do canvas p5.js no modo de instância:

#### 1. Inicialização e Setup de Partículas
```javascript
p.setup = () => {
  p.createCanvas(100, 100);
  p.angleMode(p.DEGREES);
  for (let i = 0; i < 15; i++) {
    particles.push({
      x: p.random(20, 80), y: p.random(50, 100),
      speed: p.random(0.5, 1.2), size: p.random(3, 6),
      isGold: Math.random() > 0.4, opacity: p.random(100, 255)
    });
  }
};
```

#### 2. Animação e Reciclagem das Partículas
```javascript
for (let part of particles) {
  let col = part.isGold ? p.color(255, 215, 0, part.opacity) : p.color(16, 185, 129, part.opacity);
  p.fill(col); p.noStroke();
  p.ellipse(part.x, part.y, part.size, part.size);
  part.y -= part.speed; // Movimento vertical ascendente
  part.x += p.sin(p.frameCount * 2 + part.y * 3) * 0.4; // Oscilação horizontal
  part.opacity -= 1.8;
  if (part.y < 10 || part.opacity <= 0) { // Reciclagem no topo
    part.y = p.random(80, 100); part.x = p.random(20, 80); part.opacity = p.random(180, 255);
  }
}
```

#### 3. Rotação Tridimensional da Moeda
```javascript
p.translate(50, 50);
let coinWidth = 36 * p.cos(angle); // Escala horizontal cossinoidal simula giro 3D
p.fill(255, 215, 0); p.stroke(218, 165, 32); p.strokeWeight(1.5);
p.ellipse(0, 0, coinWidth, 36);

if (p.abs(coinWidth) > 8) { // Cifrão visível apenas com a moeda de frente
  p.noStroke(); p.fill(139, 90, 0); p.textSize(16); p.textStyle(p.BOLD);
  p.textAlign(p.CENTER, p.CENTER); p.text('$', 0, -1);
}
angle += 3.5;
```
<br>

---

## 7. Novos Componentes e Adequação ao Feedback

&emsp;Com base nas sessões de acompanhamento e feedbacks recebidos sobre usabilidade e clareza da plataforma, a interface do protótipo foi refinada e novos componentes foram implementados no front-end para otimizar os fluxos de trabalho e sanar as dúvidas apontadas:

* **Esclarecimento do Fluxo de Ajuste do Algoritmo:** Para solucionar a dúvida sobre o momento e contexto em que os ajustes de calibragem ocorrem, eliminamos a exibição do modal secundário na tela de execução. O acionamento do card tracejado azul (`.advanced-modal-trigger`) agora redireciona o analista diretamente à aba de "Ajustes", deixando claro que essa configuração precede a execução. Também incorporamos um componente de acordeão explicativo (*"▶ Parâmetros avançados (calibragem do algoritmo e balança de decisão)"*) para guiar o usuário de forma intuitiva.
* **Apresentação de Dados Detalhados na Tela de Resultados:** Para responder à necessidade de dados parciais adicionais que apoiem a análise de crédito antes da exportação, integramos um modal contendo uma tabela interativa contendo dados de clientes da carteira (exibindo ID anônimo, limite sugerido em múltiplos de R$50, probabilidade de inadimplência e rentabilidade esperada).
* **Detalhamento de Cenários Salvos:** Ajustamos a tela de cenários para permitir a consulta aos detalhes específicos de cada cenário cadastrado. Criamos um modal de detalhes (`details-modal`) padronizado que exibe os parâmetros de entrada e os indicadores parciais de produção para que o analista tenha dados históricos de apoio antes de selecionar cenários para comparação direta.
* **Clareza e Contexto na Tela de Ajustes:** Para dar maior clareza às variáveis de decisão na aba de Ajustes, adicionamos unidades de medida explícitas (porcentagem `%`, multiplicadores e valores em R$) ao lado de cada controle deslizante (slider) e inserimos textos de apoio que especificam o contexto de uso das métricas na otimização.

<br>

<div align="center">
  <!-- Insira a imagem das modificações/novos componentes no src abaixo -->
  <img src="../../assets/novos_componentes.png" alt="Novos Componentes e Adequação ao Feedback" style="max-width:100%; height:auto; border: 1px solid #E2E8F0; border-radius: 8px;">
  <br>
  <sub>Figura: Adequação da interface do front-end com base nos feedbacks recebidos</sub>
</div>
<br>