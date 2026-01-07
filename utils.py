"""
Utility functions for Polymarket trader analysis
"""
import re
from typing import List, Optional


def is_valid_ethereum_address(address: str) -> bool:
    """
    Validate Ethereum address format
    
    Args:
        address: Address string to validate
        
    Returns:
        True if valid Ethereum address format
    """
    if not address:
        return False
    
    # Remove 0x prefix if present for validation
    addr = address.lower().strip()
    if addr.startswith('0x'):
        addr = addr[2:]
    
    # Ethereum address is 40 hex characters (20 bytes)
    pattern = r'^[0-9a-f]{40}$'
    return bool(re.match(pattern, addr))


def normalize_address(address: str) -> Optional[str]:
    """
    Normalize Ethereum address (lowercase, add 0x if missing)
    
    Args:
        address: Address string to normalize
        
    Returns:
        Normalized address or None if invalid
    """
    if not address:
        return None
    
    addr = address.strip()
    
    # Add 0x prefix if missing
    if not addr.startswith('0x'):
        addr = '0x' + addr
    
    # Convert to lowercase
    addr = addr.lower()
    
    # Validate
    if is_valid_ethereum_address(addr):
        return addr
    
    return None


def parse_trader_list(trader_string: str) -> List[str]:
    """
    Parse comma-separated list of trader addresses
    
    Args:
        trader_string: Comma-separated addresses
        
    Returns:
        List of normalized addresses
    """
    if not trader_string:
        return []
    
    addresses = [addr.strip() for addr in trader_string.split(',')]
    normalized = []
    
    for addr in addresses:
        normalized_addr = normalize_address(addr)
        if normalized_addr:
            normalized.append(normalized_addr)
        else:
            print(f"Warning: Invalid address format: {addr}")
    
    return normalized


def format_pnl(pnl: float) -> str:
    """
    Format PnL value with appropriate units
    
    Args:
        pnl: Profit and loss value
        
    Returns:
        Formatted string (e.g., "$1.23K", "$1.23M")
    """
    abs_pnl = abs(pnl)
    
    if abs_pnl >= 1_000_000:
        return f"${pnl/1_000_000:.2f}M"
    elif abs_pnl >= 1_000:
        return f"${pnl/1_000:.2f}K"
    else:
        return f"${pnl:.2f}"


def calculate_sharpe_ratio(returns: List[float], risk_free_rate: float = 0.0) -> float:
    """
    Calculate Sharpe ratio for a series of returns
    
    Args:
        returns: List of return values
        risk_free_rate: Risk-free rate (default: 0)
        
    Returns:
        Sharpe ratio
    """
    if not returns or len(returns) < 2:
        return 0.0
    
    import statistics
    
    mean_return = statistics.mean(returns)
    std_return = statistics.stdev(returns) if len(returns) > 1 else 0.0
    
    if std_return == 0:
        return 0.0
    
    return (mean_return - risk_free_rate) / std_return


def calculate_max_drawdown(pnl_series: List[float]) -> float:
    """
    Calculate maximum drawdown from a PnL series
    
    Args:
        pnl_series: List of cumulative PnL values
        
    Returns:
        Maximum drawdown as a percentage
    """
    if not pnl_series or len(pnl_series) < 2:
        return 0.0
    
    peak = pnl_series[0]
    max_dd = 0.0
    
    for value in pnl_series:
        if value > peak:
            peak = value
        
        drawdown = (peak - value) / peak if peak > 0 else 0.0
        max_dd = max(max_dd, drawdown)
    
    return max_dd * 100  # Return as percentage




