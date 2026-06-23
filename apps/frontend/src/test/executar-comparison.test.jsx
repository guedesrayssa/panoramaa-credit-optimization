/**
 * @file Testes da lógica de disparo de comparação na tela Executar.
 *
 * Causas-raiz corrigidas e cobertas por estes testes:
 *   1. O React StrictMode invoca os effects duas vezes. O isActiveRef garante
 *      que apenas o poll da instância mais recente do effect fique "ativo" —
 *      polls obsoletos são interrompidos no cleanup.
 *   2. onExecutionComplete / setActiveTab estavam no array de dependências,
 *      fazendo o effect re-executar (e reiniciar o poller) a cada re-render do
 *      App.jsx. Ambos os callbacks agora vivem em refs; o array de deps é
 *      [isLoading, executionId, userId].
 *   3. primary_execucao_id é enviado no POST para que o backend deduplique
 *      mesmo que uma segunda requisição escape.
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
 * Resolve todas as microtasks pendentes (callbacks de Promise etc.).
 *
 * @returns {Promise<void>} Promise resolvida após processar as microtasks.
 */
async function flush() {
  await act(async () => { await Promise.resolve(); });
}

/**
 * Avança os timers falsos e em seguida processa as atualizações de estado do React.
 *
 * @param {number} [ms=0] - Quantidade de milissegundos a avançar nos timers.
 * @returns {Promise<void>} Promise resolvida após avançar e processar o estado.
 */
async function tick(ms = 0) {
  await act(() => { vi.advanceTimersByTime(ms); });
  await flush();
}

/**
 * Avança o formulário para o passo 2 e submete a execução.
 *
 * @param {(text: string) => HTMLElement} getByText - Query do Testing Library
 *   para localizar elementos pelo texto.
 * @returns {Promise<void>} Promise resolvida após submeter o formulário.
 */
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

  /** Verifica que a comparação é disparada exatamente uma vez após a execução concluir. */
  it('fires the comparison exactly once after execution completes', async () => {
    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);

    await submitExecution(getByText);
    // Poll fires immediately — GET /executions/99 returns concluida
    await tick(100);
    // Let comparison POST resolve
    await flush();

    const comparisonCalls = api.post.mock.calls.filter(c => c[0] === '/comparisons');
    expect(comparisonCalls).toHaveLength(1);
  });

  /** Verifica que o POST de comparação inclui primary_execucao_id para deduplicação no backend. */
  it('sends primary_execucao_id in the comparison POST for backend dedup', async () => {
    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);

    await submitExecution(getByText);
    await tick(100);
    await flush();

    const comparisonCalls = api.post.mock.calls.filter(c => c[0] === '/comparisons');
    expect(comparisonCalls).toHaveLength(1);
    const body = comparisonCalls[0][1];
    expect(body).toHaveProperty('primary_execucao_id', 99);
  });

  /** Verifica que a comparação dispara só uma vez mesmo quando o useEffect re-executa por mudança de prop. */
  it('fires comparison only once even when useEffect re-runs due to prop change', async () => {
    const props = defaultProps();
    const { getByText, rerender } = render(<Executar {...props} />);

    await submitExecution(getByText);
    await tick(100);
    await flush();

    // Simulate App.jsx re-rendering with a new onExecutionComplete reference.
    // Before isActiveRef was added, this caused a second poll to fire and
    // re-trigger the comparison after completionFiredRef was reset.
    rerender(<Executar {...props} onExecutionComplete={vi.fn()} />);
    await flush();
    await tick(200);
    await flush();

    const comparisonCalls = api.post.mock.calls.filter(c => c[0] === '/comparisons');
    expect(comparisonCalls).toHaveLength(1);
  });

  /** Verifica que a comparação NÃO é disparada quando a execução falha. */
  it('does NOT fire comparison if execution fails', async () => {
    api.get.mockResolvedValue({ status: 'falhou', mensagem_erro: 'Erro simulado', task_id: null });

    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);
    await submitExecution(getByText);
    await tick(100);
    await flush();

    const comparisonCalls = api.post.mock.calls.filter(c => c[0] === '/comparisons');
    expect(comparisonCalls).toHaveLength(0);
  });

  /** Verifica que onComparisonCreated é chamado com o execucao_id e comparacao_id corretos. */
  it('calls onComparisonCreated with the correct execucao_id and comparacao_id', async () => {
    const props = defaultProps();
    const { getByText } = render(<Executar {...props} />);

    await submitExecution(getByText);
    await tick(100);
    await flush();
    await flush(); // allow the .then() on the comparison POST to run

    expect(props.onComparisonCreated).toHaveBeenCalledWith(99, 7);
  });
});

// ─── localStorage key format ─────────────────────────────────────────────────
describe('executionComparisons key format', () => {
  /** Verifica que a comparação é armazenada com chave string e recuperável pelo id string usado em Cenarios. */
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

  /** Verifica que chaves de objeto JS são sempre strings: acesso por chave numérica e string é equivalente. */
  it('JS object keys are always strings: numeric and string keys are identical', () => {
    const map = {};
    map[99] = 7;
    expect(map['99']).toBe(7);
    expect(map[99]).toBe(7);
    expect(Object.keys(map)[0]).toBe('99');
  });
});
