import os
from pydantic import ConfigDict
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Finance Data Processing API"
    PROJECT_VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "b404da6403756855169a84d4b1a415ff681a9426f04c6360c7f0775d71391740")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Database
    SQLITE_URL: str = "sqlite:///./finance.db"

    model_config = ConfigDict(case_sensitive=True)

settings = Settings()
