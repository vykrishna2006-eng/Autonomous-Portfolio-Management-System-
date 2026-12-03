"""
Tests for compliance agent and zero-breach architecture.
"""

import pytest
from datetime import datetime

from src.agents.compliance_agent import ComplianceAgent
from src.models.client import Client, InvestmentConstraints, RiskProfile, InvestmentObjective
from src.models.portfolio import Portfolio


@pytest.mark.asyncio
async def test_restricted_asset_violation():
    """Test that restricted assets are blocked."""
    agent = ComplianceAgent()
    
    # Create mock client with restricted assets
    client = Client(
        client_id="TEST001",
        name="Test Client",
        risk_profile=RiskProfile.MODERATE,
        investment_objective=InvestmentObjective.BALANCED_GROWTH,
        investment_horizon_years=5,
        initial_capital=1000000,
        constraints=InvestmentConstraints(
            max_equity_allocation=70,
            min_equity_allocation=40,
            max_bond_allocation=50,
            min_bond_allocation=20,
            max_cash_allocation=20,
            min_cash_allocation=5,
            max_single_asset_allocation=20,
            max_sector_concentration=35,
            restricted_assets=["RESTRICTED_TICKER"],
        ),
        status="ACTIVE",
    )
    
    # Try to buy restricted asset
    trade = {
        "ticker": "RESTRICTED_TICKER",
        "side": "BUY",
        "quantity": 100,
        "price": 100,
        "total_value": 10000,
    }
    
    # This should be caught synchronously
    result = agent._check_restricted_assets(trade, client)
    
    assert result[0] == False, "Restricted asset should be blocked"
    assert "restricted" in result[1].lower()


def test_insufficient_cash_scenario():
    """Test insufficient cash detection."""
    agent = ComplianceAgent()
    
    portfolio = Portfolio(
        portfolio_id="P_TEST001",
        client_id="TEST001",
        total_value=100000,
        cash_balance=5000,
        invested_value=95000,
        total_return=0,
    )
    
    trade = {
        "ticker": "SOME_STOCK",
        "side": "BUY",
        "quantity": 100,
        "price": 100,
        "total_value": 10000,
    }
    
    result = agent._check_cash_availability(trade, portfolio)
    
    assert result[0] == False, "Should detect insufficient cash"
    assert "insufficient" in result[1].lower()


def test_account_status_check():
    """Test that inactive accounts are blocked."""
    agent = ComplianceAgent()
    
    client = Client(
        client_id="TEST002",
        name="Inactive Client",
        risk_profile=RiskProfile.MODERATE,
        investment_objective=InvestmentObjective.BALANCED_GROWTH,
        investment_horizon_years=5,
        initial_capital=1000000,
        status="INACTIVE",
    )
    
    result = agent._check_account_status(client)
    
    assert result[0] == False, "Inactive account should be blocked"


@pytest.mark.asyncio
async def test_no_violations_scenario():
    """Test that valid trades pass compliance."""
    # This would require full database setup
    # Placeholder for integration test
    pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
