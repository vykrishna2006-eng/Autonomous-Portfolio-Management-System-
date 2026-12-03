"""
Compliance Agent - Enforces investment restrictions and suitability (DETERMINISTIC).
"""

import logging
from typing import Any, Dict, List, Tuple

from src.agents.base_agent import BaseAgent
from src.models.client import Client
from src.models.decision import AgentType, DecisionType
from src.models.portfolio import Holding, Portfolio
from src.models.trade import TradeOrder

logger = logging.getLogger(__name__)


class ComplianceAgent(BaseAgent):
    """
    Compliance Agent performs deterministic validation of trades against
    client mandates and investment restrictions. This is NOT an AI opinion -
    it's hard rule enforcement.
    """

    def __init__(self):
        super().__init__(AgentType.COMPLIANCE, "ComplianceValidator")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform deterministic compliance validation.
        
        Args:
            context: Contains client_id, portfolio_id, proposed_trade or order_id
            
        Returns:
            Compliance decision with PASS/FAIL
        """
        client_id = context.get("client_id")
        portfolio_id = context.get("portfolio_id")
        
        if not client_id:
            raise ValueError("client_id is required")
        
        # Fetch client and portfolio
        client = await Client.find_one(Client.client_id == client_id)
        if not client:
            raise ValueError(f"Client not found: {client_id}")
        
        portfolio = None
        if portfolio_id:
            portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        
        # Get the trade to validate
        trade = context.get("proposed_trade")
        order_id = context.get("order_id")
        
        if order_id and not trade:
            # Fetch trade order
            order = await TradeOrder.find_one(TradeOrder.order_id == order_id)
            if order:
                trade = {
                    "ticker": order.ticker,
                    "side": order.side.value,
                    "quantity": order.quantity,
                    "price": order.price or 0,
                    "total_value": order.total_value,
                }
        
        if not trade:
            raise ValueError("proposed_trade or order_id is required")
        
        # Perform all compliance checks
        violations = []
        checks_passed = []
        
        # 1. Check if account is active
        passed, msg = self._check_account_status(client)
        if passed:
            checks_passed.append("account_active")
        else:
            violations.append({"rule": "account_status", "message": msg})
        
        # 2. Check restricted assets
        passed, msg = self._check_restricted_assets(trade, client)
        if passed:
            checks_passed.append("no_restricted_assets")
        else:
            violations.append({"rule": "restricted_assets", "message": msg})
        
        # 3. Check asset class allowed
        passed, msg = await self._check_allowed_asset_classes(trade, client)
        if passed:
            checks_passed.append("asset_class_allowed")
        else:
            violations.append({"rule": "asset_class", "message": msg})
        
        # 4. Check cash availability (for buys)
        if portfolio and trade["side"] == "BUY":
            passed, msg = self._check_cash_availability(trade, portfolio)
            if passed:
                checks_passed.append("sufficient_cash")
            else:
                violations.append({"rule": "cash_availability", "message": msg})
        
        # 5. Check position limits (simulated post-trade portfolio)
        if portfolio:
            passed, msg = await self._check_position_limits(trade, client, portfolio)
            if passed:
                checks_passed.append("position_limits")
            else:
                violations.append({"rule": "position_limits", "message": msg})
        
        # 6. Check allocation limits (simulated post-trade)
        if portfolio:
            passed, msg = await self._check_allocation_limits(trade, client, portfolio)
            if passed:
                checks_passed.append("allocation_limits")
            else:
                violations.append({"rule": "allocation_limits", "message": msg})
        
        # Determine overall compliance status
        compliance_passed = len(violations) == 0
        
        # Generate recommendations
        recommendations = []
        if compliance_passed:
            recommendations.append("All compliance checks passed - trade approved")
        else:
            recommendations.append("Compliance violations detected - trade rejected")
            recommendations.extend([v["message"] for v in violations])
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Checks Performed": len(checks_passed) + len(violations),
            "Checks Passed": len(checks_passed),
            "Violations": len(violations),
            "Compliance Status": "PASS" if compliance_passed else "FAIL",
        })
        
        return {
            "decision_type": DecisionType.APPROVAL if compliance_passed else DecisionType.REJECTION,
            "compliance_passed": compliance_passed,
            "checks_passed": checks_passed,
            "violations": violations,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 1.0,  # 100% confidence - deterministic checks
        }

    def _check_account_status(self, client: Client) -> Tuple[bool, str]:
        """Check if client account is active."""
        if client.status != "ACTIVE":
            return False, f"Account status is {client.status}, not ACTIVE"
        return True, "Account is active"

    def _check_restricted_assets(
        self, trade: Dict[str, Any], client: Client
    ) -> Tuple[bool, str]:
        """Check if asset is in restricted list."""
        ticker = trade["ticker"]
        restricted = client.constraints.restricted_assets
        
        if ticker in restricted:
            return False, f"Asset {ticker} is in restricted assets list"
        return True, f"Asset {ticker} is not restricted"

    async def _check_allowed_asset_classes(
        self, trade: Dict[str, Any], client: Client
    ) -> Tuple[bool, str]:
        """Check if asset class is allowed."""
        # In production, fetch asset to get asset_class
        # Simplified: assume asset class is provided in context or fetch from DB
        from src.models.market import Asset
        
        ticker = trade["ticker"]
        asset = await Asset.find_one(Asset.ticker == ticker)
        
        if not asset:
            return False, f"Asset {ticker} not found in database"
        
        allowed_classes = client.constraints.allowed_asset_classes
        if asset.asset_class.value not in allowed_classes:
            return (
                False,
                f"Asset class {asset.asset_class.value} not in allowed classes: {allowed_classes}",
            )
        
        return True, f"Asset class {asset.asset_class.value} is allowed"

    def _check_cash_availability(
        self, trade: Dict[str, Any], portfolio: Portfolio
    ) -> Tuple[bool, str]:
        """Check if sufficient cash for purchase."""
        required_cash = trade["total_value"]
        available_cash = portfolio.cash_balance
        
        if required_cash > available_cash:
            return (
                False,
                f"Insufficient cash: required {required_cash:.2f}, "
                f"available {available_cash:.2f}",
            )
        
        return True, f"Sufficient cash available: {available_cash:.2f}"

    async def _check_position_limits(
        self, trade: Dict[str, Any], client: Client, portfolio: Portfolio
    ) -> Tuple[bool, str]:
        """Check single position limits."""
        ticker = trade["ticker"]
        
        # Get current holding
        current_holding = await Holding.find_one(
            Holding.portfolio_id == portfolio.portfolio_id,
            Holding.ticker == ticker,
        )
        
        # Calculate post-trade position
        current_value = current_holding.market_value if current_holding else 0.0
        
        if trade["side"] == "BUY":
            new_value = current_value + trade["total_value"]
        else:  # SELL
            new_value = max(0, current_value - trade["total_value"])
        
        # Calculate post-trade portfolio value
        post_trade_total = portfolio.total_value
        if trade["side"] == "BUY":
            post_trade_total += trade["total_value"]
        
        # Calculate new weight
        new_weight = (new_value / post_trade_total * 100) if post_trade_total > 0 else 0
        
        # Check against limit
        max_single = client.constraints.max_single_asset_allocation
        if new_weight > max_single:
            return (
                False,
                f"Post-trade position {new_weight:.1f}% exceeds limit {max_single}%",
            )
        
        return True, f"Post-trade position {new_weight:.1f}% within limit {max_single}%"

    async def _check_allocation_limits(
        self, trade: Dict[str, Any], client: Client, portfolio: Portfolio
    ) -> Tuple[bool, str]:
        """Check asset class allocation limits."""
        from src.models.market import Asset
        
        # Get asset to determine class
        ticker = trade["ticker"]
        asset = await Asset.find_one(Asset.ticker == ticker)
        if not asset:
            return False, f"Asset {ticker} not found"
        
        asset_class = asset.asset_class.value
        
        # Get current allocation for this asset class
        holdings = await Holding.find(Holding.portfolio_id == portfolio.portfolio_id).to_list()
        
        current_class_value = sum(
            h.market_value for h in holdings if h.asset_class == asset_class
        )
        
        # Calculate post-trade allocation
        if trade["side"] == "BUY":
            new_class_value = current_class_value + trade["total_value"]
            post_trade_total = portfolio.total_value + trade["total_value"]
        else:
            new_class_value = current_class_value - trade["total_value"]
            post_trade_total = portfolio.total_value
        
        new_allocation = (
            (new_class_value / post_trade_total * 100) if post_trade_total > 0 else 0
        )
        
        # Check limits based on asset class
        if asset_class == "EQUITY":
            max_alloc = client.constraints.max_equity_allocation
            min_alloc = client.constraints.min_equity_allocation
        elif asset_class == "BOND":
            max_alloc = client.constraints.max_bond_allocation
            min_alloc = client.constraints.min_bond_allocation
        elif asset_class == "CASH":
            max_alloc = client.constraints.max_cash_allocation
            min_alloc = client.constraints.min_cash_allocation
        else:
            # No specific limits for other classes
            return True, f"{asset_class} allocation check passed"
        
        if new_allocation > max_alloc:
            return (
                False,
                f"Post-trade {asset_class} allocation {new_allocation:.1f}% "
                f"exceeds max {max_alloc}%",
            )
        
        if new_allocation < min_alloc:
            return (
                False,
                f"Post-trade {asset_class} allocation {new_allocation:.1f}% "
                f"below min {min_alloc}%",
            )
        
        return (
            True,
            f"Post-trade {asset_class} allocation {new_allocation:.1f}% "
            f"within limits [{min_alloc}%, {max_alloc}%]",
        )
