import redis
from config.settings import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD

class RedisClient:
    """Singleton Redis client"""
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._client = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                db=REDIS_DB,
                password=REDIS_PASSWORD if REDIS_PASSWORD else None,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True
            )
    
    def get_client(self):
        """Get Redis client instance"""
        return self._client
    
    def ping(self):
        """Check Redis connection"""
        try:
            return self._client.ping()
        except Exception as e:
            return False
