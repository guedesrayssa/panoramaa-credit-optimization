import React, { useState } from 'react';
import Layout from './components/Layout';
import Inicio from './pages/Inicio';
import Executar from './pages/Executar';
import Resultados from './pages/Resultados';
import Cenarios from './pages/Cenarios';
import Ajustes from './pages/Ajustes';
import Login from './pages/Login';
import Signup from './pages/Signup';
import './App.css';

function App() {
  const [currentUser, setCurrentUser] = useState(null);
  const [authPage, setAuthPage] = useState('login');
  const [activeTab, setActiveTab] = useState('inicio');

  // Se o usuário não estiver logado, renderiza as telas de autenticação
  if (!currentUser) {
    if (authPage === 'login') {
      return (
        <Login 
          onLogin={(user) => {
            setCurrentUser(user);
            setActiveTab('inicio');
          }} 
          onNavigateToSignup={() => setAuthPage('signup')} 
        />
      );
    } else {
      return (
        <Signup 
          onLogin={(user) => {
            setCurrentUser(user);
            setActiveTab('inicio');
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
        return <Executar setActiveTab={setActiveTab} />;
      case 'resultados':
        return <Resultados setActiveTab={setActiveTab} />;
      case 'cenarios':
        return <Cenarios setActiveTab={setActiveTab} user={currentUser} />;
      case 'ajustes':
        return <Ajustes />;
      default:
        return <Inicio setActiveTab={setActiveTab} user={currentUser} />;
    }
  };

  const handleLogout = () => {
    setCurrentUser(null);
    setAuthPage('login');
  };

  return (
    <Layout activeTab={activeTab} setActiveTab={setActiveTab} user={currentUser} onLogout={handleLogout}>
      {renderContent()}
    </Layout>
  );
}

export default App;
