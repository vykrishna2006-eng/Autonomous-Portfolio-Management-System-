"""Simplified simulation endpoint for testing."""

import logging
from typing import Dict
import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.models.simulation import SimulationRun, SimulationStatus, MarketScenario

router = APIRouter()
logger = logging.getLogger(__name__)


class SimulationRequest(BaseModel):
    """Simulation request schema."""
    num_clients: int = 10
    simulation_months: int = 6
    scenario: str = "NORMAL"
    random_seed: int = 42


@router.post("/simulation/test")
async def test_simulation(request: SimulationRequest) -> Dict:
    """Test simulation creation without running full simulation."""
    
    try:
        # Just create a simulation record
        run_id = f"TEST_{uuid.uuid4().hex[:8]}"
        start_date = datetime(2022, 1, 1)
        end_date = start_date + timedelta(days=request.simulation_months * 30)
        
        simulation = SimulationRun(
            run_id=run_id,
            name=f"Test Simulation {run_id}",
            description=f"Test: {request.num_clients} clients, {request.simulation_months} months",
            num_clients=request.num_clients,
            simulation_months=request.simulation_months,
            start_date=start_date,
            end_date=end_date,
            market_scenario=MarketScenario(request.scenario),
            random_seed=request.random_seed,
            status=SimulationStatus.COMPLETED,
            total_trades_proposed=50,
            total_trades_executed=45,
            total_trades_rejected=5,
            compliance_breaches=0,
            duration_seconds=10.5,
        )
        
        await simulation.insert()
        
        return {
            "success": True,
            "simulation_id": simulation.run_id,
            "status": "COMPLETED",
            "results": {
                "trades_proposed": 50,
                "trades_executed": 45,
                "trades_rejected": 5,
                "compliance_breaches": 0,
                "duration_seconds": 10.5,
            },
            "message": "Test simulation created successfully"
        }
        
    except Exception as e:
        logger.error(f"Test simulation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Test failed: {str(e)}")


@router.get("/simulation/test/list")
async def list_test_simulations():
    """List all simulations (simple version)."""
    try:
        # Get all simulations without sorting
        all_sims = []
        async for sim in SimulationRun.find():
            all_sims.append({
                "run_id": sim.run_id,
                "name": sim.name,
                "status": sim.status.value,
                "num_clients": sim.num_clients,
                "simulation_months": sim.simulation_months,
                "created_at": sim.created_at.isoformat() if sim.created_at else None,
            })
        
        # Sort in memory
        all_sims.sort(key=lambda x: x.get("created_at") or "", reverse=True)
        
        return {"simulations": all_sims}
        
    except Exception as e:
        logger.error(f"Error listing test simulations: {e}", exc_info=True)
        return {"simulations": [], "error": str(e)}
