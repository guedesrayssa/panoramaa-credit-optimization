/**
 * @file Componente raiz e roteador de telas da aplicação.
 *
 * Responsável por:
 * - Controlar a sessão de autenticação (login/signup vs. workspace logado)
 * - Manter o estado global compartilhado entre páginas (aba ativa, base CSV
 *   selecionada, parâmetros do modelo, última execução e comparações)
 * - Carregar os parâmetros padrão do solver ao autenticar
 * - Renderizar a página correspondente à aba ativa dentro do Layout
 */
import { useState, useEffect } from 'react';
import Layout from './components/Layout';
import Inicio from './pages/Inicio';
import Executar from './pages/Executar';
import Resultados from './pages/Resultados';
import Cenarios from './pages/Cenarios';
import Ajustes from './pages/Ajustes';
import Login from './pages/Login';
import Signup from './pages/Signup';
import { clearAuthSession, restoreAuthSession } from './services/auth';
import { api } from './services/api';
import './App.css';

/**
 * Componente raiz da aplicação.
 *
 * Decide entre renderizar as telas de autenticação (quando não há usuário
 * logado) ou o workspace principal dentro do Layout. Centraliza o estado
 * compartilhado entre as páginas e os callbacks de navegação/upload.
 *
 * @returns {JSX.Element} A árvore da aplicação (autenticação ou workspace).
 */
function App() {
  const [authSession, setAuthSession] = useState(() => restoreAuthSession());
  const [authPage, setAuthPage] = useState('login');
  const [activeTab, setActiveTab] = useState('inicio');
  const [selectedCsv, setSelectedCsv] = useState('mock');
  const [isCsvUploaded, setIsCsvUploaded] = useState(false);
  const [lastExecutionId, setLastExecutionId] = useState(null);
  const [lastFile, setLastFile] = useState(null);
  const [executionComparisons, setExecutionComparisons] = useState(() => {
    try { return JSON.parse(localStorage.getItem('executionComparisons') || '{}'); }
    catch { return {}; }
  });
  const currentUser = authSession?.user ?? null;
  const [csvOptions, setCsvOptions] = useState([
    { value: 'mock', label: 'Base simulada (padrão)' },
  ]);

  const [sharedParams, setSharedParams] = useState({
    inadFisica: '',
    inadFinanceira: '',
    lgd: '',
    interchange: '1.75',
    utilizacao: '75',
    limMin: '200',
    minClientes: '',
    minVolume: '',
  });

  useEffect(() => {
    if (!currentUser) return;
    api.get('/optimize/defaults')
      .then((defaults) => {
        setSharedParams({
          inadFisica: (defaults.pd_ref * 100).toFixed(2),
          inadFinanceira: (defaults.pd_fin_ref * 100).toFixed(2),
          lgd: (defaults.lgd * 100).toFixed(2),
          interchange: (defaults.r * 100).toFixed(3),
          utilizacao: (defaults.u * 100).toFixed(2),
          limMin: defaults.l_min.toString(),
        });
      })
      .catch(() => {});
  }, [currentUser]);

  /**
   * Registra uma base CSV recém-enviada e a torna a base selecionada.
   *
   * Marca o upload como concluído, guarda o objeto File (quando aplicável) e
   * adiciona a base à lista de opções caso ainda não exista.
   *
   * @param {string} fileName - Nome do arquivo/base enviado.
   * @param {File} file - Objeto File enviado (ou outro valor, ignorado se não for File).
   * @returns {void}
   */
  const handleUploadSuccess = (fileName, file) => {
    setIsCsvUploaded(true);
    setLastFile(file instanceof File ? file : null);
    setCsvOptions((prev) => {
      if (prev.some((opt) => opt.value === fileName)) return prev;
      return [...prev, { value: fileName, label: `${fileName} (Custom)` }];
    });
    setSelectedCsv(fileName);
  };

  // Se o usuário não estiver logado, renderiza as telas de autenticação
  if (!currentUser) {
    if (authPage === 'login') {
      return (
        <Login 
          onLogin={(session) => {
            setAuthSession(session);
            setActiveTab('inicio');
            setAuthPage('login');
          }} 
          onNavigateToSignup={() => setAuthPage('signup')} 
        />
      );
    } else {
      return (
        <Signup 
          onLogin={(session) => {
            setAuthSession(session);
            setActiveTab('inicio');
            setAuthPage('login');
          }} 
          onNavigateToLogin={() => setAuthPage('login')} 
        />
      );
    }
  }

  /**
   * Seleciona e renderiza a página correspondente à aba ativa.
   *
   * @returns {JSX.Element} A página a ser exibida dentro do Layout.
   */
  // Render the selected view inside the layout template
  const renderContent = () => {
    switch (activeTab) {
      case 'inicio':
        return <Inicio setActiveTab={setActiveTab} user={currentUser} />;
      case 'executar':
        return (
          <Executar
            setActiveTab={setActiveTab}
            user={currentUser}
            onExecutionComplete={(id) => setLastExecutionId(id)}
            onComparisonCreated={(execId, cmpId) => {
              setExecutionComparisons((prev) => {
                const next = { ...prev, [String(execId)]: cmpId };
                localStorage.setItem('executionComparisons', JSON.stringify(next));
                return next;
              });
            }}
            uploadedFile={lastFile}
            selectedCsv={selectedCsv}
            sharedParams={sharedParams}
            onSharedParamsChange={setSharedParams}
          />
        );
      case 'resultados':
        return <Resultados setActiveTab={setActiveTab} executionId={lastExecutionId} user={currentUser} />;
      case 'cenarios':
        return <Cenarios setActiveTab={setActiveTab} user={currentUser} executionComparisons={executionComparisons} />;
      case 'ajustes':
        return <Ajustes params={sharedParams} onParamsChange={setSharedParams} />;
      default:
        return <Inicio setActiveTab={setActiveTab} user={currentUser} />;
    }
  };

  /**
   * Encerra a sessão do usuário e retorna à tela de login.
   *
   * @returns {void}
   */
  const handleLogout = () => {
    clearAuthSession();
    setAuthSession(null);
    setAuthPage('login');
  };

  return (
    <>
      <Layout 
        activeTab={activeTab} 
        setActiveTab={setActiveTab} 
        user={currentUser} 
        onLogout={handleLogout}
        csvOptions={csvOptions}
        selectedCsv={selectedCsv}
        onSelectedCsvChange={setSelectedCsv}
        isCsvUploaded={isCsvUploaded}
        onUploadSuccess={handleUploadSuccess}
      >
        {renderContent()}
      </Layout>
    </>
  );
}

export default App;
