import React, { useState } from 'react';
import Layout from './components/Layout';
import Inicio from './pages/Inicio';
import Executar from './pages/Executar';
import Resultados from './pages/Resultados';
import Cenarios from './pages/Cenarios';
import Ajustes from './pages/Ajustes';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('inicio');

  // Render the selected view inside the layout template
  const renderContent = () => {
    switch (activeTab) {
      case 'inicio':
        return <Inicio setActiveTab={setActiveTab} />;
      case 'executar':
        return <Executar setActiveTab={setActiveTab} />;
      case 'resultados':
        return <Resultados setActiveTab={setActiveTab} />;
      case 'cenarios':
        return <Cenarios setActiveTab={setActiveTab} />;
      case 'ajustes':
        return <Ajustes />;
      default:
        return <Inicio setActiveTab={setActiveTab} />;
    }
  };

  return (
    <Layout activeTab={activeTab} setActiveTab={setActiveTab}>
      {renderContent()}
    </Layout>
  );
}

export default App;
