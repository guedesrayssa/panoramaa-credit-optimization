/**
 * Testes de integração: tela de Cenários.
 *
 * Cobrem Cenarios.jsx e as correções feitas nesta branch:
 *   - Benchmark "Simplex vs OR-Tools" aparece no modal de detalhes quando
 *     executionComparisons está populado (bug fix: prop não era passada do App.jsx).
 *   - Fallback GET /comparisons/by-execucao/{id} funciona quando a comparação
 *     não está no estado em memória (acesso cross-reload).
 *   - Botão "Comparar N cenários selecionados →" está fixo na tela (sticky footer).
 *   - Seleção de 2 cenários habilita o botão de comparação.
 *   - Tela de comparação lateral é renderizada corretamente.
 *
 * Pré-requisito: stack Docker rodando com pelo menos uma execução concluída no banco.
 * Para garantir isso, os testes injetam o executionComparisons no localStorage
 * com um comparacao_id válido antes de navegar para a tela.
 */

import { test, expect } from '@playwright/test';
import { setupAuth } from './helpers/auth.js';

const API_BASE = 'http://localhost:8001/api/v1';

/**
 * Obtém via API a primeira execução concluída do usuário e sua comparação.
 *
 * @param {import('@playwright/test').APIRequestContext} request - Contexto de
 *   requisição HTTP do Playwright.
 * @param {string} token - Token de acesso (bearer) do usuário.
 * @returns {Promise<{execId: number, comparacaoId: (number|null)}|null>}
 *   Objeto com o id da execução e da comparação, ou null se não houver dados.
 */
async function getFirstExecutionWithComparison(request, token) {
  const dashRes = await request.get(`${API_BASE}/dashboard?limit=50`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!dashRes.ok()) return null;
  const rows = await dashRes.json();
  if (!rows || rows.length === 0) return null;

  const execId = rows[0].execucao_id;

  // Tenta buscar a comparação associada
  const cmpRes = await request.get(`${API_BASE}/comparisons/by-execucao/${execId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!cmpRes.ok()) return { execId, comparacaoId: null };

  const cmp = await cmpRes.json();
  return { execId, comparacaoId: cmp.comparacao_id };
}

test.describe('Cenários — lista de execuções', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    await page.getByText('Comparar Cenários').click();
  });

  /** Verifica que o cabeçalho "Selecione 2 cenários para comparar" é exibido. */
  test('exibe o cabeçalho correto da tela de cenários', async ({ page }) => {
    await expect(page.getByText('Selecione 2 cenários para comparar')).toBeVisible({ timeout: 8_000 });
  });

  /** Verifica que o botão "Comparar cenários" (footer sticky) está visível dentro da viewport sem scroll. */
  test('botão "Comparar cenários" está visível sem necessidade de scroll', async ({ page }) => {
    // Aguarda a lista carregar
    await page.waitForTimeout(1_500);

    // O footer sticky deve estar visível sem scroll
    const compareBtn = page.getByRole('button', { name: /Comparar.*cenário/i });
    await expect(compareBtn).toBeVisible();

    // Verifica que o elemento está dentro da viewport (não requer scroll)
    const box = await compareBtn.boundingBox();
    expect(box).not.toBeNull();
    const viewportHeight = page.viewportSize().height;
    expect(box.y + box.height).toBeLessThanOrEqual(viewportHeight + 1);
  });

  /** Verifica que o botão "Comparar" fica desabilitado com menos de 2 cenários selecionados. */
  test('botão "Comparar" está desabilitado com menos de 2 cenários selecionados', async ({ page }) => {
    await page.waitForTimeout(1_500);
    const rows = await page.locator('.cenario-card').count();

    if (rows === 0) {
      // Sem execuções: botão deve indicar 0 selecionados e estar desabilitado
      const btn = page.getByRole('button', { name: /Comparar/i });
      await expect(btn).toBeDisabled();
      return;
    }

    if (rows === 1) {
      // Com 1 card: apenas 1 selecionável → botão desabilitado
      await page.locator('.cenario-card').first().click();
      const btn = page.getByRole('button', { name: /Comparar 1 cenário selecionado/i });
      await expect(btn).toBeDisabled();
    }
  });

  /** Verifica que selecionar 2 cenários habilita o botão de comparação. */
  test('habilita comparação ao selecionar 2 cenários', async ({ page }) => {
    await page.waitForTimeout(2_000);
    const cards = page.locator('.cenario-card');
    const count = await cards.count();
    if (count < 2) {
      test.skip(true, 'Menos de 2 execuções disponíveis — pule este teste.');
      return;
    }

    // Desseleciona todos e seleciona 2 manualmente
    await cards.nth(0).click();
    await cards.nth(1).click();

    const btn = page.getByRole('button', { name: /Comparar 2 cenários selecionados/i });
    await expect(btn).toBeEnabled();
  });
});

test.describe('Cenários — modal de detalhes', () => {
  test.beforeEach(async ({ page, request }) => {
    const session = await setupAuth(page, request);

    // Buscar execução com comparação para injetar no localStorage
    const data = await getFirstExecutionWithComparison(request, session.access_token);

    if (data?.comparacaoId) {
      await page.addInitScript(
        ([execId, cmpId]) => {
          const key = 'executionComparisons';
          const prev = JSON.parse(localStorage.getItem(key) || '{}');
          prev[String(execId)] = cmpId;
          localStorage.setItem(key, JSON.stringify(prev));
        },
        [data.execId, data.comparacaoId],
      );
    }

    await page.goto('/');
    await page.getByText('Comparar Cenários').click();
    await page.waitForTimeout(2_000);
  });

  /** Verifica que clicar em "Ver detalhes do cenário" abre o modal de detalhes da execução. */
  test('abre o modal de detalhes ao clicar em "Ver detalhes do cenário"', async ({ page }) => {
    const detailBtn = page.getByRole('button', { name: /Ver detalhes do cenário/ }).first();
    const count = await detailBtn.count();
    if (count === 0) {
      test.skip(true, 'Nenhuma execução disponível para testar o modal.');
      return;
    }

    await detailBtn.click();
    await expect(page.getByText('Detalhes do Execução')).toBeVisible({ timeout: 5_000 });
  });

  /** Verifica que a seção "Benchmark: Simplex vs OR-Tools" aparece no modal de detalhes. */
  test('seção "Benchmark: Simplex vs OR-Tools" aparece no modal', async ({ page }) => {
    const detailBtn = page.getByRole('button', { name: /Ver detalhes do cenário/ }).first();
    if (await detailBtn.count() === 0) {
      test.skip(true, 'Nenhuma execução disponível.');
      return;
    }

    await detailBtn.click();
    await expect(page.getByText('Benchmark: Simplex vs OR-Tools')).toBeVisible({ timeout: 5_000 });
  });

  /** Verifica que o modal exibe os dados de Bounded Simplex e OR-Tools quando a comparação está concluída. */
  test('exibe dados do Bounded Simplex e OR-Tools quando comparação está concluída', async ({ page }) => {
    const detailBtn = page.getByRole('button', { name: /Ver detalhes do cenário/ }).first();
    if (await detailBtn.count() === 0) {
      test.skip(true, 'Nenhuma execução disponível.');
      return;
    }

    await detailBtn.click();
    await expect(page.getByText('Benchmark: Simplex vs OR-Tools')).toBeVisible({ timeout: 5_000 });

    // Aguarda a comparação ser carregada (poll de até 30 s)
    await expect(page.getByText('Bounded Simplex')).toBeVisible({ timeout: 30_000 });
    await expect(page.getByText('OR-Tools (GLOP)')).toBeVisible();
  });

  /** Verifica que o fallback GET /comparisons/by-execucao carrega a comparação mesmo sem localStorage. */
  test('fallback GET /comparisons/by-execucao funciona sem localStorage', async ({ page, request }) => {
    // Não injetar executionComparisons — testa o fallback via API
    const session = await setupAuth(page, request);
    await page.addInitScript(() => {
      localStorage.removeItem('executionComparisons');
    });
    await page.goto('/');
    await page.getByText('Comparar Cenários').click();
    await page.waitForTimeout(2_000);

    const detailBtn = page.getByRole('button', { name: /Ver detalhes do cenário/ }).first();
    if (await detailBtn.count() === 0) {
      test.skip(true, 'Nenhuma execução disponível.');
      return;
    }

    await detailBtn.click();
    // A seção de benchmark deve aparecer mesmo sem localStorage
    await expect(page.getByText('Benchmark: Simplex vs OR-Tools')).toBeVisible({ timeout: 5_000 });
  });
});

test.describe('Cenários — tela de comparação', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    await page.getByText('Comparar Cenários').click();
    await page.waitForTimeout(2_000);
  });

  /** Verifica que confirmar 2 seleções navega para a tela de comparação ("Qual cenário adotar?"). */
  test('navega para a tela de comparação ao confirmar 2 seleções', async ({ page }) => {
    const cards = page.locator('.cenario-card');
    if (await cards.count() < 2) {
      test.skip(true, 'Menos de 2 execuções disponíveis.');
      return;
    }

    // Garantir 2 selecionados
    await cards.nth(0).click();
    await cards.nth(1).click();

    await page.getByRole('button', { name: /Comparar 2 cenários selecionados/i }).click();
    await expect(page.getByText('Qual cenário adotar?')).toBeVisible();
  });

  /** Verifica que o botão "← Voltar aos cenários" retorna à lista de seleção de cenários. */
  test('botão "← Voltar aos cenários" retorna à lista', async ({ page }) => {
    const cards = page.locator('.cenario-card');
    if (await cards.count() < 2) {
      test.skip(true, 'Menos de 2 execuções disponíveis.');
      return;
    }

    await cards.nth(0).click();
    await cards.nth(1).click();
    await page.getByRole('button', { name: /Comparar 2 cenários selecionados/i }).click();
    await expect(page.getByText('Qual cenário adotar?')).toBeVisible();

    await page.getByRole('button', { name: '← Voltar aos cenários' }).click();
    await expect(page.getByText('Selecione 2 cenários para comparar')).toBeVisible();
  });
});
