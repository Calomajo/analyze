"""
Profitability analysis module for Polymarket traders
"""
from typing import Dict, List
from datetime import datetime
import pandas as pd
from utils import calculate_sharpe_ratio, calculate_max_drawdown


class ProfitabilityAnalyzer:
    """Analyzes trader profitability from Polymarket data"""
    
    def __init__(self):
        self.metrics_cache = {}
    
    def calculate_metrics(self, trader_data: Dict) -> Dict:
        """
        Calculate profitability metrics for a trader
        
        Args:
            trader_data: Dictionary with trader's trades, positions, and stats
            
        Returns:
            Dictionary with calculated metrics
        """
        address = trader_data.get('address', 'unknown')
        trades = trader_data.get('trades', [])
        positions = trader_data.get('positions', [])
        stats = trader_data.get('stats', {})
        
        # Initialize metrics
        metrics = {
            'address': address,
            'total_trades': len(trades),
            'total_positions': len(positions),
            'total_pnl': 0.0,
            'realized_pnl': 0.0,
            'unrealized_pnl': 0.0,
            'total_volume': 0.0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0.0,
            'roi': 0.0,
            'avg_trade_size': 0.0,
            'largest_win': 0.0,
            'largest_loss': 0.0,
        }
        
        if not trades:
            return metrics
        
        # Process trades
        total_cost = 0.0
        total_proceeds = 0.0
        
        for trade in trades:
            # Extract trade data (adjust field names based on actual API response)
            cost = float(trade.get('cost', trade.get('amount', 0)))
            proceeds = float(trade.get('proceeds', trade.get('value', 0)))
            pnl = float(trade.get('pnl', proceeds - cost))
            
            metrics['total_volume'] += cost
            total_cost += cost
            total_proceeds += proceeds
            
            if pnl > 0:
                metrics['winning_trades'] += 1
                metrics['largest_win'] = max(metrics['largest_win'], pnl)
            elif pnl < 0:
                metrics['losing_trades'] += 1
                metrics['largest_loss'] = min(metrics['largest_loss'], pnl)
        
        # Calculate realized PnL
        metrics['realized_pnl'] = total_proceeds - total_cost
        metrics['total_pnl'] = metrics['realized_pnl']
        
        # Calculate win rate
        total_closed = metrics['winning_trades'] + metrics['losing_trades']
        if total_closed > 0:
            metrics['win_rate'] = (metrics['winning_trades'] / total_closed) * 100
        
        # Calculate ROI
        if total_cost > 0:
            metrics['roi'] = (metrics['realized_pnl'] / total_cost) * 100
        
        # Calculate average trade size
        if metrics['total_trades'] > 0:
            metrics['avg_trade_size'] = metrics['total_volume'] / metrics['total_trades']
        
        # Process open positions for unrealized PnL
        for position in positions:
            # Extract position data
            cost_basis = float(position.get('cost_basis', position.get('cost', 0)))
            current_value = float(position.get('current_value', position.get('value', 0)))
            unrealized = current_value - cost_basis
            
            metrics['unrealized_pnl'] += unrealized
        
        metrics['total_pnl'] += metrics['unrealized_pnl']
        
        # Use stats if available (may be more accurate)
        if stats:
            stats_pnl = stats.get('total_pnl', stats.get('profit', None))
            if stats_pnl is not None:
                metrics['total_pnl'] = float(stats_pnl)
            
            stats_roi = stats.get('roi', None)
            if stats_roi is not None:
                metrics['roi'] = float(stats_roi)
        
        # Calculate advanced metrics
        pnl_series = []
        returns = []
        cumulative_pnl = 0.0
        
        for trade in trades:
            pnl = float(trade.get('pnl', 0))
            cost = float(trade.get('cost', trade.get('amount', 1)))
            cumulative_pnl += pnl
            pnl_series.append(cumulative_pnl)
            
            if cost > 0:
                returns.append(pnl / cost)
        
        # Add advanced metrics
        metrics['sharpe_ratio'] = calculate_sharpe_ratio(returns) if returns else 0.0
        metrics['max_drawdown'] = calculate_max_drawdown(pnl_series) if pnl_series else 0.0
        metrics['avg_return'] = sum(returns) / len(returns) if returns else 0.0
        metrics['volatility'] = pd.Series(returns).std() * 100 if returns else 0.0  # As percentage
        
        return metrics
    
    def rank_traders(self, all_metrics: List[Dict], sort_by: str = 'total_pnl') -> List[Dict]:
        """
        Rank traders by profitability
        
        Args:
            all_metrics: List of metric dictionaries
            sort_by: Metric to sort by ('total_pnl', 'roi', 'win_rate')
            
        Returns:
            Sorted list of trader metrics
        """
        if not all_metrics:
            return []
        
        # Filter out traders with no trades
        valid_traders = [m for m in all_metrics if m.get('total_trades', 0) > 0]
        
        # Sort by specified metric
        reverse = True  # Higher is better for all metrics
        sorted_traders = sorted(
            valid_traders,
            key=lambda x: x.get(sort_by, 0),
            reverse=reverse
        )
        
        # Add rank
        for i, trader in enumerate(sorted_traders, 1):
            trader['rank'] = i
        
        return sorted_traders
    
    def generate_summary(self, metrics: Dict) -> str:
        """
        Generate a text summary of trader metrics
        
        Args:
            metrics: Dictionary with trader metrics
            
        Returns:
            Formatted summary string
        """
        summary = f"""
Trader: {metrics.get('address', 'Unknown')[:20]}...
Total PnL: ${metrics.get('total_pnl', 0):,.2f}
ROI: {metrics.get('roi', 0):.2f}%
Win Rate: {metrics.get('win_rate', 0):.1f}%
Total Trades: {metrics.get('total_trades', 0)}
Total Volume: ${metrics.get('total_volume', 0):,.2f}
Winning Trades: {metrics.get('winning_trades', 0)}
Losing Trades: {metrics.get('losing_trades', 0)}
Largest Win: ${metrics.get('largest_win', 0):,.2f}
Largest Loss: ${metrics.get('largest_loss', 0):,.2f}
        """.strip()
        
        return summary



