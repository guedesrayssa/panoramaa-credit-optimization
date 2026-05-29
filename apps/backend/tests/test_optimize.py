def test_optimize_defaults_returns_all_keys(client):
    response = client.get("/api/v1/optimize/defaults")
    assert response.status_code == 200
    body = response.json()
    expected = {"r", "u", "lgd", "T", "l_min", "l_max", "pd_ref", "pd_fin_ref"}
    assert expected.issubset(body.keys())


def test_optimize_mock_enqueues_task(client, monkeypatch):
    class _DummyResult:
        id = "task-123"

    def _send_task(*args, **kwargs):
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
    class _DummyResult:
        id = "task-123"

    def _send_task(*args, **kwargs):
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
    response = client.post("/api/v1/optimize", json={"dataset": "mock"})
    assert response.status_code == 422


def test_task_status_returns_payload(client, monkeypatch):
    class _DummyAsync:
        status = "SUCCESS"
        result = {"summary": {"status": "APROVADA"}}

        def successful(self):
            return True

        def failed(self):
            return False

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.get("/api/v1/optimize/tasks/abc123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "abc123"
    assert body["status"] == "SUCCESS"
    assert body["result"]["summary"]["status"] == "APROVADA"


def test_task_status_failed_returns_error(client, monkeypatch):
    class _DummyAsync:
        status = "FAILURE"
        result = RuntimeError("boom")

        def successful(self):
            return False

        def failed(self):
            return True

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.get("/api/v1/optimize/tasks/failed123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "failed123"
    assert body["status"] == "FAILURE"
    assert "boom" in body["error"]


def test_task_revoke_returns_ack(client, monkeypatch):
    class _DummyAsync:
        def revoke(self, terminate=False):
            return None

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.delete("/api/v1/optimize/tasks/abc123")
    assert response.status_code == 200
    body = response.json()
    assert body["task_id"] == "abc123"
    assert body["revoked"] is True


def test_task_revoke_with_terminate_flag(client, monkeypatch):
    called = {"terminate": None}

    class _DummyAsync:
        def revoke(self, terminate=False):
            called["terminate"] = terminate
            return None

    monkeypatch.setattr("apps.backend.services.optimizer.AsyncResult", lambda *args, **kwargs: _DummyAsync())

    response = client.delete("/api/v1/optimize/tasks/abc123?terminate=true")
    assert response.status_code == 200
    assert called["terminate"] is True


def test_queue_pause_resume(client, monkeypatch):
    class _DummyControl:
        def cancel_consumer(self, queue):
            return [{"queue": queue, "status": "ok"}]

        def add_consumer(self, queue):
            return [{"queue": queue, "status": "ok"}]

    class _DummyApp:
        control = _DummyControl()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app", _DummyApp())

    response = client.post("/api/v1/optimize/queue/pause")
    assert response.status_code == 200
    assert response.json()["action"] == "pause"

    response = client.post("/api/v1/optimize/queue/resume")
    assert response.status_code == 200
    assert response.json()["action"] == "resume"


def test_queue_pause_resume_with_custom_queue(client, monkeypatch):
    received = {"pause": None, "resume": None}

    class _DummyControl:
        def cancel_consumer(self, queue):
            received["pause"] = queue
            return [{"queue": queue, "status": "ok"}]

        def add_consumer(self, queue):
            received["resume"] = queue
            return [{"queue": queue, "status": "ok"}]

    class _DummyApp:
        control = _DummyControl()

    monkeypatch.setattr("apps.backend.services.optimizer.celery_app", _DummyApp())

    response = client.post("/api/v1/optimize/queue/pause?queue=prioritaria")
    assert response.status_code == 200
    response = client.post("/api/v1/optimize/queue/resume?queue=prioritaria")
    assert response.status_code == 200
    assert received["pause"] == "prioritaria"
    assert received["resume"] == "prioritaria"
