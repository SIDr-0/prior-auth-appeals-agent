from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Minimal application settings stub for backend startup."""

    app_name: str = "autonomous-prior-auth-appeals-backend"
    database_url: str = "sqlite:///./autonomous_prior_auth_appeals.db"

    model_config = SettingsConfigDict(
        env_prefix="APP_",
        extra="ignore",
    )


settings = Settings()
