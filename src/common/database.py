from pymongo import MongoClient
from config.settings import MONGODB_URI, MONGODB_DATABASE

class DatabaseClient:
    """Singleton MongoDB client"""
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._client = MongoClient(MONGODB_URI)
            self._db = self._client[MONGODB_DATABASE]
    
    def get_db(self):
        """Get database instance"""
        return self._db
    
    def get_collection(self, name):
        """Get collection by name"""
        return self._db[name]
    
    def ping(self):
        """Check MongoDB connection"""
        try:
            self._client.admin.command('ping')
            return True
        except Exception as e:
            return False
