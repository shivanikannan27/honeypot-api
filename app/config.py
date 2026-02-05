"""
Configuration settings for the Honeypot API
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_SECRET_KEY: str = "your-secret-api-key-change-this"
    API_TITLE: str = "Agentic Honey-Pot API"
    API_VERSION: str = "1.0.0"
    
    # Gemini API Configuration
    GEMINI_API_KEY: str = "your-gemini-api-key-here"
    GEMINI_MODEL: str = "gemini-1.5-flash"  # Fast and efficient
    
    # GUVI Callback Configuration
    GUVI_CALLBACK_URL: str = "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"
    
    # Session Configuration
    MAX_MESSAGES_PER_SESSION: int = 25
    MIN_MESSAGES_FOR_COMPLETION: int = 10
    SESSION_TIMEOUT_MINUTES: int = 30
    
    # Engagement Configuration
    MIN_ENGAGEMENT_DURATION_SECONDS: int = 60
    
    # Environment
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
