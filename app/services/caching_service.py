"""
Caching Service for IngredientSpy
Implements Redis-based caching for improved performance
"""

import json
import redis
from typing import Any, Optional, Dict
from app.core.config import settings
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class CachingService:
    """Service for managing Redis cache"""
    
    def __init__(self):
        """Initialize caching service"""
        try:
            self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
            # Test connection
            self.redis_client.ping()
            self.connected = True
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {str(e)}")
            self.redis_client = None
            self.connected = False
    
    def is_connected(self) -> bool:
        """Check if Redis is connected"""
        return self.connected
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self.connected:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting cache key {key}: {str(e)}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (uses default if None)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            return False
        
        try:
            if ttl is None:
                ttl = settings.CACHE_TTL_SECONDS
            
            serialized_value = json.dumps(value, default=str)
            result = self.redis_client.setex(key, ttl, serialized_value)
            return result
        except Exception as e:
            logger.error(f"Error setting cache key {key}: {str(e)}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete key from cache
        
        Args:
            key: Cache key to delete
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            return False
        
        try:
            result = self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error deleting cache key {key}: {str(e)}")
            return False
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists in cache
        
        Args:
            key: Cache key to check
            
        Returns:
            True if exists, False otherwise
        """
        if not self.connected:
            return False
        
        try:
            return self.redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"Error checking cache key {key}: {str(e)}")
            return False
    
    def get_analysis_cache_key(self, ingredients: list, product_type: str) -> str:
        """
        Generate cache key for analysis results
        
        Args:
            ingredients: List of ingredient names
            product_type: Type of product
            
        Returns:
            Cache key string
        """
        # Sort ingredients for consistent key generation
        sorted_ingredients = sorted([ing.lower().strip() for ing in ingredients])
        ingredients_str = "|".join(sorted_ingredients)
        
        # Create hash of ingredients and product type
        import hashlib
        key_data = f"{ingredients_str}|{product_type}"
        key_hash = hashlib.md5(key_data.encode()).hexdigest()
        
        return f"analysis:{key_hash}"
    
    def get_ingredient_cache_key(self, ingredient_name: str) -> str:
        """
        Generate cache key for ingredient data
        
        Args:
            ingredient_name: Name of ingredient
            
        Returns:
            Cache key string
        """
        return f"ingredient:{ingredient_name.lower().strip()}"
    
    def get_search_cache_key(self, query: str, filters: Dict[str, Any]) -> str:
        """
        Generate cache key for search results
        
        Args:
            query: Search query
            filters: Search filters
            
        Returns:
            Cache key string
        """
        import hashlib
        key_data = f"{query}|{json.dumps(filters, sort_keys=True)}"
        key_hash = hashlib.md5(key_data.encode()).hexdigest()
        
        return f"search:{key_hash}"
    
    def cache_analysis_result(self, ingredients: list, product_type: str, result: Dict[str, Any]) -> bool:
        """
        Cache analysis result
        
        Args:
            ingredients: List of ingredient names
            product_type: Type of product
            result: Analysis result to cache
            
        Returns:
            True if successful, False otherwise
        """
        key = self.get_analysis_cache_key(ingredients, product_type)
        return self.set(key, result)
    
    def get_cached_analysis(self, ingredients: list, product_type: str) -> Optional[Dict[str, Any]]:
        """
        Get cached analysis result
        
        Args:
            ingredients: List of ingredient names
            product_type: Type of product
            
        Returns:
            Cached analysis result or None
        """
        key = self.get_analysis_cache_key(ingredients, product_type)
        return self.get(key)
    
    def cache_ingredient_data(self, ingredient_name: str, data: Dict[str, Any]) -> bool:
        """
        Cache ingredient data
        
        Args:
            ingredient_name: Name of ingredient
            data: Ingredient data to cache
            
        Returns:
            True if successful, False otherwise
        """
        key = self.get_ingredient_cache_key(ingredient_name)
        return self.set(key, data, ttl=3600)  # 1 hour TTL for ingredient data
    
    def get_cached_ingredient(self, ingredient_name: str) -> Optional[Dict[str, Any]]:
        """
        Get cached ingredient data
        
        Args:
            ingredient_name: Name of ingredient
            
        Returns:
            Cached ingredient data or None
        """
        key = self.get_ingredient_cache_key(ingredient_name)
        return self.get(key)
    
    def cache_search_results(self, query: str, filters: Dict[str, Any], results: list) -> bool:
        """
        Cache search results
        
        Args:
            query: Search query
            filters: Search filters
            results: Search results to cache
            
        Returns:
            True if successful, False otherwise
        """
        key = self.get_search_cache_key(query, filters)
        return self.set(key, results, ttl=1800)  # 30 minutes TTL for search results
    
    def get_cached_search(self, query: str, filters: Dict[str, Any]) -> Optional[list]:
        """
        Get cached search results
        
        Args:
            query: Search query
            filters: Search filters
            
        Returns:
            Cached search results or None
        """
        key = self.get_search_cache_key(query, filters)
        return self.get(key)
    
    def clear_cache(self, pattern: str = "*") -> bool:
        """
        Clear cache entries matching pattern
        
        Args:
            pattern: Redis pattern to match (default: all keys)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            return False
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys) > 0
            return True
        except Exception as e:
            logger.error(f"Error clearing cache with pattern {pattern}: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache statistics
        """
        if not self.connected:
            return {"connected": False}
        
        try:
            info = self.redis_client.info()
            return {
                "connected": True,
                "used_memory": info.get("used_memory_human", "Unknown"),
                "connected_clients": info.get("connected_clients", 0),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0)
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {"connected": False, "error": str(e)}
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on cache service
        
        Returns:
            Health check results
        """
        if not self.connected:
            return {
                "status": "unhealthy",
                "message": "Redis not connected"
            }
        
        try:
            # Test basic operations
            test_key = "health_check_test"
            test_value = {"timestamp": datetime.utcnow().isoformat()}
            
            # Test set
            if not self.set(test_key, test_value, ttl=10):
                return {
                    "status": "unhealthy",
                    "message": "Failed to set test value"
                }
            
            # Test get
            retrieved_value = self.get(test_key)
            if not retrieved_value:
                return {
                    "status": "unhealthy",
                    "message": "Failed to retrieve test value"
                }
            
            # Test delete
            if not self.delete(test_key):
                return {
                    "status": "unhealthy",
                    "message": "Failed to delete test value"
                }
            
            return {
                "status": "healthy",
                "message": "Cache service is working properly"
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": f"Health check failed: {str(e)}"
            }

# Global caching service instance
caching_service = CachingService()
