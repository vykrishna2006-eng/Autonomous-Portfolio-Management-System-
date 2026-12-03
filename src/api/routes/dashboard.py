"""Dashboard API endpoints."""

from fastapi import APIRouter

from src.schemas.responses import DashboardMetrics
from src.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard():
    """Get executive dashboard metrics."""
    return await DashboardService.get_dashboard_metrics()
