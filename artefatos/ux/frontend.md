# Protótipo do Front-End Implementado

<div align="center">
    <img src="../../assets/Thumbnail2.png" alt="Capa do Protótipo PANorama" style="max-width:400px;height:auto;">
</div>
<div align="center">
    <br>
    <sub>Figura 1: Capa do protótipo front-end implementado. Fonte: Autoria própria (2026).</sub>
</div>
<br>

O front-end da aplicação PANorama foi desenvolvido em React utilizando o bundler Vite para otimizar o desenvolvimento local e a compilação dos arquivos estáticos. A interface implementa o padrão visual do Banco Pan e organiza os fluxos principais de uso do protótipo: autenticação, visão geral, execução do modelo, resultados, comparação de cenários e visualização do algoritmo.

O código-fonte do front-end está localizado na pasta [apps/frontend/](../../apps/frontend/).

---

## Sumário

1. [Mapa do Fluxo Atual](#mapa-do-fluxo-atual)
2. [Pré-requisitos](#pré-requisitos)
3. [Como Executar o Projeto](#como-executar-o-projeto)

---

## Mapa do Fluxo Atual

O fluxo atual do protótipo é controlado principalmente pelo componente `App.jsx`, que mantém os estados globais de sessão, página ativa e CSV selecionado. A navegação interna acontece por abas via `activeTab`, enquanto os modais são renderizados localmente nas telas de Resultados e Cenários.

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

## Pré-requisitos

Antes de iniciar o projeto, certifique-se de ter instalado em sua máquina:

1. Node.js, preferencialmente na versão 18.0.0 ou superior.
2. npm, gerenciador de pacotes nativo do Node.js.

---

## Como Executar o Projeto

Siga os passos abaixo no terminal do seu sistema operacional ou no terminal integrado do VS Code.

### 1. Navegar até o diretório do front-end

```bash
cd apps/frontend
```

### 2. Instalar as dependências

```bash
npm install
```

### 3. Iniciar o servidor de desenvolvimento

```bash
npm run dev
```

Por padrão, a aplicação estará disponível no endereço [http://localhost:5173](http://localhost:5173).

### 4. Compilar para produção

```bash
npm run build
```

Os arquivos compilados serão salvos no diretório autogerado `apps/frontend/dist/`.

### 5. Pré-visualizar a build de produção

```bash
npm run preview
```
q