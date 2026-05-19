import React from 'react';

function Resultados() {
  // Mock results
  const metrics = [
    { label: 'Status da Carteira', value: 'APROVADA', isStatus: true, success: true },
    { label: 'Inadimplência Física Otimizada', value: '3,42%', status: 'Abaixo do teto (8%)', success: true },
    { label: 'Inadimplência Financeira Otimizada', value: '1,28%', status: 'Abaixo do teto (2%)', success: true },
    { label: 'Valor Objetivo (Retorno Otimizado)', value: 'R$ 3.154.834,25', success: true },
  ];

  const clients = [
    { token: '9232428', pd: '0.00%', score: '1.0', cap: 'R$ 3.150,00', lim: 'R$ 3.150,00', status: 'ACEITO' },
    { token: '1774166', pd: '0.00%', score: '1.0', cap: 'R$ 350,00', lim: 'R$ 350,00', status: 'ACEITO' },
    { token: '6436006', pd: '1.96%', score: '1.0', cap: 'R$ 2.975,00', lim: 'R$ 2.950,00', status: 'ACEITO' },
    { token: '1120970', pd: '0.00%', score: '1.0', cap: 'R$ 275,00', lim: 'R$ 250,00', status: 'ACEITO' },
    { token: '8825304', pd: '5.75%', score: '1.0', cap: 'R$ 5.350,00', lim: 'R$ 5.350,00', status: 'ACEITO' },
    { token: '7269150', pd: '0.00%', score: '1.0', cap: 'R$ 4.375,00', lim: 'R$ 4.350,00', status: 'ACEITO' },
  ];

  return (
    <div style={{ width: '100%', maxWidth: '1000px', fontFamily: 'Inter, sans-serif' }}>
      {/* Alert status banner */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', backgroundColor: '#ECFDF5', border: '1px solid #10B981', borderRadius: '12px', padding: '16px 24px', marginBottom: '24px' }}>
        <span style={{ fontSize: '1.5rem' }}>&check;</span>
        <div>
          <h4 style={{ margin: '0', color: '#065F46', fontWeight: '700' }}>Execução Concluída com Sucesso</h4>
          <p style={{ margin: '4px 0 0 0', color: '#047857', fontSize: '0.875rem' }}>Todas as restrições lineares e tetos de inadimplência da carteira foram respeitados pelo modelo matemático.</p>
        </div>
      </div>

      {/* Grid containing metrics */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '20px', marginBottom: '32px' }}>
        {metrics.map((m, idx) => (
          <div key={idx} style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E8F0', borderRadius: '12px', padding: '20px', boxShadow: '0 2px 4px rgba(0,0,0,0.01)' }}>
            <span style={{ fontSize: '0.75rem', fontWeight: '600', color: '#64748B', display: 'block', marginBottom: '8px', uppercase: 'true' }}>{m.label}</span>
            {m.isStatus ? (
              <span style={{ fontSize: '1.25rem', fontWeight: '800', color: '#10B981' }}>{m.value}</span>
            ) : (
              <span style={{ fontSize: '1.5rem', fontWeight: '800', color: '#0F172A' }}>{m.value}</span>
            )}
            {m.status && <span style={{ fontSize: '0.75rem', display: 'block', marginTop: '4px', color: '#059669', fontWeight: '500' }}>{m.status}</span>}
          </div>
        ))}
      </div>

      {/* Actions & Export Panel */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h4 style={{ margin: '0', color: '#1E293B' }}>Resultados Detalhados (Amostra)</h4>
        <button
          type="button"
          onClick={() => alert('Exportando resultados para CSV...')}
          style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', padding: '10px 20px', borderRadius: '8px', border: 'none', backgroundColor: '#00A3E0', color: '#FFF', fontWeight: '600', cursor: 'pointer', fontSize: '0.875rem' }}
        >
          Exportar Base (CSV)
        </button>
      </div>

      {/* Data Table */}
      <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E8F0', borderRadius: '12px', overflow: 'hidden', boxShadow: '0 2px 4px rgba(0,0,0,0.01)' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ backgroundColor: '#F8FAFC', borderBottom: '1px solid #E2E8F0' }}>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Token Cliente</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>PD Calibrada</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Score Propensão</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Capacidade</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Limite Sugerido</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {clients.map((c, idx) => (
              <tr key={idx} style={{ borderBottom: '1px solid #F1F5F9' }}>
                <td style={{ padding: '16px', color: '#334155', fontFamily: 'monospace', fontWeight: '600' }}>{c.token}</td>
                <td style={{ padding: '16px', color: '#334155' }}>{c.pd}</td>
                <td style={{ padding: '16px', color: '#334155' }}>{c.score}</td>
                <td style={{ padding: '16px', color: '#334155' }}>{c.cap}</td>
                <td style={{ padding: '16px', color: '#00A3E0', fontWeight: '700' }}>{c.lim}</td>
                <td style={{ padding: '16px' }}><span style={{ padding: '4px 8px', borderRadius: '4px', backgroundColor: '#ECFDF5', color: '#059669', fontSize: '0.75rem', fontWeight: '700' }}>{c.status}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Resultados;
