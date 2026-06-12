/**
 * Playwright global teardown — limpa os dados do usuário de teste.
 *
 * Executado uma única vez após todos os specs terminarem.
 * Remove execuções (e comparações vinculadas via CASCADE) criadas pelo
 * usuário de teste, deixando o banco de dados limpo para próximas execuções.
 *
 * O registro do usuário é preservado (sem endpoint DELETE /users na API atual);
 * apenas os dados de execução são excluídos.
 */

import { TEST_USER } from './helpers/auth.js';

const API_BASE = 'http://localhost:8001/api/v1';

export default async function globalTeardown() {
  try {
    // 1. Login para obter token
    const loginRes = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: TEST_USER.email, senha: TEST_USER.senha }),
    });

    if (!loginRes.ok) {
      console.log('[teardown] Usuário de teste não encontrado — nada a limpar.');
      return;
    }

    const { access_token } = await loginRes.json();
    const headers = {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${access_token}`,
    };

    // 2. Listar todas as execuções do usuário de teste
    const execRes = await fetch(`${API_BASE}/executions?limit=200`, { headers });
    if (!execRes.ok) {
      console.log('[teardown] Não foi possível listar execuções do usuário de teste.');
      return;
    }

    const executions = await execRes.json();
    if (!Array.isArray(executions) || executions.length === 0) {
      console.log('[teardown] Nenhuma execução de teste encontrada.');
      return;
    }

    // 3. Deletar cada execução (comparações são removidas por ON DELETE CASCADE)
    let removed = 0;
    for (const exec of executions) {
      const delRes = await fetch(`${API_BASE}/executions/${exec.execucao_id}`, {
        method: 'DELETE',
        headers,
      });
      if (delRes.ok || delRes.status === 404) removed++;
    }

    console.log(`[teardown] ${removed}/${executions.length} execuções de teste removidas.`);
  } catch (err) {
    // Teardown não pode bloquear o resultado dos testes — apenas loga.
    console.warn('[teardown] Erro durante limpeza:', err.message);
  }
}
