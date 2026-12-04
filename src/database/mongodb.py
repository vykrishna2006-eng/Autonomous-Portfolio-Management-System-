"""
MongoDB connection and initialization management.
ENHANCED FOR HIGH PERFORMANCE & STRESS TESTING
"""

import logging
import certifi
from typing import Optional

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection manager with production-grade reliability."""

    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None

    @classmethod
    async def connect(cls, max_retries: int = 5) -> None:
        """
        Establish MongoDB connection with retry logic and connection pooling.
        
        PRODUCTION FEATURES:
        - Automatic retry with exponential backoff
        - Large connection pool (50 connections)
        - Extended timeouts for high-stress scenarios
        - TLS/SSL with certificate verification
        """
        retry_count = 0
        last_exception = None
        
        while retry_count < max_retries:
            try:
                logger.info(f"Connecting to MongoDB: {settings.DATABASE_NAME} (attempt {retry_count + 1}/{max_retries})")

                # PRODUCTION-GRADE CONNECTION SETTINGS
                cls.client = AsyncIOMotorClient(
                    settings.MONGODB_URI,
                    # Security
                    tls=True,
                    tlsCAFile=certifi.where(),
                    tlsAllowInvalidCertificates=False,
                    
                    # Timeouts - Extended for high-stress scenarios
                    serverSelectionTimeoutMS=30000,  # 30 seconds
                    connectTimeoutMS=30000,
                    socketTimeoutMS=30000,
                    heartbeatFrequencyMS=10000,
                    
                    # Connection Pooling - Large pool for concurrent operations
                    minPoolSize=10,
                    maxPoolSize=50,  # Support 50 concurrent operations
                    maxIdleTimeMS=300000,  # 5 minutes
                    
                    # Write Concerns for durability
                    w="majority",
                    journal=True,
                    wtimeoutMS=10000,
                    
                    # Read Preferences for performance
                    readPreference="primaryPreferred",
                    
                    # Retry behavior
                    retryWrites=True,
                    retryReads=True,
                    
                    # Compression for network efficiency
                    compressors="snappy,zlib",
                )

                # Get database
                cls.db = cls.client[settings.DATABASE_NAME]

                # Test connection with ping
                await cls.client.admin.command("ping")
                logger.info("✅ MongoDB connection established successfully with production settings")

                # Initialize Beanie with document models
                await cls._initialize_beanie()
                
                # Success - break retry loop
                return

            except Exception as e:
                last_exception = e
                retry_count += 1
                logger.warning(f"MongoDB connection attempt {retry_count} failed: {e}")
                
                if retry_count < max_retries:
                    # Exponential backoff: 2, 4, 8, 16 seconds
                    wait_time = 2 ** retry_count
                    logger.info(f"Retrying in {wait_time} seconds...")
                    import asyncio
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"Failed to connect to MongoDB after {max_retries} attempts")
                    raise last_exception

    @classmethod
    async def _initialize_beanie(cls) -> None:
        """Initialize Beanie ODM with all document models."""
        from src.models.audit import AuditLog
        from src.models.client import Client, InvestmentPolicy
        from src.models.compliance import ComplianceCheck
        from src.models.decision import AgentDecision
        from src.models.market import Asset, MarketPrice
        from src.models.portfolio import Holding, Portfolio, PortfolioSnapshot
        from src.models.simulation import SimulationRun
        from src.models.trade import TradeOrder

        document_models = [
            # Client and policies
            Client,
            InvestmentPolicy,
            # Market data
            Asset,
            MarketPrice,
            # Portfolio data
            Portfolio,
            Holding,
            PortfolioSnapshot,
            # Trading
            TradeOrder,
            # Agent decisions
            AgentDecision,
            # Compliance
            ComplianceCheck,
            # Audit
            AuditLog,
            # Simulation
            SimulationRun,
        ]

        await init_beanie(database=cls.db, document_models=document_models)
        logger.info("✅ Beanie ODM initialized with document models")

    @classmethod
    async def close(cls) -> None:
        """Close MongoDB connection gracefully."""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB connection closed gracefully")
            cls.client = None
            cls.db = None

    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        """Get the current database instance."""
        if cls.db is None:
            raise RuntimeError("Database not initialized. Call connect() first.")
        return cls.db
    
    @classmethod
    async def health_check(cls) -> bool:
        """
        Perform health check on MongoDB connection.
        Returns True if healthy, False otherwise.
        """
        try:
            if cls.client is None:
                return False
            await cls.client.admin.command("ping")
            return True
        except Exception as e:
            logger.error(f"MongoDB health check failed: {e}")
            return False


# Convenience alias
mongodb = MongoDB
