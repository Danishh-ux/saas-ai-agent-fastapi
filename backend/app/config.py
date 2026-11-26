from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import find_dotenv

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=find_dotenv(), 
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    GEMINI_API_KEY: str
    MONGODB_URL: str
    DB_NAME: str = "ai_agent_db"

settings = Settings()