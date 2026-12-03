"""
MongoDB connection and initialization management.
"""

import logging
import certifi
from typing import Optional

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection manager."""

    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None

    @classmethod
    async def connect(cls) -> None:
        """Establish MongoDB connection and initialize Beanie ODM."""
        try:
            logger.info(f"Connecting to MongoDB: {settings.DATABASE_NAME}")

            # Create MongoDB client with proper TLS configuration
            cls.client = AsyncIOMotorClient(
                settings.MONGODB_URI,
                tls=True,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=15000,
                connectTimeoutMS=20000,
                socketTimeoutMS=20000,
                minPoolSize=settings.MONGODB_MIN_POOL_SIZE,
                maxPoolSize=settings.MONGODB_MAX_POOL_SIZE,
            )

            # Get database
            cls.db = cls.client[settings.DATABASE_NAME]

            # Test connection
            await cls.client.admin.command("ping")
            logger.info("MongoDB connection established successfully")

            # Initialize Beanie with document models
            await cls._initialize_beanie()

        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise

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
        logger.info("Beanie ODM initialized with document models")

    @classmethod
    async def close(cls) -> None:
        """Close MongoDB connection."""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB connection closed")
            cls.client = None
            cls.db = None

    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        """Get the current database instance."""
        if cls.db is None:
            raise RuntimeError("Database not initialized. Call connect() first.")
        return cls.db


# Convenience alias
mongodb = MongoDB
