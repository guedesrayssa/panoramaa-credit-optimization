def test_optimize_defaults_returns_all_keys(client):
    response = client.get("/api/v1/optimize/defaults")
    assert response.status_code == 200
    body = response.json()
    expected = {"r", "u", "lgd", "T", "l_min", "l_max", "pd_ref", "pd_fin_ref"}
    assert expected.issubset(body.keys())


def test_optimize_mock_runs_pipeline(client):
    payload = {
        "dataset": "mock",
        "pd_ref": 0.08,
        "pd_fin_ref": 0.02,
        "lgd": 0.80,
    }
    response = client.post("/api/v1/optimize", json=payload)
    assert response.status_code == 200
    body = response.json()

    assert "summary" in body
    assert "clients" in body
    assert body["summary"]["total_clientes"] >= 1
    assert body["summary"]["aprovados"] >= 1
    assert len(body["clients"]) == body["summary"]["total_clientes"]


def test_optimize_file_without_data_path_returns_400(client):
    payload = {
        "dataset": "file",
        "pd_ref": 0.08,
        "pd_fin_ref": 0.02,
        "lgd": 0.80,
    }
    response = client.post("/api/v1/optimize", json=payload)
    assert response.status_code == 400
