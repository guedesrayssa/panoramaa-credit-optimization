import React, { useState } from 'react';

function Executar() {
  const [step, setStep] = useState(1);
  const [inadFisica, setInadFisica] = useState(8.0);
  const [inadFinanceira, setInadFinanceira] = useState(2.0);
  const [lgd, setLgd] = useState(80);

  const [minClientes, setMinClientes] = useState(1000);
  const [minVolume, setMinVolume] = useState(5000000);

  return (
    <div style={{ width: '100%', maxWidth: '800px', fontFamily: 'Inter, sans-serif' }}>
      {/* Steps Indicator */}
      <div style={{ display: 'flex', gap: '16px', marginBottom: '32px', borderBottom: '1px solid #E2E8F0', paddingBottom: '16px' }}>
        <div style={{ fontWeight: step === 1 ? '700' : '400', color: step === 1 ? '#00A3E0' : '#64748B', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ display: 'inline-flex', width: '24px', height: '24px', borderRadius: '50%', backgroundColor: step === 1 ? '#00A3E0' : '#E2E8F0', color: step === 1 ? '#FFF' : '#64748B', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', fontWeight: 'bold' }}>1</span>
          Critérios de Risco
        </div>
        <div style={{ color: '#E2E8F0' }}>&rarr;</div>
        <div style={{ fontWeight: step === 2 ? '700' : '400', color: step === 2 ? '#00A3E0' : '#64748B', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ display: 'inline-flex', width: '24px', height: '24px', borderRadius: '50%', backgroundColor: step === 2 ? '#00A3E0' : '#E2E8F0', color: step === 2 ? '#FFF' : '#64748B', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', fontWeight: 'bold' }}>2</span>
          Metas de Produção
        </div>
      </div>

      {/* Step Contents */}
      <div style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E8F0', borderRadius: '16px', padding: '32px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.02)', marginBottom: '24px' }}>
        {step === 1 ? (
          <div>
            <h3 style={{ margin: '0 0 8px 0', color: '#0F172A' }}>Parâmetros de Risco</h3>
            <p style={{ color: '#64748B', fontSize: '0.9rem', margin: '0 0 24px 0', lineHeight: '1.5' }}>Defina os limites de inadimplência aceitáveis para a carteira otimizada.</p>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Teto de Inadimplência Física: {inadFisica}%</label>
                <input type="range" min="1" max="20" step="0.5" value={inadFisica} onChange={(e) => setInadFisica(parseFloat(e.target.value))} style={{ width: '100%', accentColor: '#00A3E0' }} />
              </div>
              
              <div>
                <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Teto de Inadimplência Financeira (R$): {inadFinanceira}%</label>
                <input type="range" min="0.5" max="10" step="0.1" value={inadFinanceira} onChange={(e) => setInadFinanceira(parseFloat(e.target.value))} style={{ width: '100%', accentColor: '#00A3E0' }} />
              </div>

              <div>
                <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>LGD (Loss Given Default): {lgd}%</label>
                <input type="range" min="50" max="100" step="5" value={lgd} onChange={(e) => setLgd(parseInt(e.target.value))} style={{ width: '100%', accentColor: '#00A3E0' }} />
              </div>
            </div>
          </div>
        ) : (
          <div>
            <h3 style={{ margin: '0 0 8px 0', color: '#0F172A' }}>Metas de Produção</h3>
            <p style={{ color: '#64748B', fontSize: '0.9rem', margin: '0 0 24px 0', lineHeight: '1.5' }}>Defina o volume financeiro e o volume de clientes desejados para a rodada.</p>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              <div>
                <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Mínimo de Clientes Aprovados</label>
                <input type="number" value={minClientes} onChange={(e) => setMinClientes(parseInt(e.target.value))} style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #CBD5E1', fontSize: '0.95rem' }} />
              </div>

              <div>
                <label style={{ display: 'block', fontWeight: '600', fontSize: '0.875rem', marginBottom: '8px', color: '#1E293B' }}>Volume Financeiro Mínimo Ofertado (R$)</label>
                <input type="number" value={minVolume} onChange={(e) => setMinVolume(parseInt(e.target.value))} style={{ width: '100%', padding: '10px', borderRadius: '8px', border: '1px solid #CBD5E1', fontSize: '0.95rem' }} />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Buttons */}
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        {step === 2 && (
          <button type="button" onClick={() => setStep(1)} style={{ padding: '12px 24px', borderRadius: '8px', border: '1px solid #CBD5E1', backgroundColor: '#FFF', fontWeight: '600', cursor: 'pointer' }}>Voltar</button>
        )}
        <div style={{ marginLeft: 'auto' }}>
          {step === 1 ? (
            <button type="button" onClick={() => setStep(2)} style={{ padding: '12px 24px', borderRadius: '8px', border: 'none', backgroundColor: '#00A3E0', color: '#FFF', fontWeight: '600', cursor: 'pointer' }}>Avançar</button>
          ) : (
            <button type="button" onClick={() => alert('Executando Simplex matemático de Otimização...')} style={{ padding: '12px 24px', borderRadius: '8px', border: 'none', backgroundColor: '#00A3E0', color: '#FFF', fontWeight: '600', cursor: 'pointer', boxShadow: '0 4px 12px rgba(0, 163, 224, 0.25)' }}>Executar Solver</button>
          )}
        </div>
      </div>
    </div>
  );
}

export default Executar;
