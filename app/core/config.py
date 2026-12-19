from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    PROJECT_NAME: str = "Event Flow"
    DATABASE_URL: str = Field(default="")
    TEST_DATABASE_URL: str = Field(default="")
    SECRET_KEY: str = Field(default="")
    ALGORITHM: str = "HS256"
    DEBUG: bool = False
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 2
    WEBHOOK_SIGNING_SECRET: str = ""

    API_KEY_PREFIX:str = "evf"
    API_KEY_BYTES:int = 32

    POSTGRES_USER: str = ""
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""

    REDIS_URL : str = ""

    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
