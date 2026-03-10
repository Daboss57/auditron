from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./ledger.db"
    ledger_signing_secret: str = "change-me-in-production"
    ledger_api_key: str = "local-dev-key"

    # Slack integration
    slack_webhook_url: str = ""
    slack_bot_token: str = ""
    slack_signing_secret: str = ""
    slack_channel: str = ""
    slack_approval_rules: list[str] = [
        "*.delete",
        "*.destroy",
        "payment.*",
        "transfer.*",
        "deploy.production",
    ]

    # Frontend / CORS
    dashboard_url: str = "http://localhost:3000"
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
