from fastapi import FastAPI


def test_vercel_entrypoint_exports_fastapi_application():
    from vercel_app import app

    assert isinstance(app, FastAPI)
    assert app.title == "ScamGraph API"
    paths = {route.path for route in app.routes}
    assert "/api/health" in paths
    assert "/" in paths
