from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Claude Dashboard Server"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000

    # Claude
    anthropic_api_key: str = ""
    default_model: str = "claude-sonnet-4-5-20250929"
    default_permission_mode: str = "acceptEdits"
    max_budget_usd: float = 5.0

    # CORS
    allowed_origins: list[str] = ["http://localhost:5173"]

    # Data
    session_data_dir: str = "./data/sessions"

    # Logging
    log_level: str = "DEBUG"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
