"""
Core configuration management for Yubi Wealth platform.
"""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Yubi Wealth"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "production"
    API_VERSION: str = "v1"
    DEBUG: bool = False

    # Security
    SECRET_KEY: str = Field(..., min_length=32)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    # Database
    MONGODB_URI: str = Field(..., description="MongoDB connection string")
    DATABASE_NAME: str = "yubi_wealth"
    MONGODB_MIN_POOL_SIZE: int = 10
    MONGODB_MAX_POOL_SIZE: int = 50

    # Simulation
    SIMULATION_SEED: int = 42
    SIMULATION_MONTHS: int = 24
    NUM_CLIENTS: int = 50

    # Agent Configuration
    AGENT_TIMEOUT_SECONDS: int = 30
    MAX_CONCURRENT_AGENTS: int = 6

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/yubi_wealth.log"

    # Financial Parameters
    RISK_FREE_RATE: float = 0.02  # 2% annual risk-free rate
    DEFAULT_RISK_AVERSION: float = 2.5
    REBALANCE_THRESHOLD: float = 0.05  # 5% drift threshold
    TRANSACTION_COST_BPS: float = 10.0  # 10 basis points
    MIN_TRADE_SIZE: float = 100.0  # Minimum trade size in currency units

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
        return [self.CORS_ORIGINS]

    @property
    def mongodb_url(self) -> str:
        """Get MongoDB connection URL."""
        return self.MONGODB_URI


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience exports
settings = get_settings()
