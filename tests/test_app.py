from fastapi.testclient import TestClient
from app.main import create_app


def make_client(tmp_path, seed=True):
    app = create_app(tmp_path / "test.db", seed_demo=seed)
    client = TestClient(app)
    token = client.get("/api/auth/csrf").json()["csrf_token"]
    return client, {"X-CSRF-Token": token}


def login(client, headers, email="analyst@scamgraph.local", password="Analyst@12345"):
    return client.post("/api/auth/login", json={"email": email, "password": password}, headers=headers)


def register_reporter(client, headers, email="reporter@example.com"):
    return client.post(
        "/api/auth/register",
        json={"name": "Test Reporter", "email": email, "password": "ReporterPass123"},
        headers=headers,
    )


def test_health_and_stable_csrf(tmp_path):
    client, headers = make_client(tmp_path)
    assert client.get("/api/health").json()["status"] == "ok"
    first = headers["X-CSRF-Token"]
    assert client.get("/api/auth/csrf").json()["csrf_token"] == first
    assert client.get("/api/auth/csrf").json()["csrf_token"] == first


def test_login_and_role_permissions(tmp_path):
    client, headers = make_client(tmp_path)
    assert login(client, headers).status_code == 200
    assert client.get("/api/graph").status_code == 200
    client2, headers2 = make_client(tmp_path / "other")
    assert register_reporter(client2, headers2).status_code == 201
    login(client2, headers2, "reporter@example.com", "ReporterPass123")
    assert client2.get("/api/graph").status_code == 403


def test_csrf_rejected_without_header(tmp_path):
    client, headers = make_client(tmp_path)
    response = client.post("/api/auth/login", json={"email": "x@y.example", "password": "incorrect"})
    assert response.status_code == 403


def test_seeded_graph_has_shared_evidence(tmp_path):
    client, headers = make_client(tmp_path)
    login(client, headers)
    graph = client.get("/api/graph").json()
    related = [edge for edge in graph["edges"] if edge["kind"] == "related"]
    assert related
    assert all(edge["evidence"] for edge in related)


def test_reporter_can_submit_and_only_see_own_reports(tmp_path):
    client, headers = make_client(tmp_path)
    assert register_reporter(client, headers).status_code == 201
    login(client, headers, "reporter@example.com", "ReporterPass123")
    payload = {
        "title": "Suspicious delivery message",
        "description": "A message asks me to visit https://delivery-check.example/verify and call +919876543210.",
        "category": "phishing",
        "source_channel": "sms",
        "indicators": [],
    }
    created = client.post("/api/incidents", json=payload, headers=headers)
    assert created.status_code == 201
    assert created.json()["indicators"]
    assert len(client.get("/api/incidents").json()["incidents"]) == 1


def test_analyst_review_and_audit(tmp_path):
    client, headers = make_client(tmp_path)
    login(client, headers)
    incident_id = client.get("/api/incidents").json()["incidents"][0]["id"]
    response = client.post(
        f"/api/incidents/{incident_id}/review",
        json={"decision": "reviewed", "note": "Reviewed sample evidence."},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "reviewed"
    assert any(event["action"] == "incident.reviewed" for event in client.get("/api/audit").json()["events"])


def test_duplicate_review_is_rejected(tmp_path):
    client, headers = make_client(tmp_path)
    login(client, headers)
    incident_id = client.get("/api/incidents").json()["incidents"][0]["id"]
    payload = {"decision": "reviewed", "note": "Reviewed"}
    assert client.post(f"/api/incidents/{incident_id}/review", json=payload, headers=headers).status_code == 200
    assert client.post(f"/api/incidents/{incident_id}/review", json=payload, headers=headers).status_code == 409


def test_logout_invalidates_session(tmp_path):
    client, headers = make_client(tmp_path)
    assert login(client, headers).status_code == 200
    assert client.get("/api/auth/me").status_code == 200
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_analyst_can_get_bounded_neighbourhood(tmp_path):
    client, headers = make_client(tmp_path)
    assert login(client, headers).status_code == 200
    incident_id = client.get("/api/incidents").json()["incidents"][0]["id"]
    result = client.get("/api/graph/neighborhood/" + str(incident_id) + "?depth=2")
    assert result.status_code == 200
    assert any(node["id"] == "i:" + str(incident_id) for node in result.json()["nodes"])


def test_registration_and_duplicate_email(tmp_path):
    client, headers = make_client(tmp_path, seed=False)
    payload = {"name": "New Reporter", "email": "new@example.com", "password": "StrongPass123"}
    assert client.post("/api/auth/register", json=payload, headers=headers).status_code == 201
    assert client.post("/api/auth/register", json=payload, headers=headers).status_code == 409
