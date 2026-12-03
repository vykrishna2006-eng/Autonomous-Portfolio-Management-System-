"""Simulation API endpoints."""

from typing import Dict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.models.simulation import SimulationRun
from src.simulation.simulation_engine import SimulationEngine

router = APIRouter()


class SimulationRequest(BaseModel):
    """Simulation request schema."""
    num_clients: int = 50
    simulation_months: int = 24
    scenario: str = "NORMAL"
    random_seed: int = 42


@router.post("/simulation/run")
async def run_simulation(request: SimulationRequest) -> Dict:
    """Start a new simulation run."""
    
    engine = SimulationEngine(random_seed=request.random_seed)
    
    # Initialize simulation
    simulation = await engine.initialize_simulation(
        num_clients=request.num_clients,
        simulation_months=request.simulation_months,
        scenario=request.scenario,
    )
    
    # Setup data
    setup_summary = await engine.setup_simulation_data(simulation)
    
    # Run simulation
    result = await engine.run_simulation(simulation)
    
    return {
        "success": True,
        "simulation_id": result.run_id,
        "status": result.status.value,
        "setup_summary": setup_summary,
        "results": {
            "trades_proposed": result.total_trades_proposed,
            "trades_executed": result.total_trades_executed,
            "trades_rejected": result.total_trades_rejected,
            "compliance_breaches": result.compliance_breaches,
            "duration_seconds": result.duration_seconds,
        },
    }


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
    simulations = await SimulationRun.find().sort(-SimulationRun.created_at).to_list()
    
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
