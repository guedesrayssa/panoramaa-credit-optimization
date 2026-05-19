import React, { useState } from 'react';

function Ajustes() {
  const [interchange, setInterchange] = useState(1.75);
  const [utilizacao, setUtilizacao] = useState(75);
  const [limMin, setLimMin] = useState(200);
  const [limMax, setLimMax] = useState(25000);

  return (
    <div style={{ width: '100%', maxWidth: '800px', fontFamily: 'Inter, sans-serif' }}>
      <h3 style={{ margin: '0 0 8px 0', color: '#0F172A' }}>Ajustes no Algoritmo</h3>
      <p style={{ color: '#64748B', fontSize: '0.9rem', margin: '0 0 24px 0', lineHeight: '1.5' }}>
        Calibre os multiplicadores de alavancagem financeira, taxas de utilização e parâmetros operacionais do solver linear.
      </p>

      {/* Settings Form */}
      <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E8F0', borderRadius: '16px', padding: '32px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.02)', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        <div>
          <label style={{ display: 'flex', justifyContent: 'space-between', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>
            <span>Taxa de Interchange Mensal (r)</span>
            <span style={{ color: '#00A3E0' }}>{interchange}%</span>
          </label>
          <input
            type="range"
            min="0.5"
            max="3"
            step="0.05"
            value={interchange}
            onChange={(e) => setInterchange(parseFloat(e.target.value))}
            style={{ width: '100%', accentColor: '#00A3E0' }}
          />
          <span style={{ fontSize: '0.75rem', color: '#94A3B8', marginTop: '4px', display: 'block' }}>Taxa cobrada nas transações do cartão de crédito (padrão: 1,75%).</span>
        </div>

        <div>
          <label style={{ display: 'flex', justifyContent: 'space-between', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>
            <span>Taxa de Utilização Média (u)</span>
            <span style={{ color: '#00A3E0' }}>{utilizacao}%</span>
          </label>
          <input
            type="range"
            min="10"
            max="100"
            step="5"
            value={utilizacao}
            onChange={(e) => setUtilizacao(parseInt(e.target.value))}
            style={{ width: '100%', accentColor: '#00A3E0' }}
          />
          <span style={{ fontSize: '0.75rem', color: '#94A3B8', marginTop: '4px', display: 'block' }}>Percentual médio do limite que o cliente utiliza mensalmente (padrão: 75%).</span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
          <div>
            <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Piso Operacional do Limite (L_min)</label>
            <input
              type="number"
              value={limMin}
              onChange={(e) => setLimMin(parseInt(e.target.value))}
              style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #CBD5E1', fontSize: '0.95rem' }}
            />
          </div>
          <div>
            <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Teto Regulatório do Limite (L_max)</label>
            <input
              type="number"
              value={limMax}
              onChange={(e) => setLimMax(parseInt(e.target.value))}
              style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #CBD5E1', fontSize: '0.95rem' }}
            />
          </div>
        </div>

        {/* Balance graphic representation */}
        <div style={{ padding: '20px', backgroundColor: '#F8FAFC', borderRadius: '12px', border: '1px solid #E2E8F0', marginTop: '12px' }}>
          <h5 style={{ margin: '0 0 8px 0', color: '#1E293B' }}>Balança de Otimização</h5>
          <p style={{ margin: '0 0 12px 0', color: '#64748B', fontSize: '0.775rem', lineHeight: '1.4' }}>
            Ajustar o interchange e a utilização altera o retorno esperado do banco (pi_unit = T * r * u - PD * LGD). 
            Se a rentabilidade líquida estimada se tornar negativa, o cliente é automaticamente desqualificado pelo solver.
          </p>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '0.85rem', fontWeight: '600' }}>
            <span style={{ color: '#059669' }}>Retorno (T * r * u) = {(12 * (interchange/100) * (utilizacao/100) * 100).toFixed(2)}%</span>
            <span style={{ color: '#64748B' }}>vs</span>
            <span style={{ color: '#EF4444' }}>Perda de Default (PD * LGD)</span>
          </div>
        </div>
      </div>

      <button
        type="button"
        onClick={() => alert('Parâmetros salvos com sucesso!')}
        style={{ marginTop: '24px', padding: '12px 24px', borderRadius: '8px', border: 'none', backgroundColor: '#00A3E0', color: '#FFF', fontWeight: '600', cursor: 'pointer', boxShadow: '0 4px 12px rgba(0, 163, 224, 0.25)' }}
      >
        Salvar Configurações Avançadas
      </button>
    </div>
  );
}

export default Ajustes;
