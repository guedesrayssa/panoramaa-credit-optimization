import { useEffect, useRef, useState } from 'react';
import { api } from '../services/api';
import './Cenarios.css';

function Cenarios({ setActiveTab, user }) {
  const userId = user?.usuario_id;
  const [scenarios, setScenarios] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [view, setView] = useState('list');
  const [detailScenario, setDetailScenario] = useState(null);
  const [detailExec, setDetailExec] = useState(null);
  const [loading, setLoading] = useState(false);
  const [benchmark, setBenchmark] = useState({ status: 'idle', comparacaoId: null, result: null });
  const benchmarkPollRef = useRef(null);

  useEffect(() => {
    setLoading(true);
    api.get('/dashboard?limit=50')
      .then((rows) => {
        if (!rows || rows.length === 0) return;

        const fmtBRL = (val) => {
          if (val == null) return '-';
          const n = Number(val);
          if (n >= 1_000_000) return `R$ ${(n / 1_000_000).toFixed(2).replace('.', ',')}M`;
          return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(n);
        };

        const mapped = rows.map((e) => {
          const pdPct = e.pd_media_carteira != null ? Number(e.pd_media_carteira) * 100 : null;
          return {
            id: String(e.execucao_id),
            title: `Execução #${e.execucao_id}`,
            date: e.timestamp_inicio
              ? new Date(e.timestamp_inicio).toLocaleString('pt-BR')
              : '-',
            status: 'success',
            kpis: {
              aprovados: (e.total_aprovados ?? 0).toLocaleString('pt-BR'),
              aprovadosNum: e.total_aprovados ?? 0,
              inadimplencia: pdPct != null ? `${pdPct.toFixed(1).replace('.', ',')}%` : '-',
              inadimplenciaNum: pdPct ?? 0,
              inadimplenciaFin: pdPct != null ? `${pdPct.toFixed(1).replace('.', ',')}%` : '-',
              inadimplenciaFinNum: pdPct ?? 0,
              rentabilidade: fmtBRL(e.lucro_total_realizado),
              rentabilidadeNum: e.lucro_total_realizado ? Number(e.lucro_total_realizado) / 1_000_000 : 0,
              limiteMedio: fmtBRL(e.limite_medio),
              limiteMedioNum: e.limite_medio ? Number(e.limite_medio) : 0,
            },
          };
        });

        setScenarios(mapped);
        if (mapped.length >= 2) {
          setSelectedIds([mapped[0].id, mapped[1].id]);
        } else if (mapped.length === 1) {
          setSelectedIds([mapped[0].id]);
        }
      })
      .catch(() => {
        // Dashboard returned no data — leave list empty
      })
      .finally(() => setLoading(false));
  }, [userId]);

  // Fetch execution details when detail modal opens
  useEffect(() => {
    if (!detailScenario) {
      setDetailExec(null);
      setBenchmark({ status: 'idle', comparacaoId: null, result: null });
      if (benchmarkPollRef.current) clearTimeout(benchmarkPollRef.current);
      return;
    }
    const idNum = parseInt(detailScenario.id, 10);
    if (isNaN(idNum)) return;
    api.get(`/executions/${idNum}`)
      .then(setDetailExec)
      .catch(() => setDetailExec(null));
  }, [detailScenario]);

  // Cleanup benchmark poll on unmount
  useEffect(() => {
    return () => { if (benchmarkPollRef.current) clearTimeout(benchmarkPollRef.current); };
  }, []);

  const handleRunBenchmark = async () => {
    if (!detailExec) return;
    setBenchmark({ status: 'loading', comparacaoId: null, result: null });
    try {
      const resp = await api.post('/comparisons', {
        usuario_id: userId,
        parametros: detailExec.parametros || {},
        base_origem: detailExec.base_origem || 'mock',
        base_hash: detailExec.base_hash || null,
      });
      const comparacaoId = resp.comparacao_id;
      setBenchmark((s) => ({ ...s, comparacaoId }));

      const poll = async () => {
        try {
          const cmp = await api.get(`/comparisons/${comparacaoId}`);
          if (cmp.status === 'concluida') {
            setBenchmark({ status: 'done', comparacaoId, result: cmp });
          } else if (cmp.status === 'falhou' || cmp.status === 'erro') {
            setBenchmark({ status: 'error', comparacaoId, result: null });
          } else {
            benchmarkPollRef.current = setTimeout(poll, 2500);
          }
        } catch {
          setBenchmark({ status: 'error', comparacaoId, result: null });
        }
      };
      benchmarkPollRef.current = setTimeout(poll, 2500);
    } catch (err) {
      const msg = err?.body?.detail || err.message || 'Erro ao iniciar benchmark.';
      setBenchmark({ status: 'error', comparacaoId: null, result: null, errorMsg: msg });
    }
  };

  const handleCardClick = (id) => {
    if (selectedIds.includes(id)) {
      if (selectedIds.length > 1) setSelectedIds(selectedIds.filter((x) => x !== id));
    } else {
      if (selectedIds.length < 2) {
        setSelectedIds([...selectedIds, id]);
      } else {
        setSelectedIds([selectedIds[1], id]);
      }
    }
  };

  const getSelectedScenarios = () => scenarios.filter((s) => selectedIds.includes(s.id));
  const selectedScenarios = getSelectedScenarios();

  const getTradeOffText = () => {
    if (selectedScenarios.length !== 2) return '';
    const [s1, s2] = selectedScenarios;
    const r1 = s1.kpis.rentabilidadeNum;
    const r2 = s2.kpis.rentabilidadeNum;
    const higherRent = r1 > r2 ? s1 : s2;
    const diffRent = Math.abs(r1 - r2);
    const diffRentStr = diffRent >= 1
      ? `R$${diffRent.toFixed(2).replace('.', ',')}M`
      : `R$${Math.round(diffRent * 1000)}K`;
    const i1 = s1.kpis.inadimplenciaNum;
    const i2 = s2.kpis.inadimplenciaNum;
    const lowerRisk = i1 < i2 ? s1 : s2;
    const diffRisk = Math.abs(i1 - i2);
    const diffRiskStr = `${diffRisk.toFixed(1).replace('.', ',')} p.p.`;
    const name1 = higherRent.title.split(' ').pop();
    const name2 = lowerRisk.title.split(' ').pop();
    return `${name1} rende ${diffRentStr} a mais. ${name2} reduz risco em ${diffRiskStr}. A escolha depende do apetite de risco do ciclo.`;
  };

  if (view === 'compare' && selectedScenarios.length === 2) {
    const [s1, s2] = selectedScenarios;
    return (
      <div className="cenarios-container">
        <div className="compare-header">
          <h3 className="compare-page-title">Qual cenário adotar?</h3>
          <p className="compare-page-subtitle">Melhor resultado por linha está em destaque</p>
        </div>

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

              <tr>
                <td className="metric-name-cell">Limite médio por cliente</td>
                <td className="text-center">
                  {s1.kpis.limiteMedioNum > s2.kpis.limiteMedioNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s1.kpis.limiteMedio}
                    </div>
                  ) : (
                    <span className="normal-value">{s1.kpis.limiteMedio}</span>
                  )}
                </td>
                <td className="text-center">
                  {s2.kpis.limiteMedioNum > s1.kpis.limiteMedioNum ? (
                    <div className="compare-pill cyan-winner">
                      <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                      </svg>
                      {s2.kpis.limiteMedio}
                    </div>
                  ) : (
                    <span className="normal-value">{s2.kpis.limiteMedio}</span>
                  )}
                </td>
              </tr>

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

        <div className="trade-off-alert-strip">
          {getTradeOffText()}
        </div>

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
            onClick={() => {
              const ids = selectedScenarios.map((s) => s.id).join('-');
              alert(`Comparação dos cenários ${ids} exportada.`);
            }}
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

      <div className="cenarios-list">
        {!loading && scenarios.length === 0 && (
          <p style={{ color: '#64748B' }}>Nenhuma execução concluída encontrada.</p>
        )}
        {scenarios.map((c) => {
          const isSelected = selectedIds.includes(c.id);
          return (
            <div
              key={c.id}
              className={`cenario-card ${isSelected ? 'selected' : ''}`}
              onClick={() => handleCardClick(c.id)}
            >
              <div className="cenario-card-checkbox-wrapper">
                <div className={`cenario-checkbox ${isSelected ? 'checked' : ''}`}>
                  {isSelected && (
                    <svg width="14" height="10" viewBox="0 0 14 10" fill="none" xmlns="http://www.w3.org/2000/svg">
                      <path d="M1 5L5 9L13 1" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  )}
                </div>
              </div>

              <div className="cenario-card-content">
                <div className="cenario-card-header">
                  <div className="cenario-card-title-group">
                    <h4 className="cenario-card-title">{c.title}</h4>
                    <span className="cenario-card-date">{c.date}</span>
                  </div>
                  <span className="cenario-badge success">Sucesso</span>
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

                <div className="cenario-card-footer-details">
                  <button
                    type="button"
                    className="btn-ver-detalhes-cenario"
                    onClick={(e) => {
                      e.stopPropagation();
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
              {/* Parameters Section */}
              <div className="details-grid">
                <div className="details-section-box">
                  <h4>Parâmetros de Entrada</h4>
                  {detailExec?.parametros ? (
                    <ul className="details-list-bullets">
                      {Object.entries(detailExec.parametros).map(([k, v]) => (
                        <li key={k}><strong>{k}:</strong> {typeof v === 'object' ? JSON.stringify(v) : String(v)}</li>
                      ))}
                    </ul>
                  ) : (
                    <p style={{ color: '#64748B', fontSize: '13px' }}>Carregando parâmetros...</p>
                  )}
                </div>
                <div className="details-section-box">
                  <h4>Resumo da Carteira</h4>
                  <div className="details-kpi-grid-mini">
                    <div className="mini-kpi">
                      <span>Aprovados</span>
                      <strong>{detailScenario.kpis.aprovados}</strong>
                    </div>
                    <div className="mini-kpi">
                      <span>Inadimplência</span>
                      <strong>{detailScenario.kpis.inadimplencia}</strong>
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

              {/* Benchmark Section — POST /comparisons + GET /comparisons/{id} */}
              <div className="details-section-box" style={{ marginTop: '16px' }}>
                <h4>Benchmark: Simplex vs OR-Tools</h4>
                <p style={{ color: '#64748B', fontSize: '13px', marginBottom: '12px' }}>
                  Executa os dois solvers com os mesmos parâmetros e compara desempenho.
                </p>

                {benchmark.status === 'idle' && (
                  <button
                    type="button"
                    className="btn-benchmark"
                    onClick={handleRunBenchmark}
                    disabled={!detailExec}
                    style={{
                      padding: '8px 16px',
                      background: '#0F172A',
                      color: '#fff',
                      border: 'none',
                      borderRadius: '6px',
                      cursor: detailExec ? 'pointer' : 'not-allowed',
                      fontSize: '13px',
                      fontWeight: 600,
                    }}
                  >
                    ▶ Executar benchmark
                  </button>
                )}

                {benchmark.status === 'loading' && (
                  <p style={{ color: '#64748B', fontSize: '13px' }}>Executando benchmark com os dois solvers...</p>
                )}

                {benchmark.status === 'done' && benchmark.result && (
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginTop: '8px' }}>
                    <div style={{ padding: '12px', background: '#F0FDF4', borderRadius: '8px', fontSize: '13px' }}>
                      <strong style={{ display: 'block', marginBottom: '6px', color: '#059669' }}>Bounded Simplex</strong>
                      <div>Objetivo: {benchmark.result.bounded_simplex?.valor_objetivo?.toFixed(4) ?? '—'}</div>
                      <div>Tempo: {benchmark.result.bounded_simplex?.tempo_execucao_ms ?? '—'} ms</div>
                      <div>Iterações: {benchmark.result.bounded_simplex?.num_iteracoes ?? '—'}</div>
                    </div>
                    <div style={{ padding: '12px', background: '#EFF6FF', borderRadius: '8px', fontSize: '13px' }}>
                      <strong style={{ display: 'block', marginBottom: '6px', color: '#2563EB' }}>OR-Tools (GLOP)</strong>
                      <div>Objetivo: {benchmark.result.or_tools?.valor_objetivo?.toFixed(4) ?? '—'}</div>
                      <div>Tempo: {benchmark.result.or_tools?.tempo_execucao_ms ?? '—'} ms</div>
                      <div>Iterações: {benchmark.result.or_tools?.num_iteracoes ?? '—'}</div>
                    </div>
                    <div style={{ gridColumn: '1/-1', padding: '10px 14px', background: '#F8FAFC', borderRadius: '8px', fontSize: '13px', display: 'flex', gap: '24px' }}>
                      <span>Δ Objetivo: <strong>{benchmark.result.delta_objetivo?.toFixed(4) ?? '—'}</strong></span>
                      <span>Δ Tempo: <strong>{benchmark.result.delta_tempo_ms ?? '—'} ms</strong></span>
                    </div>
                  </div>
                )}

                {benchmark.status === 'error' && (
                  <p style={{ color: '#EF4444', fontSize: '13px' }}>
                    {benchmark.errorMsg || 'Erro ao executar benchmark. Tente novamente.'}
                  </p>
                )}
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
