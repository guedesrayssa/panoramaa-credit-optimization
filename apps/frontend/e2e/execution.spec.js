/**
 * Testes de integração: fluxo de execução.
 *
 * Cobrem a tela "Nova Execução" (Executar.jsx), verificando:
 *   - Avanço de etapas do formulário.
 *   - Disparo do POST /run com os parâmetros corretos.
 *   - Polling de status até "concluida".
 *   - Disparo único de POST /comparisons após conclusão.
 *   - Envio de primary_execucao_id para idempotência no backend.
 *
 * Pré-requisito: stack Docker rodando. O backend usa dados mock (20 clientes),
 * portanto a execução conclui em segundos.
 */

import { test, expect } from '@playwright/test';
import { setupAuth } from './helpers/auth.js';

test.describe('Nova Execução — formulário de dois passos', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    // Navegar para a aba "Nova Execução"
    await page.getByText('Nova Execução').click();
  });

  /** Verifica que o passo 1 exibe o formulário de parâmetros e o botão "Próximo →". */
  test('exibe o formulário de parâmetros no passo 1', async ({ page }) => {
    await expect(page.getByText('Próximo →')).toBeVisible();
    // Campos principais do passo 1
    await expect(page.getByText(/Inadimplência|interchange|Utilização/i).first()).toBeVisible();
  });

  /** Verifica que clicar em "Próximo →" avança para o passo 2 (botão "Executar Solver →"). */
  test('avança para passo 2 ao clicar em "Próximo →"', async ({ page }) => {
    await page.getByRole('button', { name: 'Próximo →' }).click();
    await expect(page.getByRole('button', { name: 'Executar Solver →' })).toBeVisible();
  });

  /** Verifica que submeter a execução exibe um indicador de progresso/loading. */
  test('exibe tela de loading após submeter execução', async ({ page }) => {
    await page.getByRole('button', { name: 'Próximo →' }).click();
    await page.getByRole('button', { name: 'Executar Solver →' }).click();
    // Algum indicador de progresso deve aparecer
    await expect(page.locator('.progress-bar, .loading, [class*="progress"]').first()).toBeVisible({ timeout: 5_000 });
  });
});

test.describe('Nova Execução — integração completa com backend', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    await page.getByText('Nova Execução').click();
  });

  /** Verifica que, após a execução concluir, a tela de Resultados é exibida. */
  test('navega para Resultados após execução concluída', async ({ page }) => {
    // Submete o formulário com os valores padrão
    await page.getByRole('button', { name: 'Próximo →' }).click();
    await page.getByRole('button', { name: 'Executar Solver →' }).click();

    // A tela de Resultados deve aparecer após a execução concluir.
    // O backend mock conclui em < 30 s.
    await expect(page.getByText('Resultados', { exact: true })).toBeVisible({ timeout: 45_000 });
  });

  /** Verifica que, após a conclusão, exatamente um POST /comparisons é disparado ao backend. */
  test('após conclusão, POST /comparisons é disparado para o backend', async ({ page, request }) => {
    // Interceptar chamadas ao backend para verificar que a comparação foi criada
    const comparisonRequests = [];
    page.on('request', (req) => {
      if (req.url().includes('/comparisons') && req.method() === 'POST') {
        comparisonRequests.push(req);
      }
    });

    await page.getByRole('button', { name: 'Próximo →' }).click();
    await page.getByRole('button', { name: 'Executar Solver →' }).click();

    // Esperar a execução concluir
    await expect(page.getByText('Resultados', { exact: true })).toBeVisible({ timeout: 45_000 });

    // Deve ter havido exatamente uma chamada POST /comparisons
    expect(comparisonRequests).toHaveLength(1);
  });

  /** Verifica que o corpo do POST /comparisons inclui um primary_execucao_id numérico e positivo. */
  test('o POST /comparisons inclui primary_execucao_id', async ({ page }) => {
    let comparisonBody = null;
    page.on('request', (req) => {
      if (req.url().includes('/comparisons') && req.method() === 'POST') {
        try { comparisonBody = req.postDataJSON(); } catch { /* ignorar */ }
      }
    });

    await page.getByRole('button', { name: 'Próximo →' }).click();
    await page.getByRole('button', { name: 'Executar Solver →' }).click();
    await expect(page.getByText('Resultados', { exact: true })).toBeVisible({ timeout: 45_000 });

    expect(comparisonBody).not.toBeNull();
    expect(typeof comparisonBody.primary_execucao_id).toBe('number');
    expect(comparisonBody.primary_execucao_id).toBeGreaterThan(0);
  });

  /** Verifica que a comparação fica registrada no localStorage (execucao_id → comparacao_id) após a execução. */
  test('comparação fica registrada no localStorage após execução', async ({ page }) => {
    await page.getByRole('button', { name: 'Próximo →' }).click();
    await page.getByRole('button', { name: 'Executar Solver →' }).click();
    await expect(page.getByText('Resultados', { exact: true })).toBeVisible({ timeout: 45_000 });

    const stored = await page.evaluate(() => {
      const raw = localStorage.getItem('executionComparisons');
      return raw ? JSON.parse(raw) : null;
    });

    expect(stored).not.toBeNull();
    // Deve conter pelo menos uma entrada execucao_id → comparacao_id
    expect(Object.keys(stored).length).toBeGreaterThan(0);
    const firstValue = Object.values(stored)[0];
    expect(typeof firstValue).toBe('number');
    expect(firstValue).toBeGreaterThan(0);
  });
});
