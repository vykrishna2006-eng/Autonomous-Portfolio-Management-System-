"""
Main simulation engine for 24-month portfolio management.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List

from src.analytics.portfolio_analytics import PortfolioAnalytics
from src.core.config import settings
from src.core.orchestrator import AgentOrchestrator
from src.models.client import Client, InvestmentConstraints, InvestmentObjective, InvestmentPolicy, RiskProfile
from src.models.market import Asset
from src.models.portfolio import Holding, Portfolio, PortfolioSnapshot
from src.models.simulation import MarketScenario, SimulationRun, SimulationStatus
from src.simulation.market_simulator import MarketSimulator

logger = logging.getLogger(__name__)


class SimulationEngine:
    """
    Main simulation engine that orchestrates the 24-month simulation
    for 50 client portfolios.
    """

    def __init__(self, random_seed: int = 42):
        """Initialize simulation engine."""
        self.random_seed = random_seed
        self.market_simulator = MarketSimulator(random_seed)
        self.orchestrator = AgentOrchestrator()

    async def initialize_simulation(
        self,
        num_clients: int = 50,
        simulation_months: int = 24,
        scenario: str = "NORMAL",
    ) -> SimulationRun:
        """
        Initialize a new simulation run.
        
        Args:
            num_clients: Number of client accounts
            simulation_months: Duration in months
            scenario: Market scenario
            
        Returns:
            SimulationRun document
        """
        logger.info(f"Initializing simulation: {num_clients} clients, {simulation_months} months")
        
        run_id = f"SIM_{uuid.uuid4().hex[:12]}"
        start_date = datetime(2022, 1, 1)
        end_date = start_date + timedelta(days=simulation_months * 30)
        
        simulation = SimulationRun(
            run_id=run_id,
            name=f"Simulation {run_id}",
            description=f"{num_clients} clients over {simulation_months} months",
            num_clients=num_clients,
            simulation_months=simulation_months,
            start_date=start_date,
            end_date=end_date,
            market_scenario=MarketScenario(scenario),
            random_seed=self.random_seed,
            status=SimulationStatus.PENDING,
        )
        
        await simulation.insert()
        logger.info(f"Created simulation run: {run_id}")
        
        return simulation

    async def setup_simulation_data(self, simulation: SimulationRun) -> Dict[str, Any]:
        """
        Set up all required simulation data.
        
        Args:
            simulation: SimulationRun document
            
        Returns:
            Setup summary
        """
        logger.info("Setting up simulation data...")
        
        # IMPORTANT: Clear existing simulation data to avoid duplicate key errors
        logger.info("Clearing existing simulation data...")
        await Client.delete_all()
        await InvestmentPolicy.delete_all()
        await Asset.delete_all()
        from src.models.market import MarketPrice
        await MarketPrice.delete_all()
        await Portfolio.delete_all()
        await Holding.delete_all()
        logger.info("Existing data cleared")
        
        setup_summary = {
            "assets_created": 0,
            "prices_generated": 0,
            "clients_created": 0,
            "portfolios_created": 0,
        }
        
        # 1. Create asset universe
        logger.info("Creating asset universe...")
        assets = await self.market_simulator.create_asset_universe()
        setup_summary["assets_created"] = len(assets)
        
        # 2. Generate price history
        logger.info("Generating price history...")
        await self.market_simulator.simulate_price_history(
            assets,
            simulation.start_date,
            simulation.end_date,
            simulation.market_scenario.value,
        )
        setup_summary["prices_generated"] = len(assets) * (
            (simulation.end_date - simulation.start_date).days + 1
        )
        
        # 3. Create client accounts
        logger.info(f"Creating {simulation.num_clients} client accounts...")
        clients = await self._create_clients(simulation.num_clients)
        setup_summary["clients_created"] = len(clients)
        
        # 4. Initialize portfolios
        logger.info("Initializing client portfolios...")
        portfolios = await self._initialize_portfolios(clients, assets, simulation.start_date)
        setup_summary["portfolios_created"] = len(portfolios)
        
        logger.info(f"Setup complete: {setup_summary}")
        return setup_summary

    async def _create_clients(self, num_clients: int) -> List[Client]:
        """Create diverse client accounts."""
        clients = []
        risk_profiles = list(RiskProfile)
        objectives = list(InvestmentObjective)
        
        for i in range(num_clients):
            client_id = f"C{i+1:03d}"
            
            # Distribute risk profiles
            risk_profile = risk_profiles[i % len(risk_profiles)]
            objective = objectives[i % len(objectives)]
            
            # Vary initial capital
            initial_capital = 500000 + (i * 50000) + (i % 10) * 100000
            
            # Set constraints based on risk profile
            if risk_profile == RiskProfile.CONSERVATIVE:
                constraints = InvestmentConstraints(
                    max_equity_allocation=40,
                    min_equity_allocation=10,
                    max_bond_allocation=70,
                    min_bond_allocation=40,
                    max_cash_allocation=30,
                    min_cash_allocation=5,
                    max_single_asset_allocation=15,
                    max_sector_concentration=25,
                )
            elif risk_profile == RiskProfile.MODERATE:
                constraints = InvestmentConstraints(
                    max_equity_allocation=70,
                    min_equity_allocation=40,
                    max_bond_allocation=50,
                    min_bond_allocation=20,
                    max_cash_allocation=20,
                    min_cash_allocation=5,
                    max_single_asset_allocation=20,
                    max_sector_concentration=35,
                )
            else:  # AGGRESSIVE
                constraints = InvestmentConstraints(
                    max_equity_allocation=90,
                    min_equity_allocation=60,
                    max_bond_allocation=30,
                    min_bond_allocation=5,
                    max_cash_allocation=15,
                    min_cash_allocation=2,
                    max_single_asset_allocation=25,
                    max_sector_concentration=40,
                )
            
            client = Client(
                client_id=client_id,
                name=f"Client {client_id}",
                email=f"client{i+1}@yubiwealth.com",
                risk_profile=risk_profile,
                investment_objective=objective,
                investment_horizon_years=5 + (i % 10),
                initial_capital=initial_capital,
                current_value=initial_capital,
                constraints=constraints,
                status="ACTIVE",
            )
            
            await client.insert()
            
            # Create investment policy
            policy = InvestmentPolicy(
                policy_id=f"POL_{client_id}",
                client_id=client_id,
                max_portfolio_volatility=0.15 if risk_profile == RiskProfile.CONSERVATIVE else 0.25,
                max_drawdown_limit=15 if risk_profile == RiskProfile.CONSERVATIVE else 25,
                max_single_position=constraints.max_single_asset_allocation,
                rebalance_frequency_days=30,
                rebalance_threshold=settings.REBALANCE_THRESHOLD,
            )
            
            await policy.insert()
            clients.append(client)
        
        return clients

    async def _initialize_portfolios(
        self, clients: List[Client], assets: List[Asset], start_date: datetime
    ) -> List[Portfolio]:
        """Initialize portfolios with initial allocations."""
        portfolios = []
        
        # Get initial prices
        initial_prices = await self.market_simulator.get_prices_for_date(start_date)
        
        # Separate assets by class
        equity_assets = [a for a in assets if a.asset_class.value == "EQUITY"]
        bond_assets = [a for a in assets if a.asset_class.value == "BOND"]
        
        for client in clients:
            portfolio_id = f"P_{client.client_id}"
            
            portfolio = Portfolio(
                portfolio_id=portfolio_id,
                client_id=client.client_id,
                total_value=client.initial_capital,
                cash_balance=0,
                invested_value=client.initial_capital,
                total_return=0,
                inception_date=start_date,
            )
            
            # Determine target allocation based on risk profile
            if client.risk_profile == RiskProfile.CONSERVATIVE:
                equity_pct, bond_pct, cash_pct = 0.30, 0.60, 0.10
            elif client.risk_profile == RiskProfile.MODERATE:
                equity_pct, bond_pct, cash_pct = 0.60, 0.30, 0.10
            else:  # AGGRESSIVE
                equity_pct, bond_pct, cash_pct = 0.80, 0.15, 0.05
            
            # Allocate cash
            portfolio.cash_balance = client.initial_capital * cash_pct
            investable = client.initial_capital * (1 - cash_pct)
            
            # Create equity holdings
            equity_value = investable * equity_pct / (equity_pct + bond_pct)
            num_equities = min(5, len(equity_assets))
            equity_per_asset = equity_value / num_equities
            
            holdings = []
            for i in range(num_equities):
                asset = equity_assets[i]
                price = initial_prices.get(asset.ticker, 100.0)
                quantity = equity_per_asset / price
                
                holding = Holding(
                    holding_id=f"H_{portfolio_id}_{asset.ticker}",
                    portfolio_id=portfolio_id,
                    client_id=client.client_id,
                    ticker=asset.ticker,
                    asset_class=asset.asset_class.value,
                    quantity=quantity,
                    average_cost=price,
                    current_price=price,
                    cost_basis=equity_per_asset,
                    market_value=equity_per_asset,
                    unrealized_gain_loss=0,
                    weight=(equity_per_asset / client.initial_capital) * 100,
                )
                
                await holding.insert()
                holdings.append(holding)
            
            # Create bond holdings
            bond_value = investable * bond_pct / (equity_pct + bond_pct)
            num_bonds = min(3, len(bond_assets))
            bond_per_asset = bond_value / num_bonds
            
            for i in range(num_bonds):
                asset = bond_assets[i]
                price = initial_prices.get(asset.ticker, 100.0)
                quantity = bond_per_asset / price
                
                holding = Holding(
                    holding_id=f"H_{portfolio_id}_{asset.ticker}",
                    portfolio_id=portfolio_id,
                    client_id=client.client_id,
                    ticker=asset.ticker,
                    asset_class=asset.asset_class.value,
                    quantity=quantity,
                    average_cost=price,
                    current_price=price,
                    cost_basis=bond_per_asset,
                    market_value=bond_per_asset,
                    unrealized_gain_loss=0,
                    weight=(bond_per_asset / client.initial_capital) * 100,
                )
                
                await holding.insert()
                holdings.append(holding)
            
            await portfolio.insert()
            
            # Create initial snapshot
            await self._create_portfolio_snapshot(portfolio, holdings, start_date, 0)
            
            portfolios.append(portfolio)
        
        return portfolios

    async def run_simulation(self, simulation: SimulationRun) -> SimulationRun:
        """
        Run the complete simulation.
        
        Args:
            simulation: SimulationRun document
            
        Returns:
            Updated SimulationRun with results
        """
        logger.info(f"Starting simulation {simulation.run_id}")
        
        simulation.status = SimulationStatus.RUNNING
        simulation.started_at = datetime.utcnow()
        await simulation.save()
        
        try:
            # Get all clients (limit to num_clients for performance)
            clients = await Client.find(Client.status == "ACTIVE").limit(simulation.num_clients).to_list()
            logger.info(f"Processing {len(clients)} clients")
            
            # Run monthly iterations
            current_date = simulation.start_date
            
            for month in range(1, simulation.simulation_months + 1):
                logger.info(f"Processing month {month}/{simulation.simulation_months}")
                
                # Update prices for this month
                month_date = current_date + timedelta(days=30 * month)
                
                # Process clients in parallel batches of 5
                month_results = []
                batch_size = 5
                for i in range(0, len(clients), batch_size):
                    batch = clients[i:i+batch_size]
                    tasks = [
                        self._process_month(client, month_date, simulation.market_scenario.value, month)
                        for client in batch
                    ]
                    batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                    
                    # Filter out exceptions
                    for result in batch_results:
                        if not isinstance(result, Exception):
                            month_results.append(result)
                        else:
                            logger.error(f"Error processing client: {result}")
                
                # Update simulation progress (batch update)
                simulation.current_month = month
                simulation.progress_percent = int((month / simulation.simulation_months) * 100)
                simulation.total_trades_proposed += sum(r.get("trades_proposed", 0) for r in month_results)
                simulation.total_trades_executed += sum(r.get("trades_executed", 0) for r in month_results)
                simulation.total_trades_rejected += sum(r.get("trades_rejected", 0) for r in month_results)
                
                await simulation.save()
                
                logger.info(
                    f"Month {month} complete: {len(month_results)} portfolios processed"
                )
            
            # Finalize simulation
            await self._finalize_simulation(simulation, clients)
            
            simulation.status = SimulationStatus.COMPLETED
            simulation.completed_at = datetime.utcnow()
            simulation.duration_seconds = (
                simulation.completed_at - simulation.started_at
            ).total_seconds()
            
            await simulation.save()
            
            logger.info(f"Simulation {simulation.run_id} completed successfully in {simulation.duration_seconds:.2f}s")
            
        except Exception as e:
            logger.error(f"Simulation failed: {e}", exc_info=True)
            simulation.status = SimulationStatus.FAILED
            simulation.errors.append({"error": str(e), "timestamp": datetime.utcnow().isoformat()})
            await simulation.save()
            raise
        
        return simulation

    async def _process_month(
        self, client: Client, month_date: datetime, scenario: str, month_number: int
    ) -> Dict[str, Any]:
        """Process one month for a client."""
        portfolio_id = f"P_{client.client_id}"
        
        # Update portfolio values based on market prices
        await self._update_portfolio_values(portfolio_id, month_date)
        
        # Run agent workflow
        result = await self.orchestrator.process_client_portfolio(
            client_id=client.client_id,
            portfolio_id=portfolio_id,
            current_date=month_date,
            scenario=scenario,
            rebalance_threshold=settings.REBALANCE_THRESHOLD,
        )
        
        # Create monthly snapshot
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        await self._create_portfolio_snapshot(portfolio, holdings, month_date, month_number)
        
        return result

    async def _update_portfolio_values(self, portfolio_id: str, date: datetime) -> None:
        """Update portfolio and holdings with current market prices."""
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        
        if not portfolio:
            return
        
        # Get current prices
        tickers = [h.ticker for h in holdings]
        current_prices = await self.market_simulator.get_prices_for_date(date, tickers)
        
        # Update holdings
        total_market_value = portfolio.cash_balance
        
        for holding in holdings:
            new_price = current_prices.get(holding.ticker, holding.current_price)
            holding.current_price = new_price
            holding.market_value = holding.quantity * new_price
            holding.unrealized_gain_loss = holding.market_value - holding.cost_basis
            total_market_value += holding.market_value
            await holding.save()
        
        # Update portfolio
        old_value = portfolio.total_value
        portfolio.total_value = total_market_value
        portfolio.invested_value = total_market_value - portfolio.cash_balance
        portfolio.daily_return = ((total_market_value - old_value) / old_value) if old_value > 0 else 0
        portfolio.total_return = ((total_market_value - portfolio.total_value) / portfolio.total_value) if portfolio.inception_date else 0
        portfolio.updated_at = datetime.utcnow()
        
        # Update holdings weights
        for holding in holdings:
            holding.weight = (holding.market_value / total_market_value * 100) if total_market_value > 0 else 0
            await holding.save()
        
        await portfolio.save()

    async def _create_portfolio_snapshot(
        self, portfolio: Portfolio, holdings: List[Holding], date: datetime, month: int
    ) -> None:
        """Create a portfolio snapshot."""
        snapshot_id = f"SNAP_{portfolio.portfolio_id}_{month:03d}"
        
        # Build holdings dict
        holdings_dict = {
            h.ticker: {
                "quantity": h.quantity,
                "price": h.current_price,
                "value": h.market_value,
                "weight": h.weight,
            }
            for h in holdings
        }
        
        # Calculate allocation
        allocation = {"equity": 0.0, "bonds": 0.0, "cash": 0.0}
        for h in holdings:
            if h.asset_class == "EQUITY":
                allocation["equity"] += h.weight
            elif h.asset_class == "BOND":
                allocation["bonds"] += h.weight
        allocation["cash"] = (portfolio.cash_balance / portfolio.total_value * 100) if portfolio.total_value > 0 else 0
        
        snapshot = PortfolioSnapshot(
            snapshot_id=snapshot_id,
            portfolio_id=portfolio.portfolio_id,
            client_id=portfolio.client_id,
            snapshot_date=date,
            total_value=portfolio.total_value,
            cash_balance=portfolio.cash_balance,
            invested_value=portfolio.invested_value,
            holdings=holdings_dict,
            daily_return=portfolio.daily_return,
            cumulative_return=portfolio.total_return,
            allocation=allocation,
            simulation_month=month,
        )
        
        await snapshot.insert()

    async def _finalize_simulation(self, simulation: SimulationRun, clients: List[Client]) -> None:
        """Calculate final simulation metrics."""
        client_results = []
        
        for client in clients:
            portfolio_id = f"P_{client.client_id}"
            portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
            holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
            
            if portfolio:
                metrics = await PortfolioAnalytics.calculate_portfolio_metrics(portfolio, holdings)
                
                client_results.append({
                    "client_id": client.client_id,
                    "initial_value": client.initial_capital,
                    "final_value": portfolio.total_value,
                    "total_return": portfolio.total_return,
                    "sharpe_ratio": metrics.get("sharpe_ratio", 0),
                    "max_drawdown": metrics.get("max_drawdown", 0),
                })
        
        simulation.client_results = client_results
        
        # Calculate aggregate metrics
        total_initial = sum(r["initial_value"] for r in client_results)
        total_final = sum(r["final_value"] for r in client_results)
        avg_return = sum(r["total_return"] for r in client_results) / len(client_results) if client_results else 0
        avg_sharpe = sum(r["sharpe_ratio"] for r in client_results) / len(client_results) if client_results else 0
        
        simulation.aggregate_metrics = {
            "total_aum_initial": total_initial,
            "total_aum_final": total_final,
            "average_return": avg_return,
            "average_sharpe": avg_sharpe,
        }
