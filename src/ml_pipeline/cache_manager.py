"""
Cache Manager for ML Pipeline
Stores prediction results in memory to avoid recomputation
"""
import hashlib
import time
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import numpy as np
import pickle

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Manages cache for ML pipeline predictions
    Uses image hash as key to identify identical images
    """
    
    def __init__(self, max_size: int = 1000, ttl: int = 3600, enabled: bool = True):
        """
        Initialize cache manager
        
        Args:
            max_size: Maximum number of cached items (default: 1000)
            ttl: Time to live in seconds (default: 3600 = 1 hour)
            enabled: Whether caching is enabled (default: True)
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.ttl = ttl
        self.enabled = enabled
        self.hits = 0
        self.misses = 0
        logger.info(f"CacheManager initialized (max_size={max_size}, ttl={ttl}s, enabled={enabled})")
    
    def get_image_hash(self, image_path: Path) -> str:
        """
        Generate hash for an image file
        
        Args:
            image_path: Path to image file
        
        Returns:
            MD5 hash string
        """
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            return hashlib.md5(image_data).hexdigest()
        except Exception as e:
            logger.error(f"Error generating image hash: {e}")
            # Fallback: use file path and modification time
            try:
                mtime = image_path.stat().st_mtime
                return hashlib.md5(f"{image_path}{mtime}".encode()).hexdigest()
            except:
                return hashlib.md5(str(image_path).encode()).hexdigest()
    
    def get_array_hash(self, image_array: np.ndarray) -> str:
        """
        Generate hash for a numpy array (image)
        
        Args:
            image_array: Image as numpy array
        
        Returns:
            MD5 hash string
        """
        try:
            # Convert to bytes and hash
            array_bytes = image_array.tobytes()
            return hashlib.md5(array_bytes).hexdigest()
        except Exception as e:
            logger.error(f"Error generating array hash: {e}")
            return hashlib.md5(str(image_array.shape).encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Get cached result
        
        Args:
            key: Cache key (image hash)
        
        Returns:
            Cached result if found and not expired, None otherwise
        """
        if not self.enabled:
            return None
        
        if key not in self.cache:
            self.misses += 1
            return None
        
        cached_item = self.cache[key]
        current_time = time.time()
        
        # Check if expired
        if current_time - cached_item['timestamp'] > self.ttl:
            logger.debug(f"Cache expired for key: {key[:8]}...")
            del self.cache[key]
            self.misses += 1
            return None
        
        # Cache hit!
        self.hits += 1
        logger.debug(f"Cache hit for key: {key[:8]}...")
        return cached_item['result']
    
    def set(self, key: str, result: Dict[str, Any]) -> None:
        """
        Store result in cache
        
        Args:
            key: Cache key (image hash)
            result: Result to cache
        """
        if not self.enabled:
            return
        
        # Remove oldest items if cache is full
        if len(self.cache) >= self.max_size:
            self._evict_oldest()
        
        # Store result
        self.cache[key] = {
            'result': result,
            'timestamp': time.time()
        }
        logger.debug(f"Cached result for key: {key[:8]}...")
    
    def _evict_oldest(self) -> None:
        """Remove oldest cache entry"""
        if not self.cache:
            return
        
        # Find oldest entry
        oldest_key = min(self.cache.items(), key=lambda x: x[1]['timestamp'])[0]
        del self.cache[oldest_key]
        logger.debug(f"Evicted oldest cache entry: {oldest_key[:8]}...")
    
    def clear(self) -> None:
        """Clear all cached items"""
        count = len(self.cache)
        self.cache.clear()
        self.hits = 0
        self.misses = 0
        logger.info(f"Cache cleared ({count} items removed)")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache statistics
        """
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "enabled": self.enabled,
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.2f}%",
            "ttl": self.ttl
        }
    
    def save_to_disk(self, file_path: Path) -> bool:
        """
        Save cache to disk (for persistence across restarts)
        
        Args:
            file_path: Path to save cache file
        
        Returns:
            True if saved successfully
        """
        try:
            with open(file_path, 'wb') as f:
                pickle.dump(self.cache, f)
            logger.info(f"Cache saved to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving cache to disk: {e}")
            return False
    
    def load_from_disk(self, file_path: Path) -> bool:
        """
        Load cache from disk
        
        Args:
            file_path: Path to cache file
        
        Returns:
            True if loaded successfully
        """
        try:
            if not file_path.exists():
                return False
            
            with open(file_path, 'rb') as f:
                self.cache = pickle.load(f)
            logger.info(f"Cache loaded from {file_path} ({len(self.cache)} items)")
            return True
        except Exception as e:
            logger.error(f"Error loading cache from disk: {e}")
            return False









