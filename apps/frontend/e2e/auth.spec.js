/**
 * Testes de autenticação (login / cadastro).
 *
 * Cobrem o fluxo de acesso à aplicação, incluindo validação de campos,
 * exibição de erros e redirecionamento após login bem-sucedido.
 *
 * Pré-requisito: stack Docker rodando em http://localhost:5173 e http://localhost:8001.
 */

import { test, expect } from '@playwright/test';
import { TEST_USER, ensureTestUser } from './helpers/auth.js';

test.describe('Tela de Login', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  /** Verifica que a tela de login é exibida ao acessar a aplicação sem sessão. */
  test('exibe a tela de login ao acessar a aplicação sem sessão', async ({ page }) => {
    await expect(page.getByRole('heading', { name: 'Login' })).toBeVisible();
    await expect(page.getByPlaceholder('Contato@gmail.com')).toBeVisible();
  });

  /** Verifica que submeter o login com campos vazios exibe mensagem de erro de validação. */
  test('exibe erro ao submeter com credenciais vazias', async ({ page }) => {
    await page.getByRole('button', { name: 'Entrar' }).click();
    await expect(page.getByText('Por favor, preencha todos os campos.')).toBeVisible();
  });

  /** Verifica que o login com credenciais inválidas exibe mensagem de erro. */
  test('exibe erro ao submeter com credenciais inválidas', async ({ page }) => {
    await page.getByPlaceholder('Contato@gmail.com').fill('usuario@inexistente.com');
    await page.locator('input[type="password"]').fill('senhaerrada');
    await page.getByRole('button', { name: 'Entrar' }).click();
    await expect(page.getByText(/Credenciais inválidas|inválido/i)).toBeVisible({ timeout: 8_000 });
  });

  /** Verifica que clicar em "Criar Conta" navega para a tela de cadastro. */
  test('navega para cadastro ao clicar em "Criar Conta"', async ({ page }) => {
    await page.getByRole('button', { name: 'Criar Conta' }).click();
    // A tela de cadastro renderiza um título ou campo "Nome"
    await expect(page.getByText(/Cadastro|Nome/i)).toBeVisible();
  });
});

test.describe('Login com credenciais válidas', () => {
  /** Verifica que o login com credenciais válidas redireciona para a tela "Início". */
  test('redireciona para Início após login bem-sucedido', async ({ page, request }) => {
    await ensureTestUser(request);
    await page.goto('/');

    await page.getByPlaceholder('Contato@gmail.com').fill(TEST_USER.email);
    await page.locator('input[type="password"]').fill(TEST_USER.senha);
    await page.getByRole('button', { name: 'Entrar' }).click();

    // Após login, o cabeçalho da workspace deve exibir "Início"
    await expect(page.getByText('Início', { exact: true })).toBeVisible({ timeout: 10_000 });
  });

  /** Verifica que a sessão persiste após recarregar a página (não retorna ao login). */
  test('persiste a sessão ao recarregar a página', async ({ page, request }) => {
    await ensureTestUser(request);
    await page.goto('/');

    await page.getByPlaceholder('Contato@gmail.com').fill(TEST_USER.email);
    await page.locator('input[type="password"]').fill(TEST_USER.senha);
    await page.getByRole('button', { name: 'Entrar' }).click();
    await expect(page.getByText('Início', { exact: true })).toBeVisible({ timeout: 10_000 });

    await page.reload();
    // Sessão deve ser restaurada do localStorage — não deve cair na tela de login
    await expect(page.getByRole('heading', { name: 'Login' })).not.toBeVisible({ timeout: 5_000 });
  });
});
