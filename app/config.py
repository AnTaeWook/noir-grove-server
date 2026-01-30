from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+pymysql://noir_user:noir_password@localhost:3306/noir_grove"
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production-min-32-characters-long"
    CORS_ORIGINS: List[str] = ["*"]
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()
