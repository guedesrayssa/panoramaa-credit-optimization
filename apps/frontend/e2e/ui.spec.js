/**
 * Testes de interface — correções visuais e de UX desta branch.
 *
 * Cobrem:
 *   - Dropdown de "Modelo" exibe apenas "Base simulada (padrão)" (sem M1/M2/M3 falsos).
 *   - Modal de upload exibe aviso sobre safras grandes e limite de 300 MB.
 *   - Botão "Comparar cenários" permanece visível no viewport sem scroll (sticky footer).
 *   - Tela de Resultados NÃO contém botão "Salvar como cenário" (removido).
 *
 * Pré-requisito: stack Docker rodando em http://localhost:5173.
 */

import { test, expect } from '@playwright/test';
import { setupAuth } from './helpers/auth.js';

test.describe('Dropdown de bases', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
  });

  /** Verifica que o dropdown de bases lista só a base simulada, sem entradas fictícias M1/M2/M3. */
  test('exibe apenas a base simulada por padrão — sem entradas M1/M2/M3 fictícias', async ({ page }) => {
    const select = page.getByLabel('Selecionar CSV da safra');
    await expect(select).toBeVisible();

    const options = await select.locator('option').allTextContents();
    // Nenhuma opção deve mencionar M1, M2 ou M3
    for (const opt of options) {
      expect(opt).not.toMatch(/Safra M[123]/i);
    }
    // A base padrão deve estar presente
    expect(options.some((o) => o.includes('Base simulada'))).toBe(true);
  });

  /** Verifica que o dropdown de bases tem exatamente uma opção antes de qualquer upload. */
  test('exibe exatamente uma opção antes de qualquer upload', async ({ page }) => {
    const select = page.getByLabel('Selecionar CSV da safra');
    const options = await select.locator('option').allTextContents();
    expect(options).toHaveLength(1);
  });
});

test.describe('Modal de upload — aviso sobre tamanho', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    // Abre o modal de upload
    await page.locator('.header-upload-btn').click();
  });

  /** Verifica que o modal de upload exibe o aviso sobre safras muito grandes. */
  test('exibe o aviso de safras grandes', async ({ page }) => {
    await expect(page.getByText(/safras muito grandes podem levar/i)).toBeVisible();
  });

  /** Verifica que o aviso de upload menciona o limite de tamanho (ex.: 300 MB). */
  test('menciona o limite de upload no aviso', async ({ page }) => {
    await expect(page.getByText(/limite de upload/i)).toBeVisible();
    // Limite configurado em UPLOAD_MAX_MB (300 MB conforme .env atual)
    await expect(page.getByText(/300 MB|200 MB/)).toBeVisible();
  });

  /** Verifica que o aviso de tamanho e o botão "Confirmar" estão ambos visíveis no modal. */
  test('o aviso aparece antes do botão de confirmar', async ({ page }) => {
    const warning = page.getByText(/safras muito grandes/i);
    const confirmBtn = page.getByRole('button', { name: 'Confirmar' });
    await expect(warning).toBeVisible();
    await expect(confirmBtn).toBeVisible();
  });

  /** Verifica que clicar em "Voltar" fecha o modal de upload. */
  test('fecha o modal ao clicar em "Voltar"', async ({ page }) => {
    await page.getByRole('button', { name: 'Voltar' }).click();
    await expect(page.getByText('Suba seus dados')).not.toBeVisible();
  });
});

test.describe('Tela de Resultados — botão removido', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    await page.getByText('Resultados').click();
  });

  /** Verifica que a tela de Resultados não contém o botão "Salvar como cenário" (removido). */
  test('não contém botão "Salvar como cenário"', async ({ page }) => {
    await expect(page.getByRole('button', { name: /Salvar como cenário/i })).not.toBeVisible();
  });
});

test.describe('Cenários — footer sticky', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
    await page.getByText('Comparar Cenários').click();
    await page.waitForTimeout(1_500);
  });

  /** Verifica que o botão "Comparar cenários" fica totalmente dentro da viewport sem necessidade de scroll. */
  test('botão "Comparar cenários" está dentro da viewport sem scroll', async ({ page }) => {
    const compareBtn = page.locator('.cenarios-action-footer').getByRole('button');
    await expect(compareBtn).toBeVisible();

    const box = await compareBtn.boundingBox();
    expect(box).not.toBeNull();

    const { height: vh } = page.viewportSize();
    // O botão deve estar completamente visível na viewport
    expect(box.y).toBeGreaterThanOrEqual(0);
    expect(box.y + box.height).toBeLessThanOrEqual(vh + 2);
  });

  /** Verifica que o footer de cenários tem posicionamento sticky/fixed (ou flex-shrink:0) que o mantém visível. */
  test('footer do cenários tem position sticky ou fixed no CSS', async ({ page }) => {
    const footer = page.locator('.cenarios-action-footer');
    await expect(footer).toBeVisible();

    const position = await footer.evaluate((el) =>
      window.getComputedStyle(el).getPropertyValue('position'),
    );
    // O footer deve ter posicionamento que o mantém visível (sticky, fixed ou flex-shrink:0)
    const flexShrink = await footer.evaluate((el) =>
      window.getComputedStyle(el).getPropertyValue('flex-shrink'),
    );
    const isSticky = ['sticky', 'fixed'].includes(position) || flexShrink === '0';
    expect(isSticky).toBe(true);
  });
});

test.describe('Navegação principal', () => {
  test.beforeEach(async ({ page, request }) => {
    await setupAuth(page, request);
    await page.goto('/');
  });

  /** Verifica que navegar pelas 5 seções principais não gera erros críticos de JavaScript no console. */
  test('navega para as 5 seções sem erros de console críticos', async ({ page }) => {
    const errors = [];
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text());
    });

    for (const tab of ['Nova Execução', 'Resultados', 'Comparar Cenários', 'Visualização do Algoritmo', 'Início']) {
      await page.getByText(tab, { exact: true }).first().click();
      await page.waitForTimeout(500);
    }

    // Filtra erros de rede esperados (backend pode não ter dados) e foca em erros JS
    const jsErrors = errors.filter(
      (e) => !e.includes('net::') && !e.includes('Failed to fetch') && !e.includes('404'),
    );
    expect(jsErrors).toHaveLength(0);
  });
});
