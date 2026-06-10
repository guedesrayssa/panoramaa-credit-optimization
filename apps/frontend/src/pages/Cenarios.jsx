import { useEffect, useState } from 'react';
import { api } from '../services/api';
import './Cenarios.css';

const INITIAL_CENARIOS = [
  {
    id: 'base',
    title: 'Cenário Base M3',
    date: '02/05/2026 · 14:32',
    status: 'success',
    kpis: {
      aprovados: '31.204',
      aprovadosNum: 31204,
      inadimplencia: '6,4%',
      inadimplenciaNum: 6.4,
      inadimplenciaFin: '5,8%',
      inadimplenciaFinNum: 5.8,
      rentabilidade: 'R$ 2,84M',
      rentabilidadeNum: 2.84,
      limiteMedio: 'R$ 3.420',
      limiteMedioNum: 3420
    }
  },
  {
    id: 'conservador',
    title: 'Cenário Conservador M3',
    date: '02/05/2026 · 11:15',
    status: 'success',
    kpis: {
      aprovados: '28.940',
      aprovadosNum: 28940,
      inadimplencia: '5,1%',
      inadimplenciaNum: 5.1,
      inadimplenciaFin: '4,7%',
      inadimplenciaFinNum: 4.7,
      rentabilidade: 'R$ 2,21M',
      rentabilidadeNum: 2.21,
      limiteMedio: 'R$ 3.120',
      limiteMedioNum: 3120
    }
  },
  {
    id: 'agressivo',
    title: 'Cenário Agressivo M2',
    date: '01/05/2026 · 16:48',
    status: 'success',
    kpis: {
      aprovados: '35.412',
      aprovadosNum: 35412,
      inadimplencia: '8,9%',
      inadimplenciaNum: 8.9,
      inadimplenciaFin: '7,6%',
      inadimplenciaFinNum: 7.6,
      rentabilidade: 'R$ 3,12M',
      rentabilidadeNum: 3.12,
      limiteMedio: 'R$ 3.850',
      limiteMedioNum: 3850
    }
  }
];

// TODO: replace with real user ID from auth context
const HARDCODED_USER_ID = 1;

function Cenarios({ setActiveTab }) {
  const [scenarios, setScenarios] = useState(INITIAL_CENARIOS);
  const [selectedIds, setSelectedIds] = useState(['base', 'conservador']);
  const [view, setView] = useState('list'); // 'list' or 'compare'
  const [detailScenario, setDetailScenario] = useState(null); // scenario selected to view details
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setLoading(true);
    api.get(`/executions?usuario_id=${HARDCODED_USER_ID}&limit=50`)
      .then((executions) => {
        const concluded = executions.filter((e) => e.status === 'concluida');
        if (concluded.length === 0) return;

        const mapped = concluded.map((e) => ({
          id: String(e.execucao_id),
          title: e.base_origem || `Execução #${e.execucao_id}`,
          date: e.timestamp_inicio
            ? new Date(e.timestamp_inicio).toLocaleString('pt-BR')
            : '-',
          status: 'success',
          kpis: {
            aprovados: (e.num_clientes_aprovados || 0).toLocaleString('pt-BR'),
            aprovadosNum: e.num_clientes_aprovados || 0,
            inadimplencia: '-',
            inadimplenciaNum: 0,
            inadimplenciaFin: '-',
            inadimplenciaFinNum: 0,
            rentabilidade: e.lucro_total_realizado
              ? `R$ ${(Number(e.lucro_total_realizado) / 1_000_000).toFixed(2).replace('.', ',')}M`
              : '-',
            rentabilidadeNum: e.lucro_total_realizado ? Number(e.lucro_total_realizado) / 1_000_000 : 0,
            limiteMedio: '-',
            limiteMedioNum: 0,
          },
        }));

        setScenarios(mapped);
        if (mapped.length >= 2) {
          setSelectedIds([mapped[0].id, mapped[1].id]);
        } else if (mapped.length === 1) {
          setSelectedIds([mapped[0].id]);
        }
      })
      .catch(() => {
        // Keep hardcoded mock data as fallback
      })
      .finally(() => setLoading(false));
  }, []);

  const handleCardClick = (id) => {
    if (selectedIds.includes(id)) {
      if (selectedIds.length > 1) {
        setSelectedIds(selectedIds.filter(x => x !== id));
      }
    } else {
      if (selectedIds.length < 2) {
        setSelectedIds([...selectedIds, id]);
      } else {
        setSelectedIds([selectedIds[1], id]);
      }
    }
  };

  const getSelectedScenarios = () => {
    return scenarios.filter(s => selectedIds.includes(s.id));
  };

  const selectedScenarios = getSelectedScenarios();

  // Dynamic trade-off message generator
  const getTradeOffText = () => {
    if (selectedScenarios.length !== 2) return '';
    const [s1, s2] = selectedScenarios;
    
    const r1 = s1.kpis.rentabilidadeNum;
    const r2 = s2.kpis.rentabilidadeNum;
    
    const higherRent = r1 > r2 ? s1 : s2;
    
    const diffRent = Math.abs(r1 - r2);
    // Format profit difference
    const diffRentStr = diffRent >= 1 
      ? `R$${diffRent.toFixed(2).replace('.', ',')}M` 
      : `R$${Math.round(diffRent * 1000)}K`;
      
    const i1 = s1.kpis.inadimplenciaNum;
    const i2 = s2.kpis.inadimplenciaNum;
    
    const lowerRisk = i1 < i2 ? s1 : s2;
    
    const diffRisk = Math.abs(i1 - i2);
    const diffRiskStr = `${diffRisk.toFixed(1).replace('.', ',')} p.p.`;
    
    const name1 = higherRent.title.replace('Cenário ', '').split(' ')[0]; // e.g., "Base"
    const name2 = lowerRisk.title.replace('Cenário ', '').split(' ')[0]; // e.g., "Conservador"
    
    return `${name1} rende ${diffRentStr} a mais. ${name2} reduz risco em ${diffRiskStr}. A escolha depende do apetite de risco do ciclo.`;
  };

  if (view === 'compare' && selectedScenarios.length === 2) {
    const [s1, s2] = selectedScenarios;

    return (
      <div className="cenarios-container">
        {/* Comparison Header */}
        <div className="compare-header">
          <h3 className="compare-page-title">Qual cenário adotar?</h3>
          <p className="compare-page-subtitle">Melhor resultado por linha está em destaque</p>
        </div>

        {/* Comparison Table Container */}
        <div className="compare-card-body">
          <table className="compare-data-table">
            <thead>
              <tr>
                <th style={{ width: '34%', textAlign: 'left', paddingLeft: '32px' }}>Métrica</th>
                <th style={{ width: '33%', textAlign: 'center' }}>{s1.title}</th>
                <th style={{ width: '33%', textAlign: 'center' }}>{s2.title}</th>
              </tr>
            </thead>
            <tbody>
              {/* Row 1: Clientes Aprovados */}
              <tr>
                <td className="metric-name-cell">Clientes aprovados</td>
                <td className="text-center">
                  {s1.kpis.aprovadosNum > s2.kpis.aprovadosNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.aprovados}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.aprovados}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.aprovadosNum > s1.kpis.aprovadosNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.aprovados}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.aprovados}</span>
                  )}
                </td>
              </tr>

              {/* Row 2: Inadimplência Física */}
              <tr>
                <td className="metric-name-cell">Inadimplência Física</td>
                <td className="text-center">
                  {s1.kpis.inadimplenciaNum < s2.kpis.inadimplenciaNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.inadimplencia}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.inadimplencia}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.inadimplenciaNum < s1.kpis.inadimplenciaNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.inadimplencia}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.inadimplencia}</span>
                  )}
                </td>
              </tr>

              {/* Row 3: Inadimplência Financeira */}
              <tr>
                <td className="metric-name-cell">Inadimplência Financeira</td>
                <td className="text-center">
                  {s1.kpis.inadimplenciaFinNum < s2.kpis.inadimplenciaFinNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.inadimplenciaFin}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.inadimplenciaFin}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.inadimplenciaFinNum < s1.kpis.inadimplenciaFinNum ? (
                    <div className="compare-pill purple-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.inadimplenciaFin}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.inadimplenciaFin}</span>
                  )}
                </td>
              </tr>

              {/* Row 4: Rentabilidade Esperada */}
              <tr>
                <td className="metric-name-cell">Rentabilidade esperada</td>
                <td className="text-center">
                  {s1.kpis.rentabilidadeNum > s2.kpis.rentabilidadeNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.rentabilidade}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.rentabilidade}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.rentabilidadeNum > s1.kpis.rentabilidadeNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.rentabilidade}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.rentabilidade}</span>
                  )}
                </td>
              </tr>

              {/* Row 5: Metas de produção atingidas */}
              <tr>
                <td className="metric-name-cell">Metas de produção atingidas?</td>
                <td className="text-center success-check-cell">
                  <svg width="14" height="12" viewBox="0 0 14 12" fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '6px' }}>
                    <polyline points="2 6 5 9 12 2"/>
                  </svg>
                  Sim
                </td>
                <td className="text-center success-check-cell">
                  <svg width="14" height="12" viewBox="0 0 14 12" fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '6px' }}>
                    <polyline points="2 6 5 9 12 2"/>
                  </svg>
                  Sim
                </td>
              </tr>

              {/* Row 6: Tetos de inadimplência respeitados */}
              <tr>
                <td className="metric-name-cell">Tetos de inadimplência respeitados?</td>
                <td className="text-center success-check-cell">
                  <svg width="14" height="12" viewBox="0 0 14 12" fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '6px' }}>
                    <polyline points="2 6 5 9 12 2"/>
                  </svg>
                  Sim
                </td>
                <td className="text-center success-check-cell">
                  <svg width="14" height="12" viewBox="0 0 14 12" fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '6px' }}>
                    <polyline points="2 6 5 9 12 2"/>
                  </svg>
                  Sim
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Trade-off alert strip */}
        <div className="trade-off-alert-strip">
          {getTradeOffText()}
        </div>

        {/* Footer Actions */}
        <div className="compare-view-footer">
          <button 
            type="button" 
            className="btn-back-to-cenarios"
            onClick={() => setView('list')}
          >
            ← Voltar aos cenários
          </button>
          
          <button 
            type="button" 
            className="btn-export-comparison"
            onClick={() => alert('Exportando relatório comparativo...')}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Exportar comparação
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="cenarios-container">
      {/* Header Row */}
      <div className="cenarios-header-row">
        <h3 className="cenarios-page-title">Selecione 2 cenários para comparar</h3>
        <button 
          type="button" 
          className="btn-novo-cenario"
          onClick={() => setActiveTab('executar')}
        >
          + Novo cenário
        </button>
      </div>

      {loading && <p style={{ color: '#64748B' }}>Carregando cenários...</p>}

      {/* Scenarios List */}
      <div className="cenarios-list">
        {!loading && scenarios.length === 0 && (
          <p style={{ color: '#64748B' }}>Nenhum cenário concluído encontrado.</p>
        )}
        {scenarios.map((c) => {
          const isSelected = selectedIds.includes(c.id);

          return (
            <div 
              key={c.id} 
              className={`cenario-card ${isSelected ? 'selected' : ''}`}
              onClick={() => handleCardClick(c.id)}
            >
              {/* Checkbox Column */}
              <div className="cenario-card-checkbox-wrapper">
                <div className={`cenario-checkbox ${isSelected ? 'checked' : ''}`}>
                  {isSelected && (
                    <svg width="14" height="10" viewBox="0 0 14 10" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 5L5 9L13 1" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  )}
                </div>
              </div>

              {/* Content Column */}
              <div className="cenario-card-content">
                <div className="cenario-card-header">
                  <div className="cenario-card-title-group">
                    <h4 className="cenario-card-title">{c.title}</h4>
                    <span className="cenario-card-date">{c.date}</span>
                  </div>
                  <span className="cenario-badge success">
                    Sucesso
                  </span>
                </div>

                <div className="cenario-card-kpis">
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Clientes aprovados</span>
                    <span className="cenario-kpi-value">{c.kpis.aprovados}</span>
                  </div>
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Prob. de Inadimplência Física</span>
                    <span className="cenario-kpi-value">{c.kpis.inadimplencia}</span>
                  </div>
                  <div className="cenario-kpi-col">
                    <span className="cenario-kpi-label">Rentabilidade</span>
                    <span className="cenario-kpi-value highlight-green">{c.kpis.rentabilidade}</span>
                  </div>
                </div>

                {/* Details Button Row */}
                <div className="cenario-card-footer-details">
                  <button
                    type="button"
                    className="btn-ver-detalhes-cenario"
                    onClick={(e) => {
                      e.stopPropagation(); // prevent card selection toggle
                      setDetailScenario(c);
                    }}
                  >
                    🔍 Ver detalhes do cenário
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Bottom Action Group */}
      <div className="cenarios-action-footer">
        <button 
          type="button" 
          className="btn-comparar-cenarios"
          disabled={selectedIds.length !== 2}
          onClick={() => setView('compare')}
        >
          Comparar {selectedIds.length} {selectedIds.length === 1 ? 'cenário selecionado' : 'cenários selecionados'} →
        </button>
      </div>

      {/* Single Scenario Detail Modal */}
      {detailScenario && (
        <div className="details-modal-overlay" onClick={() => setDetailScenario(null)}>
          <div className="details-modal-container" onClick={(e) => e.stopPropagation()}>
            <header className="details-modal-header">
              <div className="details-modal-title-wrapper">
                <h3 className="details-modal-title">Detalhes do {detailScenario.title}</h3>
                <p className="details-modal-subtitle">Execução realizada em {detailScenario.date}</p>
              </div>
              <button 
                type="button" 
                className="details-modal-close-btn" 
                onClick={() => setDetailScenario(null)}
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </header>

            <div className="details-modal-content">
              <div className="details-grid">
                <div className="details-section-box">
                  <h4>Parâmetros de Entrada</h4>
                  <ul className="details-list-bullets">
                    <li><strong>Taxa de Interchange (r):</strong> 1,75%</li>
                    <li><strong>LGD (Perda em Default):</strong> 80,0%</li>
                    <li><strong>Safra de Referência:</strong> M3</li>
                  </ul>
                </div>
                <div className="details-section-box">
                  <h4>Restrições & Metas</h4>
                  <ul className="details-list-bullets">
                    <li><strong>Teto de Inadimplência Física:</strong> {detailScenario.id === 'conservador' ? '5,5%' : '7,0%'}</li>
                    <li><strong>Teto de Inadimplência Financeira:</strong> {detailScenario.id === 'conservador' ? '5,0%' : '6,0%'}</li>
                    <li><strong>Status da Execução:</strong> Aprovada</li>
                  </ul>
                </div>
              </div>
              
              <div className="details-metrics-summary">
                <h4>Resumo das Métricas da Carteira</h4>
                <div className="details-kpi-grid-mini">
                  <div className="mini-kpi">
                    <span>Aprovados</span>
                    <strong>{detailScenario.kpis.aprovados}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Inadimplência Física</span>
                    <strong>{detailScenario.kpis.inadimplencia}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Inadimplência Financeira</span>
                    <strong>{detailScenario.kpis.inadimplenciaFin}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Rentabilidade</span>
                    <strong style={{ color: '#059669' }}>{detailScenario.kpis.rentabilidade}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Limite Médio</span>
                    <strong>{detailScenario.kpis.limiteMedio}</strong>
                  </div>
                </div>
              </div>
            </div>

            <footer className="details-modal-footer">
              <button 
                type="button" 
                className="btn-details-modal-close" 
                onClick={() => setDetailScenario(null)}
              >
                Fechar Detalhes
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

export default Cenarios;
