"""
Simplified Configuration for IngredientSpy (No Database/Redis)
"""

import os
from typing import Optional

class Settings:
    """Simplified application settings"""
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    
    # Simplified mode (no database/redis)
    SIMPLE_MODE: bool = True
    
    # OCR Configuration
    TESSERACT_PATH: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Analysis Configuration
    MAX_INGREDIENTS_PER_ANALYSIS: int = 100
    CACHE_TTL_SECONDS: int = 3600  # 1 hour

# Global settings instance
settings = Settings()
