"""
Polymarket API Client for fetching trader data
"""
import requests
from typing import List, Dict, Optional, TYPE_CHECKING
from datetime import datetime, timedelta
import time
import logging
from functools import wraps

if TYPE_CHECKING:
    from cache_manager import CacheManager

logger = logging.getLogger(__name__)


def retry_on_failure(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """Decorator for retrying API calls on failure"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except (requests.exceptions.RequestException, Exception) as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {e}. "
                            f"Retrying in {current_delay:.1f}s..."
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(f"{func.__name__} failed after {max_retries} attempts: {e}")
            
            raise last_exception
        return wrapper
    return decorator


class PolymarketClient:
    """Client for interacting with Polymarket API"""
    
    def __init__(self, api_url: str = "https://api.polymarket.com", timeout: int = 10):
        self.api_url = api_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Polymarket-Trader-Analyzer/1.0'
        })
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def get_user_positions(self, user_address: str) -> List[Dict]:
        """
        Get positions for a specific user
        
        Args:
            user_address: Ethereum address of the trader
            
        Returns:
            List of position dictionaries
        """
        url = f"{self.api_url}/users/{user_address}/positions"
        logger.debug(f"Fetching positions for {user_address[:10]}...")
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        data = response.json().get('data', [])
        logger.debug(f"Retrieved {len(data)} positions for {user_address[:10]}...")
        return data
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def get_user_trades(self, user_address: str, limit: int = 100) -> List[Dict]:
        """
        Get trade history for a specific user
        
        Args:
            user_address: Ethereum address of the trader
            limit: Maximum number of trades to fetch
            
        Returns:
            List of trade dictionaries
        """
        url = f"{self.api_url}/users/{user_address}/trades"
        params = {'limit': limit}
        logger.debug(f"Fetching trades for {user_address[:10]}... (limit: {limit})")
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json().get('data', [])
        logger.debug(f"Retrieved {len(data)} trades for {user_address[:10]}...")
        return data
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def get_user_stats(self, user_address: str) -> Dict:
        """
        Get aggregated stats for a user
        
        Args:
            user_address: Ethereum address of the trader
            
        Returns:
            Dictionary with user statistics
        """
        url = f"{self.api_url}/users/{user_address}/stats"
        logger.debug(f"Fetching stats for {user_address[:10]}...")
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        data = response.json().get('data', {})
        logger.debug(f"Retrieved stats for {user_address[:10]}...")
        return data
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def get_top_traders(self, limit: int = 50, timeframe: str = "all") -> List[str]:
        """
        Get list of top traders by volume or profit
        
        Note: This is a placeholder - actual implementation depends on
        Polymarket API availability. You may need to use their GraphQL API
        or web scraping for this data.
        
        Args:
            limit: Number of traders to return
            timeframe: Time period ('all', '30d', '7d', '1d')
            
        Returns:
            List of trader addresses
        """
        # This endpoint may vary - adjust based on actual Polymarket API
        url = f"{self.api_url}/leaderboard"
        params = {
            'limit': limit,
            'timeframe': timeframe,
            'sort': 'profit'
        }
        logger.debug(f"Fetching top {limit} traders (timeframe: {timeframe})")
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json().get('data', [])
        addresses = [trader.get('address') for trader in data if trader.get('address')]
        logger.debug(f"Retrieved {len(addresses)} trader addresses")
        return addresses
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def get_market_data(self, market_id: str) -> Dict:
        """
        Get market information
        
        Args:
            market_id: Market identifier
            
        Returns:
            Market data dictionary
        """
        url = f"{self.api_url}/markets/{market_id}"
        logger.debug(f"Fetching market data for {market_id}")
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        data = response.json().get('data', {})
        logger.debug(f"Retrieved market data for {market_id}")
        return data


def fetch_trader_data(
    client: PolymarketClient, 
    trader_address: str,
    cache_manager: Optional['CacheManager'] = None
) -> Dict:
    """
    Fetch comprehensive data for a trader (with optional caching)
    
    Args:
        client: PolymarketClient instance
        trader_address: Trader's Ethereum address
        cache_manager: Optional CacheManager instance
        
    Returns:
        Dictionary with all trader data
    """
    # Check cache first
    if cache_manager:
        cached_data = cache_manager.get(trader_address)
        if cached_data:
            logger.info(f"Using cached data for {trader_address[:10]}...")
            return cached_data
    
    logger.info(f"Fetching data for trader: {trader_address[:10]}...")
    
    try:
        trades = client.get_user_trades(trader_address, limit=500)
        positions = client.get_user_positions(trader_address)
        stats = client.get_user_stats(trader_address)
        
        trader_data = {
            'address': trader_address,
            'trades': trades,
            'positions': positions,
            'stats': stats,
            'fetched_at': datetime.now().isoformat()
        }
        
        # Cache the data
        if cache_manager:
            cache_manager.set(trader_address, trader_data)
        
        return trader_data
    except Exception as e:
        logger.error(f"Error fetching data for {trader_address[:10]}...: {e}")
        # Return empty data structure on error
        return {
            'address': trader_address,
            'trades': [],
            'positions': [],
            'stats': {},
            'fetched_at': datetime.now().isoformat(),
            'error': str(e)
        }



