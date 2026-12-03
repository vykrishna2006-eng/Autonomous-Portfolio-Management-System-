"""
Market Agent - Generates market signals and scenario data.
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List

import numpy as np

from src.agents.base_agent import BaseAgent
from src.models.decision import AgentType, DecisionType
from src.models.market import Asset, MarketPrice

logger = logging.getLogger(__name__)


class MarketAgent(BaseAgent):
    """
    Market Agent processes market data, generates return forecasts,
    and provides market condition analysis.
    """

    def __init__(self):
        super().__init__(AgentType.MARKET, "MarketAnalyzer")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze market conditions and generate forecasts.
        
        Args:
            context: Contains date, scenario, tickers
            
        Returns:
            Market analysis and forecasts
        """
        current_date = context.get("date", datetime.utcnow())
        scenario = context.get("scenario", "NORMAL")
        tickers = context.get("tickers", [])
        
        if not tickers:
            # Get all tradable assets
            assets = await Asset.find(Asset.is_tradable == True).to_list()
            tickers = [asset.ticker for asset in assets]
        
        # Get market data
        market_data = await self._get_market_data(tickers, current_date)
        
        # Analyze market conditions
        market_conditions = self._analyze_market_conditions(market_data, scenario)
        
        # Generate return forecasts
        forecasts = await self._generate_forecasts(tickers, market_data, scenario)
        
        # Calculate market sentiment
        sentiment = self._calculate_sentiment(market_data, market_conditions)
        
        # Generate recommendations
        recommendations = []
        if market_conditions["regime"] == "BULLISH":
            recommendations.append("Favorable conditions for equity exposure")
        elif market_conditions["regime"] == "BEARISH":
            recommendations.append("Consider defensive positioning")
        elif market_conditions["regime"] == "HIGH_VOLATILITY":
            recommendations.append("Increased volatility - monitor risk limits")
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Market Regime": market_conditions["regime"],
            "Volatility Level": market_conditions["volatility_level"],
            "Sentiment": sentiment["overall"],
            "Risk Assessment": market_conditions["risk_level"],
        })
        
        return {
            "decision_type": DecisionType.ANALYSIS,
            "market_conditions": market_conditions,
            "forecasts": forecasts,
            "sentiment": sentiment,
            "current_prices": market_data.get("current_prices", {}),
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 0.75,  # Moderate confidence for market predictions
        }

    async def _get_market_data(
        self, tickers: List[str], current_date: datetime
    ) -> Dict[str, Any]:
        """
        Retrieve market data for analysis.
        
        Args:
            tickers: List of asset tickers
            current_date: Current simulation date
            
        Returns:
            Market data dictionary
        """
        # Get recent prices (last 30 days)
        lookback_date = current_date - timedelta(days=30)
        
        prices_by_ticker = {}
        current_prices = {}
        returns_by_ticker = {}
        
        for ticker in tickers:
            # Get historical prices
            prices = await MarketPrice.find(
                MarketPrice.ticker == ticker,
                MarketPrice.date >= lookback_date,
                MarketPrice.date <= current_date,
            ).sort(("date", 1)).to_list()
            
            if prices:
                price_values = [p.close_price for p in prices]
                prices_by_ticker[ticker] = price_values
                current_prices[ticker] = price_values[-1]
                
                # Calculate returns
                if len(price_values) > 1:
                    returns = np.diff(price_values) / price_values[:-1]
                    returns_by_ticker[ticker] = returns.tolist()
        
        return {
            "prices": prices_by_ticker,
            "current_prices": current_prices,
            "returns": returns_by_ticker,
            "date": current_date,
        }

    def _analyze_market_conditions(
        self, market_data: Dict[str, Any], scenario: str
    ) -> Dict[str, Any]:
        """
        Analyze current market conditions.
        
        Args:
            market_data: Market data dictionary
            scenario: Market scenario name
            
        Returns:
            Market conditions analysis
        """
        # Calculate aggregate metrics
        all_returns = []
        for returns in market_data.get("returns", {}).values():
            all_returns.extend(returns)
        
        if all_returns:
            volatility = np.std(all_returns) * np.sqrt(252)  # Annualized
            mean_return = np.mean(all_returns) * 252  # Annualized
        else:
            volatility = 0.15  # Default 15% volatility
            mean_return = 0.08  # Default 8% return
        
        # Determine market regime based on scenario
        regime_map = {
            "NORMAL": "NORMAL",
            "BULLISH": "BULLISH",
            "BEARISH": "BEARISH",
            "HIGH_VOLATILITY": "HIGH_VOLATILITY",
            "CRISIS": "CRISIS",
        }
        regime = regime_map.get(scenario, "NORMAL")
        
        # Determine volatility level
        if volatility < 0.15:
            volatility_level = "LOW"
        elif volatility < 0.25:
            volatility_level = "MODERATE"
        else:
            volatility_level = "HIGH"
        
        # Determine risk level
        if regime in ["CRISIS", "HIGH_VOLATILITY"]:
            risk_level = "HIGH"
        elif regime == "BEARISH":
            risk_level = "ELEVATED"
        else:
            risk_level = "NORMAL"
        
        return {
            "regime": regime,
            "volatility": volatility,
            "mean_return": mean_return,
            "volatility_level": volatility_level,
            "risk_level": risk_level,
            "scenario": scenario,
        }

    async def _generate_forecasts(
        self, tickers: List[str], market_data: Dict[str, Any], scenario: str
    ) -> Dict[str, Dict[str, float]]:
        """
        Generate return and volatility forecasts for assets.
        
        Args:
            tickers: List of tickers
            market_data: Market data
            scenario: Market scenario
            
        Returns:
            Forecasts by ticker
        """
        forecasts = {}
        
        # Get assets for characteristics
        assets = await Asset.find(Asset.ticker.in_(tickers)).to_list()
        asset_dict = {a.ticker: a for a in assets}
        
        # Scenario adjustments
        scenario_adjustments = {
            "NORMAL": {"return_mult": 1.0, "vol_mult": 1.0},
            "BULLISH": {"return_mult": 1.5, "vol_mult": 0.8},
            "BEARISH": {"return_mult": 0.3, "vol_mult": 1.3},
            "HIGH_VOLATILITY": {"return_mult": 0.9, "vol_mult": 2.0},
            "CRISIS": {"return_mult": 0.1, "vol_mult": 2.5},
        }
        
        adj = scenario_adjustments.get(scenario, scenario_adjustments["NORMAL"])
        
        for ticker in tickers:
            asset = asset_dict.get(ticker)
            if not asset:
                continue
            
            # Apply scenario adjustments to asset characteristics
            expected_return = asset.expected_return * adj["return_mult"]
            volatility = asset.volatility * adj["vol_mult"]
            
            forecasts[ticker] = {
                "expected_return": expected_return,
                "volatility": volatility,
                "beta": asset.beta if asset.beta else 1.0,
            }
        
        return forecasts

    def _calculate_sentiment(
        self, market_data: Dict[str, Any], conditions: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate market sentiment indicators.
        
        Args:
            market_data: Market data
            conditions: Market conditions
            
        Returns:
            Sentiment analysis
        """
        regime = conditions["regime"]
        
        # Map regime to sentiment
        sentiment_map = {
            "BULLISH": "POSITIVE",
            "NORMAL": "NEUTRAL",
            "BEARISH": "NEGATIVE",
            "HIGH_VOLATILITY": "UNCERTAIN",
            "CRISIS": "FEARFUL",
        }
        
        overall_sentiment = sentiment_map.get(regime, "NEUTRAL")
        
        # Calculate sentiment score (-1 to 1)
        score_map = {
            "POSITIVE": 0.7,
            "NEUTRAL": 0.0,
            "NEGATIVE": -0.6,
            "UNCERTAIN": -0.2,
            "FEARFUL": -0.9,
        }
        
        return {
            "overall": overall_sentiment,
            "score": score_map.get(overall_sentiment, 0.0),
            "confidence": 0.75,
        }
