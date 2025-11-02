from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_EXPIRES_MINUTES: int = 60
    CORS_ORIGINS: str = "*"

    class Config:
        env_file = ".env"

settings = Settings()
