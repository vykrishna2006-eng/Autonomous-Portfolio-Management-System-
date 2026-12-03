"""Client API endpoints."""

from typing import List

from fastapi import APIRouter, HTTPException

from src.models.client import Client
from src.schemas.responses import ClientSummary

router = APIRouter()


@router.get("/clients", response_model=List[ClientSummary])
async def list_clients():
    """List all clients."""
    clients = await Client.find().to_list()
    
    return [
        ClientSummary(
            client_id=c.client_id,
            name=c.name,
            risk_profile=c.risk_profile.value,
            investment_objective=c.investment_objective.value,
            current_value=c.current_value,
            total_return=0.0,  # TODO: Calculate from portfolio
            status=c.status,
        )
        for c in clients
    ]


@router.get("/clients/{client_id}")
async def get_client(client_id: str):
    """Get client details."""
    client = await Client.find_one(Client.client_id == client_id)
    
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    return {
        "client_id": client.client_id,
        "name": client.name,
        "email": client.email,
        "risk_profile": client.risk_profile.value,
        "investment_objective": client.investment_objective.value,
        "investment_horizon_years": client.investment_horizon_years,
        "initial_capital": client.initial_capital,
        "current_value": client.current_value,
        "constraints": client.constraints.dict(),
        "status": client.status,
    }
