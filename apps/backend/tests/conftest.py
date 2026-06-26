"""Fixtures compartilhadas para os testes do backend.

Este módulo configura o ambiente de teste do FastAPI:
- Ajusta o sys.path para permitir importar o pacote ``apps``.
- Provê a fixture ``client``, um TestClient autenticado com pool de banco
  e repositório de usuários simulados (sem dependência de PostgreSQL real).
"""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apps.backend.core.auth import create_access_token
from apps.backend.main import create_app


@pytest.fixture
def client(monkeypatch) -> TestClient:
    """Provê um TestClient autenticado com banco de dados simulado.

    Substitui o pool de conexões e o repositório de usuários por dublês,
    cria a aplicação FastAPI e injeta um header Authorization com token
    bearer válido para o usuário de ID 1.

    Args:
        monkeypatch: Fixture do pytest para sobrescrever atributos/ambiente.

    Returns:
        TestClient: Cliente HTTP de teste já autenticado.
    """
    class _DummyConn:
        """Conexão simulada que ignora qualquer comando SQL executado."""

        async def execute(self, *args, **kwargs):
            """Simula a execução de um comando SQL retornando None."""
            return None

    class _DummyAcquire:
        """Context manager assíncrono que entrega uma conexão simulada."""

        async def __aenter__(self):
            """Retorna a conexão simulada ao entrar no contexto."""
            return _DummyConn()

        async def __aexit__(self, exc_type, exc, tb):
            """Encerra o contexto sem suprimir exceções."""
            return False

    class _DummyPool:
        """Pool de conexões simulado, sem acesso real ao banco."""

        def acquire(self):
            """Retorna um context manager que entrega uma conexão simulada."""
            return _DummyAcquire()

        async def close(self):
            """Simula o fechamento do pool retornando None."""
            return None

    async def _create_pool(_database_url: str):
        """Substitui a criação do pool real por um pool simulado."""
        return _DummyPool()

    monkeypatch.setenv("DATABASE_URL", "postgresql://test")
    monkeypatch.setattr("apps.backend.core.db.create_pool", _create_pool)
    async def _get_user(self, usuario_id):
        """Repositório simulado que retorna um usuário de teste fixo."""
        return {
            "usuario_id": usuario_id,
            "nome": "Usuário de teste",
            "email": "teste@example.com",
            "criado_em": "2026-06-09T00:00:00Z",
        }

    monkeypatch.setattr("apps.backend.repositories.user_repository.UserRepository.get", _get_user)

    app = create_app()
    app.state.db_pool = _DummyPool()

    test_client = TestClient(app)
    test_client.headers.update({"Authorization": f"Bearer {create_access_token({'sub': 1})}"})
    return test_client
