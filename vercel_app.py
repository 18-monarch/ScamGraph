"""Vercel ASGI entrypoint for the ScamGraph FastAPI application."""

from app.main import create_app

app = create_app()
