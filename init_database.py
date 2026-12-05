"""Initialize database with sample data for Yubi Wealth - SIMPLE VERSION."""

import asyncio
import logging
from datetime import datetime

from src.database.mongodb import mongodb
from src.models.client import Client, InvestmentObjective, RiskProfile, InvestmentConstraints
from src.models.portfolio import Portfolio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_clients():
    """Create 50 sample clients with varied profiles."""
    logger.info("Creating 50 sample clients...")
    
    risk_profiles = [RiskProfile.CONSERVATIVE, RiskProfile.MODERATE, RiskProfile.AGGRESSIVE]
    objectives = [
        InvestmentObjective.CAPITAL_PRESERVATION,
        InvestmentObjective.INCOME_GENERATION,
        InvestmentObjective.BALANCED_GROWTH,
        InvestmentObjective.CAPITAL_GROWTH,
        InvestmentObjective.AGGRESSIVE_GROWTH,
    ]
    
    clients_created = 0
    
    for i in range(1, 51):
        client_id = f"C{i:03d}"
        
        # Check if client already exists
        existing = await Client.find_one(Client.client_id == client_id)
        if existing:
            logger.info(f"Client {client_id} already exists, skipping...")
            continue
        
        # Vary risk profiles
        risk_profile = risk_profiles[i % 3]
        objective = objectives[i % 5]
        
        # Set constraints based on risk profile
        if risk_profile == RiskProfile.CONSERVATIVE:
            constraints = InvestmentConstraints(
                max_equity_allocation=40.0,
                min_equity_allocation=0.0,
                max_bond_allocation=80.0,
                min_bond_allocation=30.0,
                max_cash_allocation=50.0,
                min_cash_allocation=10.0,
                max_single_asset_allocation=15.0,
                max_sector_concentration=25.0,
            )
        elif risk_profile == RiskProfile.MODERATE:
            constraints = InvestmentConstraints(
                max_equity_allocation=70.0,
                min_equity_allocation=30.0,
                max_bond_allocation=60.0,
                min_bond_allocation=10.0,
                max_cash_allocation=30.0,
                min_cash_allocation=5.0,
                max_single_asset_allocation=20.0,
                max_sector_concentration=30.0,
            )
        else:  # AGGRESSIVE
            constraints = InvestmentConstraints(
                max_equity_allocation=95.0,
                min_equity_allocation=60.0,
                max_bond_allocation=30.0,
                min_bond_allocation=0.0,
                max_cash_allocation=20.0,
                min_cash_allocation=2.0,
                max_single_asset_allocation=25.0,
                max_sector_concentration=40.0,
            )
        
        # Create client
        initial_capital = 1_000_000.0  # $1M per client
        
        client = Client(
            client_id=client_id,
            name=f"Client {i:03d}",
            email=f"client{i:03d}@yubiwealth.com",
            risk_profile=risk_profile,
            investment_objective=objective,
            investment_horizon_years=10 + (i % 20),  # 10-30 years
            initial_capital=initial_capital,
            current_value=initial_capital,
            constraints=constraints,
            status="ACTIVE",
        )
        
        await client.insert()
        
        # Create portfolio for this client
        portfolio = Portfolio(
            portfolio_id=f"P{i:03d}",
            client_id=client_id,
            total_value=initial_capital,
            cash_balance=initial_capital,  # Start with all cash
            invested_value=0,  # Required field
            total_invested=0,
            total_return=0,  # Required field
            total_returns=0,
            inception_date=datetime(2022, 1, 1),
        )
        
        await portfolio.insert()
        
        clients_created += 1
        
        if clients_created % 10 == 0:
            logger.info(f"Created {clients_created}/50 clients...")
    
    logger.info(f"✅ Created {clients_created} new clients with portfolios")
    
    # Verify
    total_clients = await Client.find().count()
    total_portfolios = await Portfolio.find().count()
    total_aum = total_clients * 1_000_000
    
    logger.info(f"📊 Total clients: {total_clients}")
    logger.info(f"📊 Total portfolios: {total_portfolios}")
    logger.info(f"💰 Total AUM: ${total_aum:,.2f}")


async def main():
    """Main initialization function."""
    try:
        # Connect to MongoDB
        await mongodb.connect()
        
        # Initialize clients
        await init_clients()
        
        logger.info("✅ Database initialization complete!")
        logger.info("🌐 Refresh your browser to see the data!")
        
    except Exception as e:
        logger.error(f"❌ Initialization failed: {e}", exc_info=True)
    finally:
        await mongodb.close()


if __name__ == "__main__":
    asyncio.run(main())
