from fastapi import FastAPI

from app.main import app


def test_fastapi_app_is_created() -> None:
    assert isinstance(app, FastAPI)
    assert app.title == "DocSearch Lite"

