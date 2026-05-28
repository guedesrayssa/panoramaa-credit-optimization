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

```mermaid
flowchart LR
    Browser["Navegador"] --> Vite["Vite Dev Server / Build"]
    Vite --> Main["main.jsx<br/>React StrictMode"]
    Main --> App["App.jsx<br/>estado central"]

    App --> AuthGate{"currentUser existe?"}

    AuthGate -- "não" --> AuthFlow["Fluxo de autenticação"]
    AuthFlow --> Login["Login.jsx<br/>email, senha, erro"]
    AuthFlow --> Signup["Signup.jsx<br/>cadastro, confirmação de senha"]
    Login --> LocalStorageRead["localStorage<br/>panorama_users"]
    Signup --> LocalStorageWrite["localStorage<br/>salva usuário"]
    Login -- "onLogin(user)" --> App
    Signup -- "onLogin(user)" --> App

    AuthGate -- "sim" --> Layout["Layout.jsx<br/>template da aplicação"]
    Layout --> Header["Header<br/>título da tela + dropdown Modelo"]
    Header --> CsvState["selectedCsv<br/>M1, M2 ou M3 CSV"]
    Layout --> Sidebar["Sidebar.jsx<br/>menu lateral + logout"]
    Sidebar --> ActiveTab["setActiveTab(tab)"]
    ActiveTab --> RouterSwitch["renderContent()<br/>switch por activeTab"]

    RouterSwitch --> Inicio["Inicio.jsx<br/>dashboard e KPIs mockados"]
    RouterSwitch --> Executar["Executar.jsx<br/>formulário em 2 etapas"]
    RouterSwitch --> Resultados["Resultados.jsx<br/>KPIs, exportações e tabela"]
    RouterSwitch --> Cenarios["Cenarios.jsx<br/>lista, seleção e comparação"]
    RouterSwitch --> Ajustes["Ajustes.jsx<br/>simulador de sensibilidade"]

    Inicio --> QuickActions["Cards de acesso rápido"]
    QuickActions --> Executar
    QuickActions --> Resultados
    QuickActions --> Cenarios

    Executar --> StepOne["Etapa 1<br/>parâmetros de risco"]
    StepOne --> AdvancedParams["Accordion<br/>parâmetros avançados"]
    StepOne --> StepTwo["Etapa 2<br/>metas de produção"]
    StepTwo --> Loading["Estado isLoading<br/>progresso simulado"]
    Loading --> P5["p5.js via CDN<br/>animação no canvas"]
    Loading -- "progress = 100" --> Resultados

    Resultados --> ExportAlerts["alert()<br/>CSV, Excel e salvar cenário"]
    Resultados --> ResultsModal{"isModalOpen?"}
    ResultsModal -- "sim" --> TableModal["Modal de Resultados<br/>30 clientes mockados"]
    TableModal --> ResultsTable["Tabela completa<br/>renda, score e limite sugerido"]
    Resultados --> Cenarios

    Cenarios --> ScenarioList["Lista de cenários<br/>INITIAL_CENARIOS"]
    ScenarioList --> SelectionState["selectedIds<br/>até 2 cenários"]
    SelectionState --> CompareView["view = compare<br/>tabela comparativa"]
    ScenarioList --> ScenarioModal{"detailScenario?"}
    ScenarioModal -- "sim" --> DetailModal["Modal de Detalhes do Cenário<br/>parâmetros, restrições e KPIs"]
    Cenarios --> Executar

    Ajustes --> Sliders["Sliders<br/>PD, propensão, capacidade, interchange, LGD"]
    Sliders --> Calc["Cálculo em tempo real<br/>retorno, perda, pi unitário"]
    Calc --> Bars["Barras horizontais<br/>balança de decisão"]

    Layout --> CssModules["CSS por tela/componente<br/>classes globais co-localizadas"]

    classDef tech fill:#E6F6FC,stroke:#00A3E0,color:#0F172A;
    classDef state fill:#FFF7ED,stroke:#F59E0B,color:#7C2D12;
    classDef screen fill:#F8FAFC,stroke:#94A3B8,color:#0F172A;
    classDef modal fill:#FDF2F8,stroke:#DB2777,color:#831843;

    class Browser,Vite,Main,P5,CssModules tech;
    class App,AuthGate,CsvState,ActiveTab,RouterSwitch,SelectionState,ResultsModal,ScenarioModal state;
    class Login,Signup,Layout,Sidebar,Header,Inicio,Executar,Resultados,Cenarios,Ajustes,StepOne,StepTwo,Loading,CompareView,Sliders,Calc,Bars screen;
    class TableModal,ResultsTable,DetailModal modal;
```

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