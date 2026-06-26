"""Testes dos endpoints de otimização e controle de fila.

Verificam:
- Parâmetros padrão (defaults) de otimização.
- Enfileiramento de tarefas via POST /optimize e validações de payload.
- Consulta de status, falha e revogação de tarefas.
- Pausa e retomada da fila de processamento (com fila customizada).
"""


def test_optimize_defaults_returns_all_keys(client):
    """Verifica que GET /optimize/defaults retorna todas as chaves de parâmetros esperadas."""
    response = client.get("/api/v1/optimize/defaults")
    assert response.status_code == 200
    body = response.json()
    expected = {"r", "u", "lgd", "T", "l_min", "l_max", "pd_ref", "pd_fin_ref"}
    assert expected.issubset(body.keys())


def test_optimize_mock_enqueues_task(client, monkeypatch):
    """Verifica que POST /optimize com dataset mock retorna 202 e o task_id da tarefa enfileirada."""
    class _DummyResult:
        """Resultado de tarefa simulado, expõe apenas o id."""

        id = "task-123"

    def _send_task(*args, **kwargs):
        """Simula o envio da tarefa ao Celery retornando um resultado fixo."""
        return _DummyResult()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app.send_task", _send_task)

    payload = {
        "dataset": "mock",
        "pd_ref": 0.08,
        "pd_fin_ref": 0.02,
        "lgd": 0.80,
    }
    response = client.post("/api/v1/optimize", json=payload)
    assert response.status_code == 202
    body = response.json()
    assert body["task_id"] == "task-123"


def test_optimize_file_without_data_path_returns_400(client, monkeypatch):
    """Verifica que POST /optimize com dataset file sem caminho de dados retorna 422."""
    class _DummyResult:
        """Resultado de tarefa simulado, expõe apenas o id."""

        id = "task-123"

    def _send_task(*args, **kwargs):
        """Simula o envio da tarefa ao Celery retornando um resultado fixo."""
        return _DummyResult()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app.send_task", _send_task)

    payload = {
        "dataset": "file",
        "pd_ref": 0.08,
        "pd_fin_ref": 0.02,
        "lgd": 0.80,
    }
    response = client.post("/api/v1/optimize", json=payload)
    assert response.status_code == 422


def test_optimize_missing_fields_returns_422(client):
    """Verifica que POST /optimize sem os campos obrigatórios retorna 422."""
    response = client.post("/api/v1/optimize", json={"dataset": "mock"})
    assert response.status_code == 422


def test_task_status_returns_payload(client, monkeypatch):
    """Verifica que GET /optimize/tasks/{id} retorna status e resultado de uma tarefa bem-sucedida."""
    class _DummyAsync:
        """AsyncResult simulado de uma tarefa concluída com sucesso."""

        status = "SUCCESS"
        result = {"summary": {"status": "APROVADA"}}

        def successful(self):
            """Indica que a tarefa terminou com sucesso."""
            return True

        def failed(self):
            """Indica que a tarefa não falhou."""
            return False

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.get("/api/v1/optimize/tasks/abc123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "abc123"
    assert body["status"] == "SUCCESS"
    assert body["result"]["summary"]["status"] == "APROVADA"


def test_task_status_failed_returns_error(client, monkeypatch):
    """Verifica que GET /optimize/tasks/{id} de uma tarefa que falhou retorna a mensagem de erro."""
    class _DummyAsync:
        """AsyncResult simulado de uma tarefa que falhou com exceção."""

        status = "FAILURE"
        result = RuntimeError("boom")

        def successful(self):
            """Indica que a tarefa não terminou com sucesso."""
            return False

        def failed(self):
            """Indica que a tarefa falhou."""
            return True

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.get("/api/v1/optimize/tasks/failed123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "failed123"
    assert body["status"] == "FAILURE"
    assert "boom" in body["error"]


def test_task_revoke_returns_ack(client, monkeypatch):
    """Verifica que DELETE /optimize/tasks/{id} revoga a tarefa e confirma com revoked=True."""
    class _DummyAsync:
        """AsyncResult simulado que aceita a revogação da tarefa."""

        def revoke(self, terminate=False):
            """Simula a revogação da tarefa sem efeito."""
            return None

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.delete("/api/v1/optimize/tasks/abc123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "abc123"
    assert body["revoked"] is True


def test_task_revoke_with_terminate_flag(client, monkeypatch):
    """Verifica que DELETE /optimize/tasks/{id}?terminate=true propaga a flag terminate para revoke."""
    called = {"terminate": None}

    class _DummyAsync:
        """AsyncResult simulado que registra o valor da flag terminate na revogação."""

        def revoke(self, terminate=False):
            """Registra a flag terminate recebida na revogação."""
            called["terminate"] = terminate
            return None

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.delete("/api/v1/optimize/tasks/abc123?terminate=true")
    assert response.status_code == 200
    assert called["terminate"] is True


def test_queue_pause_resume(client, monkeypatch):
    """Verifica que os endpoints de pausa e retomada da fila retornam a ação correspondente."""
    class _DummyControl:
        """Controle do Celery simulado para pausar/retomar consumidores."""

        def cancel_consumer(self, queue):
            """Simula a pausa de um consumidor da fila."""
            return [{"queue": queue, "status": "ok"}]

        def add_consumer(self, queue):
            """Simula a retomada de um consumidor da fila."""
            return [{"queue": queue, "status": "ok"}]

    class _DummyApp:
        """Aplicação Celery simulada que expõe o controle de fila."""

        control = _DummyControl()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app", _DummyApp())

    response = client.post("/api/v1/optimize/queue/pause")
    assert response.status_code == 200
    assert response.json()["action"] == "pause"

    response = client.post("/api/v1/optimize/queue/resume")
    assert response.status_code == 200
    assert response.json()["action"] == "resume"


def test_queue_pause_resume_with_custom_queue(client, monkeypatch):
    """Verifica que pausar/retomar com fila customizada repassa o nome da fila ao controle do Celery."""
    received = {"pause": None, "resume": None}

    class _DummyControl:
        """Controle do Celery simulado que registra a fila usada em cada operação."""

        def cancel_consumer(self, queue):
            """Registra a fila pausada e simula a pausa do consumidor."""
            received["pause"] = queue
            return [{"queue": queue, "status": "ok"}]

        def add_consumer(self, queue):
            """Registra a fila retomada e simula a retomada do consumidor."""
            received["resume"] = queue
            return [{"queue": queue, "status": "ok"}]

    class _DummyApp:
        """Aplicação Celery simulada que expõe o controle de fila."""

        control = _DummyControl()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app", _DummyApp())

    response = client.post("/api/v1/optimize/queue/pause?queue=prioritaria")
    assert response.status_code == 200
    response = client.post("/api/v1/optimize/queue/resume?queue=prioritaria")
    assert response.status_code == 200
    assert received["pause"] == "prioritaria"
    assert received["resume"] == "prioritaria"
