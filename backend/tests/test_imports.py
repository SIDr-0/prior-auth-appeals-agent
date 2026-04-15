def test_fastapi_app_imports() -> None:
    from app.main import app, create_app

    assert app is not None
    assert create_app() is not None
