"""
Market data simulation using Geometric Brownian Motion.
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List

import numpy as np

from src.models.market import Asset, AssetClass, MarketPrice, Sector

logger = logging.getLogger(__name__)


class MarketSimulator:
    """
    Simulates market price movements using Geometric Brownian Motion.
    """

    def __init__(self, random_seed: int = 42):
        """
        Initialize market simulator.
        
        Args:
            random_seed: Random seed for reproducibility
        """
        self.random_seed = random_seed
        self.rng = np.random.RandomState(random_seed)

    async def create_asset_universe(self) -> List[Asset]:
        """
        Create a universe of assets for simulation.
        
        Returns:
            List of Asset documents
        """
        logger.info("Creating asset universe...")
        
        assets_data = [
            # Equities - Technology
            {"ticker": "TECH_A", "name": "Technology Large Cap A", "asset_class": AssetClass.EQUITY,
             "sector": Sector.TECHNOLOGY, "expected_return": 0.12, "volatility": 0.25, "beta": 1.2},
            {"ticker": "TECH_B", "name": "Technology Mid Cap B", "asset_class": AssetClass.EQUITY,
             "sector": Sector.TECHNOLOGY, "expected_return": 0.15, "volatility": 0.30, "beta": 1.3},
            
            # Equities - Healthcare
            {"ticker": "HEALTH_A", "name": "Healthcare Large Cap", "asset_class": AssetClass.EQUITY,
             "sector": Sector.HEALTHCARE, "expected_return": 0.10, "volatility": 0.20, "beta": 0.9},
            {"ticker": "HEALTH_B", "name": "Healthcare Biotech", "asset_class": AssetClass.EQUITY,
             "sector": Sector.HEALTHCARE, "expected_return": 0.18, "volatility": 0.35, "beta": 1.1},
            
            # Equities - Financial
            {"ticker": "FIN_A", "name": "Financial Services A", "asset_class": AssetClass.EQUITY,
             "sector": Sector.FINANCIAL, "expected_return": 0.09, "volatility": 0.22, "beta": 1.1},
            {"ticker": "FIN_B", "name": "Banking Sector B", "asset_class": AssetClass.EQUITY,
             "sector": Sector.FINANCIAL, "expected_return": 0.08, "volatility": 0.24, "beta": 1.2},
            
            # Equities - Consumer
            {"ticker": "CONS_A", "name": "Consumer Discretionary", "asset_class": AssetClass.EQUITY,
             "sector": Sector.CONSUMER_DISCRETIONARY, "expected_return": 0.11, "volatility": 0.23, "beta": 1.0},
            {"ticker": "CONS_B", "name": "Consumer Staples", "asset_class": AssetClass.EQUITY,
             "sector": Sector.CONSUMER_STAPLES, "expected_return": 0.07, "volatility": 0.15, "beta": 0.7},
            
            # Equities - Energy
            {"ticker": "ENGY_A", "name": "Energy Sector A", "asset_class": AssetClass.EQUITY,
             "sector": Sector.ENERGY, "expected_return": 0.10, "volatility": 0.28, "beta": 1.3},
            
            # Equities - Industrials
            {"ticker": "IND_A", "name": "Industrials A", "asset_class": AssetClass.EQUITY,
             "sector": Sector.INDUSTRIALS, "expected_return": 0.09, "volatility": 0.21, "beta": 1.0},
            
            # Bonds - Government
            {"ticker": "GOVT_10Y", "name": "10-Year Government Bond", "asset_class": AssetClass.BOND,
             "sector": Sector.GOVERNMENT, "expected_return": 0.03, "volatility": 0.05, "beta": 0.1},
            {"ticker": "GOVT_5Y", "name": "5-Year Government Bond", "asset_class": AssetClass.BOND,
             "sector": Sector.GOVERNMENT, "expected_return": 0.025, "volatility": 0.03, "beta": 0.05},
            
            # Bonds - Corporate
            {"ticker": "CORP_A", "name": "Corporate Bond A", "asset_class": AssetClass.BOND,
             "sector": Sector.CORPORATE, "expected_return": 0.05, "volatility": 0.08, "beta": 0.3},
            {"ticker": "CORP_B", "name": "High Yield Bond B", "asset_class": AssetClass.BOND,
             "sector": Sector.CORPORATE, "expected_return": 0.07, "volatility": 0.12, "beta": 0.5},
            
            # Cash
            {"ticker": "CASH_USD", "name": "US Dollar Cash", "asset_class": AssetClass.CASH,
             "sector": Sector.CASH_EQUIVALENT, "expected_return": 0.02, "volatility": 0.001, "beta": 0.0},
        ]
        
        assets = []
        for data in assets_data:
            # Check if asset already exists
            existing = await Asset.find_one(Asset.ticker == data["ticker"])
            if not existing:
                asset = Asset(**data)
                await asset.insert()
                assets.append(asset)
                logger.debug(f"Created asset: {data['ticker']}")
            else:
                assets.append(existing)
        
        logger.info(f"Created/loaded {len(assets)} assets")
        return assets

    async def simulate_price_history(
        self,
        assets: List[Asset],
        start_date: datetime,
        end_date: datetime,
        scenario: str = "NORMAL",
    ) -> None:
        """
        Simulate price history for assets using GBM.
        
        Args:
            assets: List of assets
            start_date: Simulation start date
            end_date: Simulation end date
            scenario: Market scenario
        """
        logger.info(f"Simulating price history from {start_date} to {end_date}, scenario: {scenario}")
        
        # Scenario parameters
        scenario_params = self._get_scenario_parameters(scenario)
        
        # Generate daily dates
        current_date = start_date
        dates = []
        while current_date <= end_date:
            dates.append(current_date)
            current_date += timedelta(days=1)
        
        num_days = len(dates)
        
        for asset in assets:
            # Adjust asset parameters based on scenario
            mu = asset.expected_return * scenario_params["return_mult"]
            sigma = asset.volatility * scenario_params["vol_mult"]
            
            # Starting price
            S0 = 100.0
            
            # Generate price path using GBM
            dt = 1 / 252  # Daily time step
            
            # Generate random shocks
            shocks = self.rng.normal(0, 1, num_days - 1)
            
            # Calculate prices
            prices = [S0]
            for shock in shocks:
                S_t = prices[-1]
                drift = (mu - 0.5 * sigma ** 2) * dt
                diffusion = sigma * np.sqrt(dt) * shock
                S_next = S_t * np.exp(drift + diffusion)
                prices.append(S_next)
            
            # Store prices in database
            for i, date in enumerate(dates):
                # Calculate OHLC (simplified - close is the main price)
                close = prices[i]
                open_price = close * (1 + self.rng.normal(0, 0.002))
                high = max(open_price, close) * (1 + abs(self.rng.normal(0, 0.005)))
                low = min(open_price, close) * (1 - abs(self.rng.normal(0, 0.005)))
                
                # Calculate return
                daily_return = (prices[i] - prices[i - 1]) / prices[i - 1] if i > 0 else 0.0
                
                market_price = MarketPrice(
                    ticker=asset.ticker,
                    date=date,
                    open_price=open_price,
                    high_price=high,
                    low_price=low,
                    close_price=close,
                    volume=self.rng.randint(100000, 1000000),
                    returns=daily_return,
                    is_simulated=True,
                    simulation_scenario=scenario,
                )
                
                await market_price.insert()
            
            logger.debug(f"Generated {num_days} prices for {asset.ticker}")
        
        logger.info(f"Completed price simulation for {len(assets)} assets")

    def _get_scenario_parameters(self, scenario: str) -> Dict[str, float]:
        """Get scenario adjustment parameters."""
        scenarios = {
            "NORMAL": {"return_mult": 1.0, "vol_mult": 1.0},
            "BULLISH": {"return_mult": 1.5, "vol_mult": 0.8},
            "BEARISH": {"return_mult": 0.3, "vol_mult": 1.3},
            "HIGH_VOLATILITY": {"return_mult": 0.9, "vol_mult": 2.0},
            "CRISIS": {"return_mult": -0.5, "vol_mult": 2.5},
        }
        return scenarios.get(scenario, scenarios["NORMAL"])

    async def get_price(self, ticker: str, date: datetime) -> float:
        """
        Get price for a ticker on a specific date.
        
        Args:
            ticker: Asset ticker
            date: Date
            
        Returns:
            Price (close price)
        """
        price_doc = await MarketPrice.find_one(
            MarketPrice.ticker == ticker,
            MarketPrice.date <= date,
        ).sort(("date", -1)).first_or_none()
        
        if price_doc:
            return price_doc.close_price
        
        # Fallback: get asset and return default price
        asset = await Asset.find_one(Asset.ticker == ticker)
        if asset:
            return 100.0
        
        raise ValueError(f"No price found for {ticker} on {date}")

    async def get_prices_for_date(self, date: datetime, tickers: List[str] = None) -> Dict[str, float]:
        """
        Get prices for multiple tickers on a specific date.
        
        Args:
            date: Date
            tickers: List of tickers (if None, get all)
            
        Returns:
            Dictionary of ticker -> price
        """
        query = {"date": {"$lte": date}}
        if tickers:
            query["ticker"] = {"$in": tickers}
        
        # Get latest prices for each ticker
        prices = {}
        
        if tickers:
            for ticker in tickers:
                price = await self.get_price(ticker, date)
                prices[ticker] = price
        else:
            # Get all tickers
            assets = await Asset.find().to_list()
            for asset in assets:
                price = await self.get_price(asset.ticker, date)
                prices[asset.ticker] = price
        
        return prices
