from fastapi import FastAPI


def test_vercel_entrypoint_exports_fastapi_application():
    from vercel_app import app

    assert isinstance(app, FastAPI)
    assert app.title == "ScamGraph API"
    paths = {route.path for route in app.routes}
    assert "/api/health" in paths
    assert "/" in paths


def test_public_frontend_and_static_assets_are_served(tmp_path):
    from fastapi.testclient import TestClient
    from app.main import create_app

    client = TestClient(create_app(tmp_path / "frontend.db", seed_demo=False))
    page = client.get("/")
    assert page.status_code == 200
    assert "Every signal" in page.text
    assert "/static/styles.css" in page.text
    assert "/static/app.js" in page.text

    stylesheet = client.get("/static/styles.css")
    script = client.get("/static/app.js")
    assert stylesheet.status_code == 200
    assert "--cyan:" in stylesheet.text
    assert script.status_code == 200
    assert "refreshData" in script.text
    assert 'id="mobile-logout"' in page.text
    assert '$("#mobile-logout").addEventListener("click", signOut)' in script.text
    assert ".mobile-logout{display:inline-flex}" in stylesheet.text
    assert 'placeholder="analyst@scamgraph.demo"' in page.text
    assert "New sign-ups are Reporter accounts" in page.text
    assert "function resolveSubmitButton(event" in script.text
    assert script.text.count("const button = resolveSubmitButton(event") == 4
    assert 'resolveSubmitButton(event, \'button[name="decision"][value="reviewed"]\')' in script.text
