from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./taskboard.db"  # sqlite database file will be created in the current directory
    app_name: str = "Task Board API"
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-5-5"
    daily_token_limit: int = 50000
    rate_limit_per_minute: int = 50

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
