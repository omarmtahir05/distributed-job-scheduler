import time
import uuid
import psutil
from datetime import datetime
from typing import Dict, Any
from src.common.redis_client import RedisClient
from src.common.logger import setup_logger
from config.settings import WORKER_REGISTRY_KEY, WORKER_HEARTBEAT_KEY, WORKER_HEARTBEAT_INTERVAL

logger = setup_logger('worker_registry', 'logs/worker.log')

class WorkerRegistry:
    """Manages worker registration and heartbeat"""
    
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.redis_client = RedisClient().get_client()
        self.started_at = datetime.utcnow()
        logger.info(f"Worker registry initialized for worker {worker_id}")
    
    def register(self) -> bool:
        """Register worker in Redis"""
        try:
            worker_info = {
                'worker_id': self.worker_id,
                'started_at': self.started_at.isoformat(),
                'last_heartbeat': datetime.utcnow().isoformat(),
                'status': 'active',
                'jobs_processed': 0
            }
            
            # Store worker info in hash
            self.redis_client.hset(
                WORKER_REGISTRY_KEY,
                self.worker_id,
                str(worker_info)
            )
            
            logger.info(f"Worker {self.worker_id} registered successfully")
            return True
        except Exception as e:
            logger.error(f"Error registering worker {self.worker_id}: {e}")
            return False
    
    def send_heartbeat(self, jobs_processed: int = 0):
        """Send heartbeat to indicate worker is alive"""
        try:
            heartbeat_data = {
                'worker_id': self.worker_id,
                'timestamp': datetime.utcnow().isoformat(),
                'jobs_processed': jobs_processed,
                'cpu_percent': psutil.cpu_percent(),
                'memory_percent': psutil.virtual_memory().percent
            }
            
            # Update heartbeat timestamp
            key = f"{WORKER_HEARTBEAT_KEY}:{self.worker_id}"
            self.redis_client.setex(
                key,
                WORKER_HEARTBEAT_INTERVAL * 3,  # Expire after 3x interval
                str(heartbeat_data)
            )
            
            logger.debug(f"Heartbeat sent by worker {self.worker_id}")
        except Exception as e:
            logger.error(f"Error sending heartbeat for worker {self.worker_id}: {e}")
    
    def unregister(self):
        """Unregister worker from Redis"""
        try:
            self.redis_client.hdel(WORKER_REGISTRY_KEY, self.worker_id)
            self.redis_client.delete(f"{WORKER_HEARTBEAT_KEY}:{self.worker_id}")
            logger.info(f"Worker {self.worker_id} unregistered")
        except Exception as e:
            logger.error(f"Error unregistering worker {self.worker_id}: {e}")
    
    @staticmethod
    def get_active_workers(redis_client) -> Dict[str, Any]:
        """Get all active workers"""
        try:
            workers = redis_client.hgetall(WORKER_REGISTRY_KEY)
            return workers
        except Exception as e:
            logger.error(f"Error getting active workers: {e}")
            return {}
