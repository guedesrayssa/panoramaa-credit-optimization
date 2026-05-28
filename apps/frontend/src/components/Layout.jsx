import Sidebar from './Sidebar';
import './Layout.css';

function Layout({ activeTab, setActiveTab, user, onLogout, csvOptions, selectedCsv, onSelectedCsvChange, children }) {
  // Map internal tab keys to clean user-facing titles
  const pageTitles = {
    inicio: 'Início',
    executar: 'Nova Execução',
    resultados: 'Resultados',
    cenarios: 'Comparar Cenários',
    ajustes: 'Visualização do Algoritmo',
  };

  return (
    <div className="panorama-layout">
      {/* Navigation Sidebar */}
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} user={user} onLogout={onLogout} />

      {/* Main Workspace Area */}
      <main className="panorama-workspace">
        {/* Upper Workspace Header */}
        <header className="workspace-header">
          <h2 className="workspace-title">{pageTitles[activeTab]}</h2>
          <div className="header-actions">
            <label className="csv-select-wrapper">
              <span className="csv-select-label">Modelo</span>
              <select
                className="csv-select"
                value={selectedCsv}
                onChange={(event) => onSelectedCsvChange(event.target.value)}
                aria-label="Selecionar CSV da safra"
              >
                {csvOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>
          </div>
        </header>

        {/* Dynamic Page Content */}
        <section className="workspace-content">
          {children}
        </section>
      </main>
    </div>
  );
}

export default Layout;
