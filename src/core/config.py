"""
Core configuration management for Yubi Wealth platform.
PRODUCTION-GRADE SETTINGS FOR HIGH STRESS & PERFORMANCE
"""

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    OPTIMIZED FOR:
    - High concurrency (50+ concurrent operations)
    - Stress testing (1000+ portfolio evaluations)
    - Production reliability (retry logic, timeouts)
    - Performance monitoring
    """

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

    # Database - PRODUCTION TUNING
    MONGODB_URI: str = Field(..., description="MongoDB connection string")
    DATABASE_NAME: str = "yubi_wealth"
    MONGODB_MIN_POOL_SIZE: int = 10  # Minimum connections always alive
    MONGODB_MAX_POOL_SIZE: int = 50  # Support 50 concurrent operations
    MONGODB_MAX_IDLE_TIME_MS: int = 300000  # 5 minutes
    MONGODB_TIMEOUT_MS: int = 30000  # 30 seconds for operations

    # Simulation - HIGH PERFORMANCE
    SIMULATION_SEED: int = 42
    SIMULATION_MONTHS: int = 24
    NUM_CLIENTS: int = 50
    ENABLE_PARALLEL_PROCESSING: bool = True  # Process clients in parallel
    MAX_WORKERS: int = 8  # CPU cores for parallel processing

    # Agent Configuration - STRESS OPTIMIZED
    AGENT_TIMEOUT_SECONDS: int = 60  # Increased for complex operations
    MAX_CONCURRENT_AGENTS: int = 10  # Support higher concurrency
    AGENT_RETRY_ATTEMPTS: int = 3  # Retry on failure
    AGENT_RETRY_DELAY_SECONDS: int = 2

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/yubi_wealth.log"
    ENABLE_PERFORMANCE_LOGGING: bool = True  # Log latency metrics

    # Financial Parameters
    RISK_FREE_RATE: float = 0.02  # 2% annual risk-free rate
    DEFAULT_RISK_AVERSION: float = 2.5
    REBALANCE_THRESHOLD: float = 0.05  # 5% drift threshold
    TRANSACTION_COST_BPS: float = 10.0  # 10 basis points
    MIN_TRADE_SIZE: float = 100.0  # Minimum trade size

    # Performance Optimization
    ENABLE_CACHING: bool = True  # Cache market data, client info
    CACHE_TTL_SECONDS: int = 300  # 5 minutes cache
    BATCH_SIZE: int = 100  # Batch operations for efficiency
    
    # Stress Testing Parameters
    ENABLE_CIRCUIT_BREAKER: bool = True  # Circuit breaker for failures
    CIRCUIT_BREAKER_THRESHOLD: int = 5  # Failures before circuit opens
    CIRCUIT_BREAKER_TIMEOUT: int = 60  # Seconds before retry
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 1000
    
    # Health Checks
    HEALTH_CHECK_INTERVAL_SECONDS: int = 30
    ENABLE_HEALTH_ENDPOINT: bool = True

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
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.ENVIRONMENT.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.ENVIRONMENT.lower() in ("development", "dev")


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Convenience exports
settings = get_settings()
