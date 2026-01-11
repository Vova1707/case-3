from pydantic_settings import BaseSettings
from pydantic import EmailStr, SecretStr
from typing import Optional

class Settings(BaseSettings):
    # База данных
    DATABASE_URL: str  # Changed from PostgresDsn to str to support SQLite
    SECRET_KEY: str = "your-default-secret-key"

    # SMTP
    SMTP_HOST: str = "smtp.yandex.ru"
    SMTP_PORT: int = 465
    SMTP_USER: EmailStr
    SMTP_PASSWORD: SecretStr

    # Клиент
    SERVER_HOST: str = "127.0.0.1"
    SERVER_PORT: int = 8000

    # Соль для токенов
    VERIFICATION_SALT: str = "email-verification-salt"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


settings = Settings()