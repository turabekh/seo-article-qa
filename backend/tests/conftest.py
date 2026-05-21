import pytest

from app.core.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(
        app_env="test",
        log_level="WARNING",
        cors_origins="http://localhost",
        default_client_domain="example.com",
        http_timeout=5,
    )