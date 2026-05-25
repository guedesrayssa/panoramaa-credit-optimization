import React from 'react';
// Force Vite HMR reload
import './Resultados.css';

function Resultados() {
  return (
    <div className="resultados-container">
      {/* Success banner card */}
      <div className="results-success-card">
        <div className="results-success-circle">
          ✓
        </div>
        <div className="results-success-info">
          <h3 className="results-success-title">Carteira aprovada para exportação</h3>
          <p className="results-success-desc">Ambos os tetos de inadimplência foram respeitados pelo modelo.</p>
        </div>
      </div>

      {/* KPI Section */}
      <div className="results-kpi-grid">
        {/* KPI 1: Clientes Aprovados */}
        <div className="results-kpi-card blue-accent">
          <span className="results-kpi-label">Clientes aprovados</span>
          <p className="results-kpi-value">31.204</p>
          <span className="results-kpi-subtext">de 47.832 elegíveis · Volume: R$ 106,7M</span>
        </div>

        {/* KPI 2: Rentabilidade Esperada */}
        <div className="results-kpi-card cyan-accent">
          <span className="results-kpi-label">Rentabilidade esperada</span>
          <p className="results-kpi-value">R$ 2,84M</p>
          <span className="results-kpi-subtext">Limite médio: R$ 3.420 por cliente</span>
        </div>
      </div>

      {/* Export Section Box */}
      <div className="export-card">
        <h4 className="export-card-title">Exportar resultados</h4>
        <div className="export-buttons-group">
          <button 
            type="button" 
            className="btn-export cyan"
            onClick={() => alert('Baixando base de resultados em formato CSV...')}
          >
            ↓ Baixar CSV
          </button>
          
          <button 
            type="button" 
            className="btn-export outline"
            onClick={() => alert('Exportando planilha de resultados para o Excel (XLSX)...')}
          >
            ↓ Baixar Excel
          </button>
          
          <button 
            type="button" 
            className="btn-export outline"
            onClick={() => alert('Cenário salvo nos registros do banco.')}
          >
            Salvar como cenário
          </button>
          
          <button 
            type="button" 
            className="btn-export navy"
            onClick={() => alert('Carregando comparador lateral de cenários...')}
          >
            Comparar cenários
          </button>
        </div>
      </div>

      {/* Footer Text Link Strip */}
      <button 
        type="button"
        className="results-footer-link"
        onClick={() => alert('Exibindo tabela de limites detalhada de todos os clientes...')}
      >
        Ver tabela completa de limites sugeridos (31.204 linhas) →
      </button>
    </div>
  );
}

export default Resultados;
