"""
Caching system for Polymarket trader data to reduce API calls
"""
import json
import os
from typing import Dict, Optional
from datetime import datetime, timedelta
from pathlib import Path


class CacheManager:
    """Manages caching of trader data to reduce API calls"""
    
    def __init__(self, cache_dir: str = ".cache", ttl_hours: int = 1):
        """
        Initialize cache manager
        
        Args:
            cache_dir: Directory to store cache files
            ttl_hours: Time-to-live for cache entries in hours
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.ttl = timedelta(hours=ttl_hours)
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for a key"""
        # Sanitize key for filename
        safe_key = key.replace('0x', '').replace('/', '_').replace('\\', '_')
        return self.cache_dir / f"{safe_key}.json"
    
    def get(self, key: str) -> Optional[Dict]:
        """
        Get cached data if available and not expired
        
        Args:
            key: Cache key (typically trader address)
            
        Returns:
            Cached data dictionary or None if not found/expired
        """
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        try:
            with open(cache_path, 'r') as f:
                cache_data = json.load(f)
            
            # Check if expired
            cached_at = datetime.fromisoformat(cache_data.get('cached_at', ''))
            if datetime.now() - cached_at > self.ttl:
                # Cache expired, delete file
                cache_path.unlink()
                return None
            
            return cache_data.get('data')
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Corrupted cache file, delete it
            cache_path.unlink()
            return None
    
    def set(self, key: str, data: Dict):
        """
        Cache data with timestamp
        
        Args:
            key: Cache key
            data: Data to cache
        """
        cache_path = self._get_cache_path(key)
        
        cache_entry = {
            'cached_at': datetime.now().isoformat(),
            'data': data
        }
        
        try:
            with open(cache_path, 'w') as f:
                json.dump(cache_entry, f, indent=2)
        except Exception as e:
            # If caching fails, continue without cache
            pass
    
    def clear(self, key: Optional[str] = None):
        """
        Clear cache entry(s)
        
        Args:
            key: Specific key to clear, or None to clear all
        """
        if key:
            cache_path = self._get_cache_path(key)
            if cache_path.exists():
                cache_path.unlink()
        else:
            # Clear all cache files
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
    
    def get_cache_stats(self) -> Dict:
        """Get statistics about the cache"""
        cache_files = list(self.cache_dir.glob("*.json"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            'total_entries': len(cache_files),
            'total_size_bytes': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'cache_dir': str(self.cache_dir)
        }

