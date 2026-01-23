from pydantic_settings import BaseSettings
from typing import Optional, ClassVar
import os

class Settings(BaseSettings):
    # LLM Configuration (OpenAI or Groq)
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama3-70b-8192")
    
    # Database Configuration - PostgreSQL
    database_url: str = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/stem_chatbot")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "13a7a68f7acc1b5f118632068c2dd21bd4fd18bb22d94455f56c245ea815aa65")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    
    # Vector Database
    chroma_persist_directory: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    
    # YouTube API (Optional)
    youtube_api_key: Optional[str] = os.getenv("YOUTUBE_API_KEY")
    
    # Intelligence Levels
    BEGINNER: ClassVar[str] = "beginner"
    INTERMEDIATE: ClassVar[str] = "intermediate"
    ADVANCED: ClassVar[str] = "advanced"
    
    # Quiz Configuration
    QUIZ_QUESTIONS_COUNT: ClassVar[int] = 5
    QUIZ_PASS_THRESHOLD: ClassVar[float] = 0.7  # 70%
    
    class Config:
        env_file = ".env"

settings = Settings() 