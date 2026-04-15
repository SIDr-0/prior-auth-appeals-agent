from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Minimal application settings stub for backend startup."""

    app_name: str = "autonomous-prior-auth-appeals-backend"

    model_config = SettingsConfigDict(
        env_prefix="APP_",
        extra="ignore",
    )


settings = Settings()
