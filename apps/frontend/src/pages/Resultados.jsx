import React, { useState } from 'react';
import './Resultados.css';

// Mock list of 30 clients for the modal table
const MOCK_CLIENTS = [
  { id: 'CLI-8402', nome: 'Ana Carolina Silva', renda: 8500, score: 820, limiteAtual: 2500, limiteSugerido: 4500, status: 'Aprovado' },
  { id: 'CLI-1948', nome: 'Carlos Eduardo Souza', renda: 12000, score: 910, limiteAtual: 5000, limiteSugerido: 9000, status: 'Aprovado' },
  { id: 'CLI-5573', nome: 'Mariana Oliveira Reis', renda: 4200, score: 680, limiteAtual: 1500, limiteSugerido: 2200, status: 'Aprovado' },
  { id: 'CLI-2391', nome: 'Felipe Santos Almeida', renda: 6800, score: 740, limiteAtual: 2000, limiteSugerido: 3500, status: 'Aprovado' },
  { id: 'CLI-9104', nome: 'Juliana Costa Ferreira', renda: 15500, score: 940, limiteAtual: 8000, limiteSugerido: 13000, status: 'Aprovado' },
  { id: 'CLI-3342', nome: 'Gustavo Barbosa Lima', renda: 3500, score: 610, limiteAtual: 1000, limiteSugerido: 1200, status: 'Aprovado' },
  { id: 'CLI-7721', nome: 'Beatriz Martins Rocha', renda: 9200, score: 850, limiteAtual: 3000, limiteSugerido: 5500, status: 'Aprovado' },
  { id: 'CLI-1049', nome: 'Rodrigo Araujo Pinto', renda: 18000, score: 890, limiteAtual: 7000, limiteSugerido: 12000, status: 'Aprovado' },
  { id: 'CLI-6682', nome: 'Gabriela Alves Mendes', renda: 5100, score: 710, limiteAtual: 1800, limiteSugerido: 2600, status: 'Aprovado' },
  { id: 'CLI-4493', nome: 'Lucas Ribeiro Gomes', renda: 7300, score: 770, limiteAtual: 2200, limiteSugerido: 4000, status: 'Aprovado' },
  { id: 'CLI-1284', nome: 'Camila Fonseca Dias', renda: 14000, score: 920, limiteAtual: 6000, limiteSugerido: 10000, status: 'Aprovado' },
  { id: 'CLI-5509', nome: 'Thiago Nogueira Cruz', renda: 4800, score: 650, limiteAtual: 1200, limiteSugerido: 1800, status: 'Aprovado' },
  { id: 'CLI-9932', nome: 'Larissa Carvalho Mota', renda: 11000, score: 800, limiteAtual: 4000, limiteSugerido: 7000, status: 'Aprovado' },
  { id: 'CLI-2810', nome: 'Bruno Castro Cardoso', renda: 6000, score: 720, limiteAtual: 2000, limiteSugerido: 3000, status: 'Aprovado' },
  { id: 'CLI-8347', nome: 'Isabela Teixeira Vieira', renda: 16500, score: 960, limiteAtual: 9000, limiteSugerido: 15000, status: 'Aprovado' },
  { id: 'CLI-4029', nome: 'Rafael Correia Nascimento', renda: 8000, score: 790, limiteAtual: 3000, limiteSugerido: 5000, status: 'Aprovado' },
  { id: 'CLI-1736', nome: 'Letícia Cunha Guimarães', renda: 5500, score: 690, limiteAtual: 1700, limiteSugerido: 2500, status: 'Aprovado' },
  { id: 'CLI-6294', nome: 'Daniel Moreira Barbosa', renda: 13000, score: 870, limiteAtual: 5000, limiteSugerido: 9000, status: 'Aprovado' },
  { id: 'CLI-3810', nome: 'Amanda Ramos Figueiredo', renda: 3900, score: 630, limiteAtual: 1000, limiteSugerido: 1400, status: 'Aprovado' },
  { id: 'CLI-7492', nome: 'Leonardo Borges Machado', renda: 10500, score: 810, limiteAtual: 4500, limiteSugerido: 7500, status: 'Aprovado' },
  { id: 'CLI-5018', nome: 'Fernanda Rocha Santos', renda: 19500, score: 950, limiteAtual: 10000, limiteSugerido: 16500, status: 'Aprovado' },
  { id: 'CLI-9201', nome: 'Matheus Pereira Sousa', renda: 7600, score: 750, limiteAtual: 2500, limiteSugerido: 4200, status: 'Aprovado' },
  { id: 'CLI-3104', nome: 'Renata Lima Fonseca', renda: 4500, score: 660, limiteAtual: 1300, limiteSugerido: 2000, status: 'Aprovado' },
  { id: 'CLI-8123', nome: 'Alexandre Neves Costa', renda: 12500, score: 880, limiteAtual: 5500, limiteSugerido: 9500, status: 'Aprovado' },
  { id: 'CLI-4952', nome: 'Vanessa Silva Azevedo', renda: 8200, score: 830, limiteAtual: 3000, limiteSugerido: 5000, status: 'Aprovado' },
  { id: 'CLI-6029', nome: 'Ricardo Marques Melo', renda: 15000, score: 900, limiteAtual: 7500, limiteSugerido: 12000, status: 'Aprovado' },
  { id: 'CLI-7301', nome: 'Patrícia Duarte Campos', renda: 6300, score: 700, limiteAtual: 2000, limiteSugerido: 3000, status: 'Aprovado' },
  { id: 'CLI-2094', nome: 'Felipe Cardoso Martins', renda: 9800, score: 840, limiteAtual: 3500, limiteSugerido: 6000, status: 'Aprovado' },
  { id: 'CLI-8472', nome: 'Bianca Goulart Freitas', renda: 5200, score: 670, limiteAtual: 1600, limiteSugerido: 2400, status: 'Aprovado' },
  { id: 'CLI-1304', nome: 'Marcelo Pires Nogueira', renda: 22000, score: 970, limiteAtual: 12000, limiteSugerido: 20000, status: 'Aprovado' }
];

function Resultados({ setActiveTab }) {
  const [isModalOpen, setIsModalOpen] = useState(false);

  const formatCurrency = (val) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(val);
  };

  return (
    <div className="resultados-container">
      {/* Success banner card */}
      <div className="results-success-card">
        <div className="results-success-circle">
          <svg width="28" height="20" viewBox="0 0 28 20" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M2 10L10 18L26 2" stroke="#10B981" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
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
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Baixar CSV
          </button>
          
          <button 
            type="button" 
            className="btn-export outline"
            onClick={() => alert('Exportando planilha de resultados para o Excel (XLSX)...')}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" className="btn-icon">
              <path d="M12 5v14M19 12l-7 7-7-7"/>
            </svg>
            Baixar Excel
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
            onClick={() => setActiveTab('cenarios')}
          >
            Comparar cenários
          </button>
        </div>
      </div>

      {/* Footer Text Link Strip */}
      <button 
        type="button"
        className="results-footer-link"
        onClick={() => setIsModalOpen(true)}
      >
        <span>Ver tabela completa de limites sugeridos (31.204 linhas)</span>
        <span className="results-footer-link-arrow">→</span>
      </button>

      {/* Tabela Completa Modal */}
      {isModalOpen && (
        <div className="results-modal-overlay" onClick={() => setIsModalOpen(false)}>
          <div className="results-modal-container" onClick={(e) => e.stopPropagation()}>
            <header className="results-modal-header">
              <div className="results-modal-title-wrapper">
                <h3 className="results-modal-title">Tabela Completa de Limites</h3>
                <p className="results-modal-subtitle">Exibindo demonstração com 30 de 31.204 clientes com limites sugeridos</p>
              </div>
              <button 
                type="button" 
                className="results-modal-close-btn" 
                onClick={() => setIsModalOpen(false)}
                title="Fechar"
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="18" y1="6" x2="6" y2="18"></line>
                  <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
              </button>
            </header>

            <div className="results-modal-content">
              <div className="results-table-container">
                <table className="results-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Nome do Cliente</th>
                      <th className="text-right">Renda Mensal</th>
                      <th className="text-right">Score</th>
                      <th className="text-right">Limite Atual</th>
                      <th className="text-right">Limite Sugerido</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {MOCK_CLIENTS.map((client) => (
                      <tr key={client.id}>
                        <td style={{ fontWeight: 600, color: '#0F172A' }}>{client.id}</td>
                        <td style={{ fontWeight: 500 }}>{client.nome}</td>
                        <td className="text-right">{formatCurrency(client.renda)}</td>
                        <td className="text-right" style={{ fontWeight: 600 }}>{client.score}</td>
                        <td className="text-right">{formatCurrency(client.limiteAtual)}</td>
                        <td className="text-right" style={{ fontWeight: 600, color: '#00A3E0' }}>{formatCurrency(client.limiteSugerido)}</td>
                        <td>
                          <span className="badge badge-success">
                            {client.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <footer className="results-modal-footer">
              <button 
                type="button" 
                className="btn-modal-close" 
                onClick={() => setIsModalOpen(false)}
              >
                Fechar
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

export default Resultados;
