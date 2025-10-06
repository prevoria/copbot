"""
Application configuration settings
"""

import os
from typing import List, Optional
from pydantic import BaseSettings, Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    DEBUG: bool = Field(default=False, env="DEBUG")
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALLOWED_ORIGINS: List[str] = Field(default=["*"], env="ALLOWED_ORIGINS")
    ALLOWED_HOSTS: List[str] = Field(default=["*"], env="ALLOWED_HOSTS")
    
    # Database
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    # AI Service
    OPENAI_API_KEY: str = Field(..., env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4-turbo-preview", env="OPENAI_MODEL")
    EMBEDDING_MODEL: str = Field(default="sentence-transformers/all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    CHROMA_PERSIST_DIRECTORY: str = Field(default="./data/chroma", env="CHROMA_PERSIST_DIRECTORY")
    
    # SharePoint
    SHAREPOINT_URL: Optional[str] = Field(default=None, env="SHAREPOINT_URL")
    SHAREPOINT_USERNAME: Optional[str] = Field(default=None, env="SHAREPOINT_USERNAME")
    SHAREPOINT_PASSWORD: Optional[str] = Field(default=None, env="SHAREPOINT_PASSWORD")
    SHAREPOINT_SITE_URL: Optional[str] = Field(default=None, env="SHAREPOINT_SITE_URL")
    
    # SQL Server
    SQL_SERVER_HOST: Optional[str] = Field(default=None, env="SQL_SERVER_HOST")
    SQL_SERVER_PORT: int = Field(default=1433, env="SQL_SERVER_PORT")
    SQL_SERVER_DATABASE: Optional[str] = Field(default=None, env="SQL_SERVER_DATABASE")
    SQL_SERVER_USERNAME: Optional[str] = Field(default=None, env="SQL_SERVER_USERNAME")
    SQL_SERVER_PASSWORD: Optional[str] = Field(default=None, env="SQL_SERVER_PASSWORD")
    
    # DMS
    DMS_API_URL: Optional[str] = Field(default=None, env="DMS_API_URL")
    DMS_API_KEY: Optional[str] = Field(default=None, env="DMS_API_KEY")
    
    # Local Folders
    LOCAL_FOLDERS_PATH: Optional[str] = Field(default=None, env="LOCAL_FOLDERS_PATH")
    
    # Security
    JWT_SECRET_KEY: str = Field(..., env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: str = Field(default="./logs/app.log", env="LOG_FILE")
    
    # Performance
    MAX_CONCURRENT_REQUESTS: int = Field(default=100, env="MAX_CONCURRENT_REQUESTS")
    CACHE_TTL_SECONDS: int = Field(default=3600, env="CACHE_TTL_SECONDS")
    VECTOR_SEARCH_LIMIT: int = Field(default=50, env="VECTOR_SEARCH_LIMIT")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()

