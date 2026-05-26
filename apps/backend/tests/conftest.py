import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from apps.backend.main import create_app


@pytest.fixture
def client(monkeypatch) -> TestClient:
    class _DummyConn:
        async def execute(self, *args, **kwargs):
            return None

    class _DummyAcquire:
        async def __aenter__(self):
            return _DummyConn()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    class _DummyPool:
        def acquire(self):
            return _DummyAcquire()

        async def close(self):
            return None

    async def _create_pool(_database_url: str):
        return _DummyPool()

    monkeypatch.setenv("DATABASE_URL", "postgresql://test")
    monkeypatch.setattr("apps.backend.core.db.create_pool", _create_pool)

    app = create_app()
    app.state.db_pool = _DummyPool()

    return TestClient(app)
