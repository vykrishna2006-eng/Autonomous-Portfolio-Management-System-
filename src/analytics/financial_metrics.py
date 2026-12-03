"""
Financial metrics calculations.
"""

import logging
from typing import List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


class FinancialMetrics:
    """
    Calculate portfolio performance and risk metrics.
    """

    @staticmethod
    def calculate_returns(
        prices: List[float], periods: int = 1
    ) -> Tuple[List[float], float, float]:
        """
        Calculate returns from price series.
        
        Args:
            prices: List of prices
            periods: Number of periods for return calculation
            
        Returns:
            Tuple of (returns_list, mean_return, std_return)
        """
        if len(prices) < 2:
            return [], 0.0, 0.0
        
        prices_array = np.array(prices)
        returns = np.diff(prices_array) / prices_array[:-1]
        
        return returns.tolist(), float(np.mean(returns)), float(np.std(returns))

    @staticmethod
    def annualized_return(total_return: float, periods: int, periods_per_year: int = 252) -> float:
        """
        Calculate annualized return.
        
        Args:
            total_return: Total return (as decimal, e.g., 0.15 for 15%)
            periods: Number of periods
            periods_per_year: Trading periods per year (252 for daily, 12 for monthly)
            
        Returns:
            Annualized return
        """
        if periods <= 0:
            return 0.0
        
        years = periods / periods_per_year
        if years == 0:
            return 0.0
        
        annualized = (1 + total_return) ** (1 / years) - 1
        return float(annualized)

    @staticmethod
    def volatility(returns: List[float], annualize: bool = True, periods_per_year: int = 252) -> float:
        """
        Calculate volatility (standard deviation of returns).
        
        Args:
            returns: List of returns
            annualize: Whether to annualize the volatility
            periods_per_year: Periods per year for annualization
            
        Returns:
            Volatility
        """
        if len(returns) < 2:
            return 0.0
        
        vol = float(np.std(returns))
        
        if annualize:
            vol *= np.sqrt(periods_per_year)
        
        return vol

    @staticmethod
    def sharpe_ratio(
        returns: List[float],
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252,
    ) -> float:
        """
        Calculate Sharpe ratio.
        
        Args:
            returns: List of returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Periods per year
            
        Returns:
            Sharpe ratio
        """
        if len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        mean_return = np.mean(returns_array) * periods_per_year
        vol = np.std(returns_array) * np.sqrt(periods_per_year)
        
        if vol == 0:
            return 0.0
        
        sharpe = (mean_return - risk_free_rate) / vol
        return float(sharpe)

    @staticmethod
    def sortino_ratio(
        returns: List[float],
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252,
    ) -> float:
        """
        Calculate Sortino ratio (uses downside deviation).
        
        Args:
            returns: List of returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Periods per year
            
        Returns:
            Sortino ratio
        """
        if len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        mean_return = np.mean(returns_array) * periods_per_year
        
        # Calculate downside deviation
        downside_returns = returns_array[returns_array < 0]
        if len(downside_returns) == 0:
            return float('inf') if mean_return > risk_free_rate else 0.0
        
        downside_std = np.std(downside_returns) * np.sqrt(periods_per_year)
        
        if downside_std == 0:
            return 0.0
        
        sortino = (mean_return - risk_free_rate) / downside_std
        return float(sortino)

    @staticmethod
    def max_drawdown(values: List[float]) -> Tuple[float, int, int]:
        """
        Calculate maximum drawdown.
        
        Args:
            values: List of portfolio values
            
        Returns:
            Tuple of (max_drawdown, peak_index, trough_index)
        """
        if len(values) < 2:
            return 0.0, 0, 0
        
        values_array = np.array(values)
        cummax = np.maximum.accumulate(values_array)
        drawdowns = (values_array - cummax) / cummax
        
        max_dd = float(np.min(drawdowns))
        trough_idx = int(np.argmin(drawdowns))
        
        # Find the peak before the trough
        peak_idx = int(np.argmax(values_array[:trough_idx + 1]))
        
        return max_dd, peak_idx, trough_idx

    @staticmethod
    def calculate_beta(
        portfolio_returns: List[float],
        market_returns: List[float],
    ) -> float:
        """
        Calculate portfolio beta relative to market.
        
        Args:
            portfolio_returns: Portfolio returns
            market_returns: Market returns
            
        Returns:
            Beta coefficient
        """
        if len(portfolio_returns) < 2 or len(market_returns) < 2:
            return 1.0
        
        if len(portfolio_returns) != len(market_returns):
            min_len = min(len(portfolio_returns), len(market_returns))
            portfolio_returns = portfolio_returns[:min_len]
            market_returns = market_returns[:min_len]
        
        port_array = np.array(portfolio_returns)
        market_array = np.array(market_returns)
        
        covariance = np.cov(port_array, market_array)[0, 1]
        market_variance = np.var(market_array)
        
        if market_variance == 0:
            return 1.0
        
        beta = covariance / market_variance
        return float(beta)

    @staticmethod
    def value_at_risk(
        returns: List[float],
        confidence_level: float = 0.95,
        portfolio_value: float = 1000000.0,
    ) -> float:
        """
        Calculate Value at Risk (VaR) using historical simulation.
        
        Args:
            returns: Historical returns
            confidence_level: Confidence level (e.g., 0.95 for 95%)
            portfolio_value: Current portfolio value
            
        Returns:
            VaR in currency units
        """
        if len(returns) < 10:
            return 0.0
        
        returns_array = np.array(returns)
        var_percentile = np.percentile(returns_array, (1 - confidence_level) * 100)
        
        var = -var_percentile * portfolio_value
        return float(var)

    @staticmethod
    def conditional_var(
        returns: List[float],
        confidence_level: float = 0.95,
        portfolio_value: float = 1000000.0,
    ) -> float:
        """
        Calculate Conditional Value at Risk (CVaR / Expected Shortfall).
        
        Args:
            returns: Historical returns
            confidence_level: Confidence level
            portfolio_value: Current portfolio value
            
        Returns:
            CVaR in currency units
        """
        if len(returns) < 10:
            return 0.0
        
        returns_array = np.array(returns)
        var_percentile = np.percentile(returns_array, (1 - confidence_level) * 100)
        
        # Calculate average of returns below VaR threshold
        tail_returns = returns_array[returns_array <= var_percentile]
        
        if len(tail_returns) == 0:
            return 0.0
        
        cvar = -np.mean(tail_returns) * portfolio_value
        return float(cvar)

    @staticmethod
    def information_ratio(
        portfolio_returns: List[float],
        benchmark_returns: List[float],
        periods_per_year: int = 252,
    ) -> float:
        """
        Calculate Information Ratio.
        
        Args:
            portfolio_returns: Portfolio returns
            benchmark_returns: Benchmark returns
            periods_per_year: Periods per year
            
        Returns:
            Information ratio
        """
        if len(portfolio_returns) < 2 or len(benchmark_returns) < 2:
            return 0.0
        
        if len(portfolio_returns) != len(benchmark_returns):
            min_len = min(len(portfolio_returns), len(benchmark_returns))
            portfolio_returns = portfolio_returns[:min_len]
            benchmark_returns = benchmark_returns[:min_len]
        
        port_array = np.array(portfolio_returns)
        bench_array = np.array(benchmark_returns)
        
        excess_returns = port_array - bench_array
        
        mean_excess = np.mean(excess_returns) * periods_per_year
        tracking_error = np.std(excess_returns) * np.sqrt(periods_per_year)
        
        if tracking_error == 0:
            return 0.0
        
        ir = mean_excess / tracking_error
        return float(ir)

    @staticmethod
    def calmar_ratio(
        returns: List[float],
        values: List[float],
        periods_per_year: int = 252,
    ) -> float:
        """
        Calculate Calmar Ratio (return / max drawdown).
        
        Args:
            returns: Returns series
            values: Portfolio values
            periods_per_year: Periods per year
            
        Returns:
            Calmar ratio
        """
        if len(returns) < 2 or len(values) < 2:
            return 0.0
        
        annual_return = np.mean(returns) * periods_per_year
        max_dd, _, _ = FinancialMetrics.max_drawdown(values)
        
        if max_dd == 0:
            return 0.0
        
        calmar = annual_return / abs(max_dd)
        return float(calmar)
