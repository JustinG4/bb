import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Database Configuration
    database_url: str = "postgresql://user:password@localhost/mulah_db"
    database_test_url: str = "postgresql://user:password@localhost/mulah_test_db"
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379"
    redis_password: str = ""
    
    # CORS Configuration - Use string that we'll parse manually
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/mulah.log"
    
    # LangChain Configuration
    openai_api_key: str = ""
    langchain_api_key: str = ""
    langchain_project: str = "mulah-sports-betting"
    langchain_tracing_v2: bool = True
    langchain_endpoint: str = "https://api.smith.langchain.com"
    
    # Ollama Configuration
    use_ollama: bool = False
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gpt-oss:20b"
    
    # Sports APIs
    sports_api_key: str = ""
    odds_api_key: str = ""
    news_api_key: str = ""
    
    # External Services
    search_api_key: str = ""
    analytics_api_key: str = ""
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins from comma-separated string"""
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Create settings instance
settings = Settings()

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)
