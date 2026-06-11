/**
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

// Resolve all pending microtasks (Promise callbacks etc.)
async function flush() {
  await act(async () => { await Promise.resolve(); });
}

// Advance fake timers then flush React state updates
async function tick(ms = 0) {
  await act(() => { vi.advanceTimersByTime(ms); });
  await flush();
}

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

  it('JS object keys are always strings: numeric and string keys are identical', () => {
    const map = {};
    map[99] = 7;
    expect(map['99']).toBe(7);
    expect(map[99]).toBe(7);
    expect(Object.keys(map)[0]).toBe('99');
  });
});
