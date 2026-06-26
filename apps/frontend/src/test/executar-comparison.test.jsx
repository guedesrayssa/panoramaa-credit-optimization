/**
 * @file Testes da lógica de conclusão/comparação da página Executar.
 *
 * Verifica que, após concluir a execução, nenhuma comparação é disparada
 * automaticamente (a comparação passou a ser sob demanda na tela de Cenários),
 * que o solver escolhido é enviado no payload do run, e valida o formato das
 * chaves do mapa `executionComparisons` persistido em localStorage.
 *
 * Tests for the comparison-firing logic in Executar.
 *
 * Root causes fixed:
 *   1. React StrictMode double-invokes effects. isActiveRef ensures only the
 *      latest effect instance's poll is "live" — stale polls stop on cleanup.
 *   2. onExecutionComplete / setActiveTab were in the dep array, causing the
 *      effect to re-run (and reset the poller) whenever App.jsx re-rendered.
 *      Both callbacks are now held in refs; dep array is [isLoading, executionId, userId].
 *   3. primary_execucao_id is sent in the POST so the backend can deduplicate
 *      even if a second request somehow slips through.
 */

import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { render, act, fireEvent } from '@testing-library/react';
import React from 'react';

vi.mock('../services/api', () => ({
  api: {
    get: vi.fn(),
    post: vi.fn(),
    delete: vi.fn(),
    upload: vi.fn(),
  },
}));

import { api } from '../services/api';
import Executar from '../pages/Executar';

/**
 * Cria um conjunto padrão de props (com mocks) para renderizar `Executar`.
 *
 * @returns {Object} Props do componente, com callbacks mockados e parâmetros compartilhados.
 */
const defaultProps = () => ({
  setActiveTab: vi.fn(),
  onExecutionComplete: vi.fn(),
  onComparisonCreated: vi.fn(),
  user: { usuario_id: 1 },
  uploadedFile: null,
  selectedCsv: null,
  sharedParams: {
    inadFisica: '8',
    inadFinanceira: '2',
    lgd: '80',
    interchange: '1.75',
    utilizacao: '75',
    limMin: '200',
  },
  onSharedParamsChange: vi.fn(),
});

/**
 * Resolve todas as microtarefas pendentes (callbacks de Promise etc.).
 *
 * @returns {Promise<void>}
 */
// Resolve all pending microtasks (Promise callbacks etc.)
async function flush() {
  await act(async () => { await Promise.resolve(); });
}

/**
 * Avança os timers falsos e em seguida aplica as atualizações de estado do React.
 *
 * @param {number} [ms=0] - Quantidade de milissegundos a avançar.
 * @returns {Promise<void>}
 */
// Advance fake timers then flush React state updates
async function tick(ms = 0) {
  await act(() => { vi.advanceTimersByTime(ms); });
  await flush();
}

/**
 * Navega da etapa 1 para a etapa 2 do wizard e submete o formulário de execução.
 *
 * @param {Function} getByText - Query do Testing Library para localizar os botões por texto.
 * @returns {Promise<void>}
 */
// Navigate to step 2 and submit the form
async function submitExecution(getByText) {
  // Step 1 → step 2
  await act(() => { fireEvent.submit(getByText('Próximo →').closest('form')); });
  await flush();
  // Step 2 → submit
  await act(() => { fireEvent.submit(getByText('Executar Solver →').closest('form')); });
  await flush();
}

// ─── Tests ──────────────────────────────────────────────────────────────────

describe('Executar — comparison firing', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    localStorage.clear();

    api.post.mockImplementation((path) => {
      if (path === '/run') return Promise.resolve({ execucao_id: 99 });
      if (path === '/comparisons') return Promise.resolve({ comparacao_id: 7 });
      return Promise.resolve({});
    });
    api.get.mockImplementation((path) => {
      if (path === '/executions/99') return Promise.resolve({ status: 'concluida', task_id: 'abc' });
      return Promise.resolve({});
    });
  });

  afterEach(() => {
    vi.runAllTimers();
    vi.useRealTimers();
    vi.clearAllMocks();
  });

  // Cenário: ao concluir a execução, nenhuma comparação é disparada automaticamente
  // e o app navega para a aba de resultados.
  it('completes the execution WITHOUT firing an automatic comparison', async () => {
    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);

    await submitExecution(getByText);
    await tick(100);  // poll runs, GET /executions/99 -> concluida
    await tick(900);  // completion timeout (800ms) fires
    await flush();

    // A comparacao agora e sob demanda na tela de Cenarios — nada de auto-fire.
    const comparisonCalls = api.post.mock.calls.filter(c => c[0] === '/comparisons');
    expect(comparisonCalls).toHaveLength(0);
    expect(props.setActiveTab).toHaveBeenCalledWith('resultados');
  });

  // Cenário: o solver selecionado (bounded_simplex por padrão) é incluído no
  // payload enviado ao endpoint POST /run.
  it('sends the selected solver in the run payload', async () => {
    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);

    await submitExecution(getByText);
    await flush();

    const runCalls = api.post.mock.calls.filter(c => c[0] === '/run');
    expect(runCalls).toHaveLength(1);
    expect(runCalls[0][1]).toHaveProperty('solver', 'bounded_simplex');
  });
});

// ─── localStorage key format ─────────────────────────────────────────────────
describe('executionComparisons key format', () => {
  // Cenário: a comparação é gravada com chave string e pode ser recuperada pelo
  // ID em string usado na tela de Cenários.
  it('stores comparison with string key and can be found by string id from Cenarios', () => {
    localStorage.clear();

    const execId = 99;
    const cmpId = 7;
    const next = { [String(execId)]: cmpId };
    localStorage.setItem('executionComparisons', JSON.stringify(next));

    // Cenarios always receives string IDs (String(e.execucao_id) from dashboard mapping)
    const detailScenarioId = '99';
    const stored = JSON.parse(localStorage.getItem('executionComparisons'));
    expect(stored[detailScenarioId]).toBe(cmpId);
  });

  // Cenário: chaves de objeto JS são sempre strings, logo chaves numérica e
  // string apontam para o mesmo valor.
  it('JS object keys are always strings: numeric and string keys are identical', () => {
    const map = {};
    map[99] = 7;
    expect(map['99']).toBe(7);
    expect(map[99]).toBe(7);
    expect(Object.keys(map)[0]).toBe('99');
  });
});
