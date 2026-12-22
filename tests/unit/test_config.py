import pytest
from app.config import Settings, get_env_file, get_settings


@pytest.mark.parametrize(
    ("environment", "expected"),
    [
        ("development", ".env.development"),
        ("test", ".env.test"),
        ("production", ".env.production"),
    ],
)
def test_get_env_file_returns_correct_env_file(
    monkeypatch: pytest.MonkeyPatch,
    environment: str,
    expected: str,
) -> None:
    monkeypatch.setenv("APP_ENV", environment)

    assert get_env_file().name == expected


def test_get_env_file_raised_error_with_invalid_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "staging")

    with pytest.raises(ValueError):
        get_env_file()


def test_settings_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)

    settings = Settings()

    assert settings.app_env == "development"
    assert settings.app_name == "LMS API development environment"
    assert settings.app_version == "0.1.0"
    assert settings.debug is True
    assert settings.api_prefix == "/api/v1/development"


def test_settings_custom_values() -> None:
    settings = Settings(
        app_env="test",
        app_name="LMS Test",
        debug=True,
    )

    assert settings.app_env == "test"
    assert settings.app_name == "LMS Test"
    assert settings.debug is True


def test_get_settings() -> None:
    settings = get_settings()

    assert isinstance(settings, Settings)


def test_validate_api_prefix() -> None:
    settings = Settings(
        api_prefix="api/v1/",
    )
    assert settings.api_prefix == "/api/v1"
