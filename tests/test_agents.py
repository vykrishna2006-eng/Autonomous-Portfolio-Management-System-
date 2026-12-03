"""
Tests for autonomous agents.
"""

import pytest
import numpy as np

from src.analytics.financial_metrics import FinancialMetrics


def test_sharpe_ratio_calculation():
    """Test Sharpe ratio calculation."""
    # Generate sample returns
    np.random.seed(42)
    returns = np.random.normal(0.08 / 252, 0.15 / np.sqrt(252), 252).tolist()
    
    sharpe = FinancialMetrics.sharpe_ratio(returns, risk_free_rate=0.02)
    
    assert isinstance(sharpe, float)
    assert -5 < sharpe < 5, "Sharpe ratio should be in reasonable range"


def test_max_drawdown_calculation():
    """Test maximum drawdown calculation."""
    # Create portfolio with known drawdown
    values = [100, 110, 105, 95, 90, 100, 105]
    
    max_dd, peak_idx, trough_idx = FinancialMetrics.max_drawdown(values)
    
    assert max_dd < 0, "Max drawdown should be negative"
    assert peak_idx < trough_idx, "Peak should come before trough"


def test_volatility_calculation():
    """Test volatility calculation."""
    returns = [0.01, -0.02, 0.015, -0.01, 0.02]
    
    vol = FinancialMetrics.volatility(returns, annualize=False)
    
    assert vol > 0, "Volatility should be positive"
    assert isinstance(vol, float)


def test_var_calculation():
    """Test Value at Risk calculation."""
    np.random.seed(42)
    returns = np.random.normal(0, 0.02, 100).tolist()
    
    var = FinancialMetrics.value_at_risk(
        returns, confidence_level=0.95, portfolio_value=1000000
    )
    
    assert var >= 0, "VaR should be non-negative"
    assert var < 1000000, "VaR should be less than portfolio value"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
