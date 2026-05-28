import React, { useState } from 'react';

function Cenarios() {
  const [selected, setSelected] = useState([]);
  
  const savedCenarios = [
    { id: 'cen_01', nome: 'Cenário Conservador - Meta Risco M3', data: '19/05/2026 15:30', aprovados: '42.100', inadFisica: '2,90%', rentabilidade: 'R$ 2,80M', status: 'Aprovado' },
    { id: 'cen_02', nome: 'Cenário Moderado - Safra Principal', data: '19/05/2026 15:45', aprovados: '47.832', inadFisica: '3,42%', rentabilidade: 'R$ 3,15M', status: 'Aprovado' },
    { id: 'cen_03', nome: 'Cenário Agressivo - Teste Alavancagem', data: '19/05/2026 16:00', aprovados: '51.900', inadFisica: '8,15%', rentabilidade: 'R$ 3,45M', status: 'Reprovado' },
  ];

  const handleSelect = (id) => {
    if (selected.includes(id)) {
      setSelected(selected.filter(item => item !== id));
    } else {
      if (selected.length < 2) {
        setSelected([...selected, id]);
      } else {
        alert('Selecione no máximo 2 cenários para comparação.');
      }
    }
  };

  return (
    <div style={{ width: '100%', maxWidth: '900px', fontFamily: 'Inter, sans-serif' }}>
      <h3 style={{ margin: '0 0 8px 0', color: '#0F172A' }}>Cenários Salvos</h3>
      <p style={{ color: '#64748B', fontSize: '0.9rem', margin: '0 0 24px 0', lineHeight: '1.5' }}>
        Selecione exatamente **2 cenários** utilizando as caixas de seleção para compará-los lado a lado.
      </p>

      {/* Scenarios Table */}
      <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E8F0', borderRadius: '12px', overflow: 'hidden', boxShadow: '0 2px 4px rgba(0,0,0,0.01)', marginBottom: '32px' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ backgroundColor: '#F8FAFC', borderBottom: '1px solid #E2E8F0' }}>
              <th style={{ padding: '16px', width: '40px' }}></th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Cenário</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Data Criação</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Aprovados</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Inad. Física</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Retorno</th>
              <th style={{ padding: '16px', color: '#475569', fontWeight: '600' }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {savedCenarios.map((c) => (
              <tr key={c.id} style={{ borderBottom: '1px solid #F1F5F9', backgroundColor: selected.includes(c.id) ? '#F0F9FF' : 'transparent' }}>
                <td style={{ padding: '16px', textAlign: 'center' }}>
                  <input
                    type="checkbox"
                    checked={selected.includes(c.id)}
                    onChange={() => handleSelect(c.id)}
                    style={{ accentColor: '#00A3E0', cursor: 'pointer', width: '16px', height: '16px' }}
                  />
                </td>
                <td style={{ padding: '16px', color: '#0F172A', fontWeight: '600' }}>{c.nome}</td>
                <td style={{ padding: '16px', color: '#64748B' }}>{c.data}</td>
                <td style={{ padding: '16px', color: '#334155' }}>{c.aprovados}</td>
                <td style={{ padding: '16px', color: '#334155' }}>{c.inadFisica}</td>
                <td style={{ padding: '16px', color: '#00A3E0', fontWeight: '700' }}>{c.rentabilidade}</td>
                <td style={{ padding: '16px' }}>
                  <span style={{
                    padding: '4px 8px',
                    borderRadius: '4px',
                    backgroundColor: c.status === 'Aprovado' ? '#ECFDF5' : '#FEF2F2',
                    color: c.status === 'Aprovado' ? '#059669' : '#EF4444',
                    fontSize: '0.75rem',
                    fontWeight: '700'
                  }}>
                    {c.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Comparison Drawer / Summary */}
      {selected.length === 2 && (
        <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #00A3E0', borderRadius: '16px', padding: '24px', boxShadow: '0 4px 12px rgba(0, 163, 224, 0.1)', animation: 'slideUp 0.3s ease' }}>
          <h4 style={{ margin: '0 0 16px 0', color: '#00133D', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ fontSize: '1.25rem' }}>&#x2605;</span>
            Comparativo de Cenários
          </h4>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
            {selected.map((id, index) => {
              const cen = savedCenarios.find(item => item.id === id);
              return (
                <div key={id} style={{ border: '1px solid #E2E8F0', padding: '16px', borderRadius: '8px' }}>
                  <span style={{ fontSize: '0.8rem', fontWeight: 'bold', color: '#00A3E0' }}>CENÁRIO {index + 1}</span>
                  <h5 style={{ margin: '4px 0 12px 0', fontSize: '0.95rem', color: '#0F172A' }}>{cen.nome}</h5>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.85rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}><span style={{ color: '#64748B' }}>Aprovados:</span><span style={{ fontWeight: '600' }}>{cen.aprovados}</span></div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}><span style={{ color: '#64748B' }}>Inadimplência:</span><span style={{ fontWeight: '600' }}>{cen.inadFisica}</span></div>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}><span style={{ color: '#64748B' }}>Retorno Estimado:</span><span style={{ fontWeight: '600', color: '#00A3E0' }}>{cen.rentabilidade}</span></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default Cenarios;
