"""
Database initialization script.
Creates indexes and sets up initial configuration.
"""

import asyncio
import logging
import certifi

from motor.motor_asyncio import AsyncIOMotorClient

from src.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_indexes():
    """Create database indexes for optimal performance."""
    logger.info("Creating database indexes...")
    
    client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=15000,
        connectTimeoutMS=20000,
        socketTimeoutMS=20000,
    )
    db = client[settings.DATABASE_NAME]
    
    try:
        # Clients collection
        await db.clients.create_index("client_id", unique=True)
        await db.clients.create_index("status")
        await db.clients.create_index("risk_profile")
        logger.info("✓ Created indexes for clients collection")
        
        # Investment policies collection
        await db.investment_policies.create_index("policy_id", unique=True)
        await db.investment_policies.create_index("client_id")
        logger.info("✓ Created indexes for investment_policies collection")
        
        # Assets collection
        await db.assets.create_index("ticker", unique=True)
        await db.assets.create_index("asset_class")
        await db.assets.create_index("sector")
        logger.info("✓ Created indexes for assets collection")
        
        # Market prices collection
        await db.market_prices.create_index("ticker")
        await db.market_prices.create_index("date")
        await db.market_prices.create_index([("ticker", 1), ("date", -1)])
        await db.market_prices.create_index("simulation_scenario")
        logger.info("✓ Created indexes for market_prices collection")
        
        # Portfolios collection
        await db.portfolios.create_index("portfolio_id", unique=True)
        await db.portfolios.create_index("client_id")
        await db.portfolios.create_index("updated_at")
        logger.info("✓ Created indexes for portfolios collection")
        
        # Holdings collection
        await db.holdings.create_index("holding_id", unique=True)
        await db.holdings.create_index("portfolio_id")
        await db.holdings.create_index("client_id")
        await db.holdings.create_index("ticker")
        await db.holdings.create_index([("portfolio_id", 1), ("ticker", 1)])
        logger.info("✓ Created indexes for holdings collection")
        
        # Portfolio snapshots collection
        await db.portfolio_snapshots.create_index("snapshot_id", unique=True)
        await db.portfolio_snapshots.create_index("portfolio_id")
        await db.portfolio_snapshots.create_index("client_id")
        await db.portfolio_snapshots.create_index("snapshot_date")
        await db.portfolio_snapshots.create_index([("portfolio_id", 1), ("snapshot_date", -1)])
        await db.portfolio_snapshots.create_index("simulation_month")
        logger.info("✓ Created indexes for portfolio_snapshots collection")
        
        # Trade orders collection
        await db.trade_orders.create_index("order_id", unique=True)
        await db.trade_orders.create_index("client_id")
        await db.trade_orders.create_index("portfolio_id")
        await db.trade_orders.create_index("ticker")
        await db.trade_orders.create_index("status")
        await db.trade_orders.create_index("idempotency_key", unique=True)
        await db.trade_orders.create_index([("client_id", 1), ("created_at", -1)])
        await db.trade_orders.create_index([("portfolio_id", 1), ("status", 1)])
        logger.info("✓ Created indexes for trade_orders collection")
        
        # Agent decisions collection
        await db.agent_decisions.create_index("decision_id", unique=True)
        await db.agent_decisions.create_index("agent_type")
        await db.agent_decisions.create_index("client_id")
        await db.agent_decisions.create_index("portfolio_id")
        await db.agent_decisions.create_index("order_id")
        await db.agent_decisions.create_index("decision_time")
        await db.agent_decisions.create_index([("agent_type", 1), ("decision_time", -1)])
        await db.agent_decisions.create_index([("client_id", 1), ("decision_time", -1)])
        logger.info("✓ Created indexes for agent_decisions collection")
        
        # Compliance checks collection
        await db.compliance_checks.create_index("check_id", unique=True)
        await db.compliance_checks.create_index("check_type")
        await db.compliance_checks.create_index("client_id")
        await db.compliance_checks.create_index("portfolio_id")
        await db.compliance_checks.create_index("order_id")
        await db.compliance_checks.create_index("status")
        await db.compliance_checks.create_index("passed")
        await db.compliance_checks.create_index("checked_at")
        await db.compliance_checks.create_index([("client_id", 1), ("checked_at", -1)])
        await db.compliance_checks.create_index([("order_id", 1), ("check_type", 1)])
        logger.info("✓ Created indexes for compliance_checks collection")
        
        # Audit logs collection
        await db.audit_logs.create_index("log_id", unique=True)
        await db.audit_logs.create_index("event_type")
        await db.audit_logs.create_index("client_id")
        await db.audit_logs.create_index("timestamp")
        await db.audit_logs.create_index("severity")
        await db.audit_logs.create_index([("client_id", 1), ("timestamp", -1)])
        await db.audit_logs.create_index([("event_type", 1), ("timestamp", -1)])
        await db.audit_logs.create_index("simulation_run_id")
        logger.info("✓ Created indexes for audit_logs collection")
        
        # Simulation runs collection
        await db.simulation_runs.create_index("run_id", unique=True)
        await db.simulation_runs.create_index("status")
        await db.simulation_runs.create_index("created_at")
        await db.simulation_runs.create_index("market_scenario")
        logger.info("✓ Created indexes for simulation_runs collection")
        
        logger.info("✅ All indexes created successfully")
        
    except Exception as e:
        logger.error(f"❌ Error creating indexes: {e}")
        raise
    finally:
        client.close()


async def init_database():
    """Initialize database with indexes and configuration."""
    logger.info("Initializing Yubi Wealth database...")
    
    try:
        await create_indexes()
        logger.info("✅ Database initialization complete")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(init_database())
