import time
import uuid
from datetime import datetime
from typing import Optional
from src.common.redis_client import RedisClient
from src.common.logger import setup_logger
from config.settings import LEADER_LOCK_KEY, LEADER_LOCK_TIMEOUT

logger = setup_logger('leader_election', 'logs/scheduler.log')

class LeaderElection:
    """Handles leader election using Redis distributed locks"""
    
    def __init__(self):
        self.redis_client = RedisClient().get_client()
        self.instance_id = str(uuid.uuid4())
        self.is_leader = False
        logger.info(f"Leader election initialized with instance ID: {self.instance_id}")
    
    def acquire_leadership(self) -> bool:
        """Attempt to acquire leadership lock"""
        try:
            # Try to set the lock with NX (only if not exists) and EX (expiration)
            result = self.redis_client.set(
                LEADER_LOCK_KEY,
                self.instance_id,
                nx=True,
                ex=LEADER_LOCK_TIMEOUT
            )
            
            if result:
                self.is_leader = True
                logger.info(f"Leadership acquired by instance {self.instance_id}")
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error acquiring leadership: {e}")
            return False
    
    def renew_leadership(self) -> bool:
        """Renew leadership lock if this instance is the leader"""
        try:
            if not self.is_leader:
                return False
            
            # Check if we still hold the lock
            current_leader = self.redis_client.get(LEADER_LOCK_KEY)
            
            if current_leader == self.instance_id:
                # Renew the lock
                self.redis_client.expire(LEADER_LOCK_KEY, LEADER_LOCK_TIMEOUT)
                logger.debug(f"Leadership renewed by instance {self.instance_id}")
                return True
            else:
                # We lost leadership
                self.is_leader = False
                logger.warning(f"Leadership lost by instance {self.instance_id}")
                return False
        except Exception as e:
            logger.error(f"Error renewing leadership: {e}")
            self.is_leader = False
            return False
    
    def release_leadership(self):
        """Release leadership lock"""
        try:
            if self.is_leader:
                current_leader = self.redis_client.get(LEADER_LOCK_KEY)
                if current_leader == self.instance_id:
                    self.redis_client.delete(LEADER_LOCK_KEY)
                    logger.info(f"Leadership released by instance {self.instance_id}")
                self.is_leader = False
        except Exception as e:
            logger.error(f"Error releasing leadership: {e}")
    
    def get_current_leader(self) -> Optional[str]:
        """Get the current leader instance ID"""
        try:
            return self.redis_client.get(LEADER_LOCK_KEY)
        except Exception as e:
            logger.error(f"Error getting current leader: {e}")
            return None
    
    def wait_for_leadership(self, check_interval: int = 5):
        """Wait and continuously try to acquire leadership"""
        while not self.is_leader:
            if self.acquire_leadership():
                break
            
            logger.info(f"Instance {self.instance_id} waiting for leadership...")
            time.sleep(check_interval)
