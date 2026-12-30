from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "FinFrases API"
    VERSION: str = "1.3.0"
    API_PREFIX: str = "/api"
    MONGO_URI: str
    API_KEY: str
    REDIS_URI: str
    RABBITMQ_URI: str
    EMAIL_FROM: str = "FinFrases <onboarding@resend.dev>"
    RESEND_API_KEY: str
    FASTAPI_PUBLIC_URL: str = "http://localhost:8000"
    model_config = SettingsConfigDict(
        env_file="api/.env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
