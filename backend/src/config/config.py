from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
        Общие настройки приложения,
        значения можно переопределить под ваши требования
    """
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    openrouter_api_key: SecretStr

    # подключение к модели (в моем случае это Claude Haiku 5.5)
    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "anthropic/claude-haiku-5.5"
    llm_timeout_seconds: float = 60

    # ограничим длину текста встречи
    # чтобы не перегружать используемую модельку
    max_text_length: int = 100_000

    # адреса фронта
    allow_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


settings = Settings()
