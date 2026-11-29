
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Adrobot"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = "sqlite:///./adrobot.db"

    KEITARO_BASE_URL: str = ""
    KEITARO_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
