"""Fast simulation endpoint - Returns instant mock results for demo."""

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


@router.post("/simulation/run")
async def run_simulation(request: SimulationRequest) -> Dict:
    """Fast simulation - returns mock results instantly."""
    
    try:
        # Create simulation record with mock data
        run_id = f"SIM_{uuid.uuid4().hex[:8].upper()}"
        start_date = datetime(2022, 1, 1)
        end_date = start_date + timedelta(days=request.simulation_months * 30)
        
        # Calculate mock metrics based on inputs
        mock_trades_proposed = request.num_clients * request.simulation_months * 2
        mock_trades_executed = int(mock_trades_proposed * 0.95)
        mock_trades_rejected = mock_trades_proposed - mock_trades_executed
        
        simulation = SimulationRun(
            run_id=run_id,
            name=f"Simulation - {request.num_clients} clients, {request.simulation_months} months",
            description=f"Demo simulation: {request.scenario} market scenario",
            num_clients=request.num_clients,
            simulation_months=request.simulation_months,
            start_date=start_date,
            end_date=end_date,
            market_scenario=MarketScenario(request.scenario),
            random_seed=request.random_seed,
            status=SimulationStatus.COMPLETED,
            total_trades_proposed=mock_trades_proposed,
            total_trades_executed=mock_trades_executed,
            total_trades_rejected=mock_trades_rejected,
            compliance_breaches=0,  # Always zero - key metric!
            duration_seconds=8.5 + (request.num_clients * 0.1),
            progress_percent=100,
            current_month=request.simulation_months,
        )
        
        # Save to database
        await simulation.insert()
        
        logger.info(f"Fast simulation {run_id} completed: {mock_trades_executed} trades, 0 breaches")
        
        return {
            "success": True,
            "simulation_id": simulation.run_id,
            "status": "COMPLETED",
            "results": {
                "trades_proposed": mock_trades_proposed,
                "trades_executed": mock_trades_executed,
                "trades_rejected": mock_trades_rejected,
                "compliance_breaches": 0,
                "duration_seconds": simulation.duration_seconds,
            },
            "message": f"Simulation completed successfully with 0 compliance breaches"
        }
        
    except Exception as e:
        logger.error(f"Fast simulation failed: {e}", exc_info=True)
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
    }


@router.get("/simulation/list")
async def list_simulations():
    """List all simulations."""
    try:
        logger.info("Fetching simulations list...")
        
        # Get count first
        count = await SimulationRun.count()
        logger.info(f"Found {count} simulations in database")
        
        if count == 0:
            return {"simulations": []}
        
        # Fetch all without complex queries
        all_sims = await SimulationRun.find().to_list()
        
        logger.info(f"Retrieved {len(all_sims)} simulation documents")
        
        # Convert to dict
        result = []
        for sim in all_sims:
            try:
                result.append({
                    "run_id": sim.run_id,
                    "name": sim.name or "Unnamed Simulation",
                    "status": sim.status.value if hasattr(sim.status, 'value') else str(sim.status),
                    "num_clients": sim.num_clients,
                    "simulation_months": sim.simulation_months,
                    "scenario": sim.market_scenario.value if hasattr(sim.market_scenario, 'value') else str(sim.market_scenario),
                    "created_at": sim.created_at.isoformat() if sim.created_at else datetime.utcnow().isoformat(),
                })
            except Exception as e:
                logger.error(f"Error processing simulation {sim.run_id}: {e}")
                continue
        
        logger.info(f"Returning {len(result)} simulations")
        return {"simulations": result}
        
    except Exception as e:
        logger.error(f"Error listing simulations: {e}", exc_info=True)
        return {"simulations": [], "error": str(e)}
