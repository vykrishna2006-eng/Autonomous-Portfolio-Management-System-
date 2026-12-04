"""Simulation API endpoints."""

import asyncio
import logging
from datetime import datetime
from typing import Dict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.models.simulation import SimulationRun, SimulationStatus
from src.simulation.simulation_engine import SimulationEngine
from src.models.client import Client
from src.models.market import Asset
from src.models.portfolio import Portfolio

router = APIRouter()
logger = logging.getLogger(__name__)


class SimulationRequest(BaseModel):
    """Simulation request schema."""
    num_clients: int = 10
    simulation_months: int = 6
    scenario: str = "NORMAL"
    random_seed: int = 42


@router.post("/simulation/run")
async def run_simulation(request: SimulationRequest) -> Dict:
    """Start a new simulation run."""
    
    # Limit to reasonable values for performance
    if request.num_clients > 50:
        request.num_clients = 50
    if request.simulation_months > 24:
        request.simulation_months = 24
    
    try:
        engine = SimulationEngine(random_seed=request.random_seed)
        
        # Initialize simulation
        simulation = await engine.initialize_simulation(
            num_clients=request.num_clients,
            simulation_months=request.simulation_months,
            scenario=request.scenario,
        )
        
        # Setup data  
        logger.info(f"Setting up simulation {simulation.run_id}")
        await engine.setup_simulation_data(simulation)
        
        # Run simulation with timeout
        logger.info(f"Running simulation {simulation.run_id}")
        result = await asyncio.wait_for(
            engine.run_simulation(simulation),
            timeout=180.0  # 3 minute timeout
        )
        
        return {
            "success": True,
            "simulation_id": result.run_id,
            "status": result.status.value,
            "results": {
                "trades_proposed": result.total_trades_proposed,
                "trades_executed": result.total_trades_executed,
                "trades_rejected": result.total_trades_rejected,
                "compliance_breaches": result.compliance_breaches,
                "duration_seconds": result.duration_seconds,
            },
        }
        
    except asyncio.TimeoutError:
        logger.error("Simulation timed out")
        raise HTTPException(status_code=408, detail="Simulation timed out after 3 minutes")
    except Exception as e:
        logger.error(f"Simulation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.get("/simulation/{run_id}")
async def get_simulation(run_id: str):
    """Get simulation results."""
    simulation = await SimulationRun.find_one(SimulationRun.run_id == run_id)
    
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    return {
        "run_id": simulation.run_id,
        "status": simulation.status.value,
        "num_clients": simulation.num_clients,
        "simulation_months": simulation.simulation_months,
        "scenario": simulation.market_scenario.value,
        "progress_percent": simulation.progress_percent,
        "current_month": simulation.current_month,
        "trades_proposed": simulation.total_trades_proposed,
        "trades_executed": simulation.total_trades_executed,
        "trades_rejected": simulation.total_trades_rejected,
        "compliance_breaches": simulation.compliance_breaches,
        "aggregate_metrics": simulation.aggregate_metrics,
        "client_results": simulation.client_results,
    }


@router.get("/simulation/list")
async def list_simulations():
    """List all simulation runs."""
    try:
        # Get all simulations, sorted by creation date (newest first)
        simulations = await SimulationRun.find().to_list()
        
        # Sort in Python
        simulations.sort(key=lambda x: x.created_at, reverse=True)
        
        return {
            "simulations": [
                {
                    "run_id": s.run_id,
                    "name": s.name,
                    "status": s.status.value,
                    "num_clients": s.num_clients,
                    "simulation_months": s.simulation_months,
                    "created_at": s.created_at.isoformat(),
                }
                for s in simulations
            ]
        }
    except Exception as e:
        logger.error(f"Error listing simulations: {e}", exc_info=True)
        return {"simulations": []}


@router.get("/simulation/health")
async def simulation_health():
    """Check simulation system health."""
    try:
        # Check if we have clients
        client_count = await Client.count_documents()
        
        # Check if we have assets
        asset_count = await Asset.count_documents()
        
        # Check if we have portfolios
        portfolio_count = await Portfolio.count_documents()
        
        return {
            "status": "healthy",
            "clients": client_count,
            "assets": asset_count,
            "portfolios": portfolio_count,
            "ready": client_count > 0 and asset_count > 0,
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
        }
