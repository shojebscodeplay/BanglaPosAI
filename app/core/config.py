from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24

    # Subscription
    TRIAL_DAYS: int = 30
    GROQ_API_KEY: str


    class Config:
        env_file = ".env"

settings = Settings()