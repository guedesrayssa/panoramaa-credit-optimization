import { useState } from 'react';
import Layout from './components/Layout';
import Inicio from './pages/Inicio';
import Executar from './pages/Executar';
import Resultados from './pages/Resultados';
import Cenarios from './pages/Cenarios';
import Ajustes from './pages/Ajustes';
import Login from './pages/Login';
import Signup from './pages/Signup';
import { clearAuthSession, restoreAuthSession } from './services/auth';
import './App.css';

function App() {
  const [authSession, setAuthSession] = useState(() => restoreAuthSession());
  const [authPage, setAuthPage] = useState('login');
  const [activeTab, setActiveTab] = useState('inicio');
  const [selectedCsv, setSelectedCsv] = useState('base_ref_M3_v2.csv');
  const [isCsvUploaded, setIsCsvUploaded] = useState(false);
  const [lastExecutionId, setLastExecutionId] = useState(null);
  const [lastFile, setLastFile] = useState(null);
  const currentUser = authSession?.user ?? null;
  const [csvOptions, setCsvOptions] = useState([
    { value: 'base_ref_M1_v2.csv', label: 'Safra M1 - CSV' },
    { value: 'base_ref_M2_v2.csv', label: 'Safra M2 - CSV' },
    { value: 'base_ref_M3_v2.csv', label: 'Safra M3 - CSV' },
  ]);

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
            uploadedFile={lastFile}
            selectedCsv={selectedCsv}
          />
        );
      case 'resultados':
        return <Resultados setActiveTab={setActiveTab} executionId={lastExecutionId} user={currentUser} />;
      case 'cenarios':
        return <Cenarios setActiveTab={setActiveTab} user={currentUser} />;
      case 'ajustes':
        return <Ajustes />;
      default:
        return <Inicio setActiveTab={setActiveTab} user={currentUser} />;
    }
  };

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
