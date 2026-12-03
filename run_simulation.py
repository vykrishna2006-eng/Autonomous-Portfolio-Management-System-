#!/usr/bin/env python3
"""
Quick start script for Yubi Wealth simulation.
Runs the complete 24-month simulation with 50 clients.
"""

import asyncio
import logging
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, ".")

from src.core.config import settings
from src.database.mongodb import mongodb
from src.simulation.simulation_engine import SimulationEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Run the simulation."""
    start_time = datetime.now()
    
    logger.info("=" * 80)
    logger.info("Yubi Wealth - Autonomous Portfolio Management Simulation")
    logger.info("=" * 80)
    
    try:
        # Connect to database
        logger.info("Connecting to MongoDB...")
        await mongodb.connect()
        logger.info("✓ Database connected")
        
        # Initialize simulation engine
        logger.info("Initializing simulation engine...")
        engine = SimulationEngine(random_seed=settings.SIMULATION_SEED)
        
        # Create simulation
        logger.info(f"Creating simulation: {settings.NUM_CLIENTS} clients, {settings.SIMULATION_MONTHS} months")
        simulation = await engine.initialize_simulation(
            num_clients=settings.NUM_CLIENTS,
            simulation_months=settings.SIMULATION_MONTHS,
            scenario="NORMAL",
        )
        logger.info(f"✓ Simulation created: {simulation.run_id}")
        
        # Setup simulation data
        logger.info("Setting up simulation data (assets, prices, clients, portfolios)...")
        setup_summary = await engine.setup_simulation_data(simulation)
        logger.info(f"✓ Setup complete:")
        logger.info(f"  - Assets: {setup_summary['assets_created']}")
        logger.info(f"  - Prices generated: {setup_summary['prices_generated']}")
        logger.info(f"  - Clients: {setup_summary['clients_created']}")
        logger.info(f"  - Portfolios: {setup_summary['portfolios_created']}")
        
        # Run simulation
        logger.info("Running 24-month simulation...")
        logger.info("This will process monthly rebalancing for all portfolios")
        
        result = await engine.run_simulation(simulation)
        
        logger.info("=" * 80)
        logger.info("SIMULATION COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Simulation ID: {result.run_id}")
        logger.info(f"Status: {result.status.value}")
        logger.info(f"Duration: {result.duration_seconds:.2f} seconds")
        logger.info("")
        logger.info("Results:")
        logger.info(f"  Trades Proposed: {result.total_trades_proposed}")
        logger.info(f"  Trades Executed: {result.total_trades_executed}")
        logger.info(f"  Trades Rejected: {result.total_trades_rejected}")
        logger.info(f"  Compliance Breaches: {result.compliance_breaches}")
        logger.info("")
        
        if result.aggregate_metrics:
            logger.info("Aggregate Metrics:")
            for key, value in result.aggregate_metrics.items():
                logger.info(f"  {key}: {value}")
        
        logger.info("=" * 80)
        
        # Calculate execution time
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"Total execution time: {elapsed:.2f} seconds")
        
        if elapsed < 180:
            logger.info("✓ Completed within 3-minute requirement")
        else:
            logger.warning(f"⚠ Exceeded 3-minute requirement by {elapsed - 180:.2f} seconds")
        
    except Exception as e:
        logger.error(f"❌ Simulation failed: {e}", exc_info=True)
        sys.exit(1)
    finally:
        await mongodb.close()


if __name__ == "__main__":
    asyncio.run(main())
