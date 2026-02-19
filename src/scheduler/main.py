import time
import signal
import sys
from threading import Thread
from src.scheduler.leader_election import LeaderElection
from src.scheduler.job_queue import JobQueue
from src.common.redis_client import RedisClient
from src.common.database import DatabaseClient
from src.common.logger import setup_logger
from config.settings import LEADER_ELECTION_TIMEOUT

logger = setup_logger('scheduler', 'logs/scheduler.log')

class Scheduler:
    """Main scheduler service with leader election"""
    
    def __init__(self):
        self.leader_election = LeaderElection()
        self.job_queue = JobQueue()
        self.running = False
        self.redis_client = RedisClient()
        self.db_client = DatabaseClient()
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("Scheduler service initialized")
    
    def start(self):
        """Start the scheduler service"""
        logger.info("Starting scheduler service...")
        
        # Check dependencies
        if not self._check_dependencies():
            logger.error("Failed to connect to dependencies. Exiting...")
            sys.exit(1)
        
        self.running = True
        
        # Start leadership management thread
        leadership_thread = Thread(target=self._manage_leadership, daemon=True)
        leadership_thread.start()
        
        # Main scheduler loop
        self._run_scheduler()
    
    def stop(self):
        """Stop the scheduler service"""
        logger.info("Stopping scheduler service...")
        self.running = False
        self.leader_election.release_leadership()
    
    def _check_dependencies(self) -> bool:
        """Check if Redis and MongoDB are available"""
        redis_ok = self.redis_client.ping()
        mongo_ok = self.db_client.ping()
        
        if not redis_ok:
            logger.error("Failed to connect to Redis")
        
        if not mongo_ok:
            logger.error("Failed to connect to MongoDB")
        
        return redis_ok and mongo_ok
    
    def _manage_leadership(self):
        """Manage leadership election and renewal"""
        while self.running:
            if not self.leader_election.is_leader:
                # Try to acquire leadership
                self.leader_election.acquire_leadership()
            else:
                # Renew leadership
                if not self.leader_election.renew_leadership():
                    logger.warning("Lost leadership, will try to reacquire")
            
            time.sleep(LEADER_ELECTION_TIMEOUT // 3)  # Renew more frequently than timeout
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        logger.info("Scheduler loop started")
        
        while self.running:
            try:
                if self.leader_election.is_leader:
                    # Perform scheduler duties
                    self._scheduler_tick()
                else:
                    # Not leader, just wait
                    logger.debug("Not leader, waiting...")
                
                time.sleep(1)  # Check every second
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}")
                time.sleep(5)  # Wait before retrying
    
    def _scheduler_tick(self):
        """Perform scheduler work (when leader)"""
        try:
            # Get queue statistics
            queue_stats = self.job_queue.get_queue_length()
            
            if queue_stats:
                total_pending = queue_stats.get('normal', 0) + queue_stats.get('priority', 0)
                
                if total_pending > 0:
                    logger.info(
                        f"Queue status - Pending: {total_pending}, "
                        f"Processing: {queue_stats.get('processing', 0)}, "
                        f"Completed: {queue_stats.get('completed', 0)}, "
                        f"Failed: {queue_stats.get('failed', 0)}"
                    )
            
            # Check for stuck jobs (jobs in processing for too long)
            self._check_stuck_jobs()
            
        except Exception as e:
            logger.error(f"Error in scheduler tick: {e}")
    
    def _check_stuck_jobs(self):
        """Check for jobs that have been processing for too long"""
        # This would implement timeout logic for stuck jobs
        # For now, it's a placeholder
        pass
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)

def main():
    """Main entry point"""
    logger.info("="*50)
    logger.info("Distributed Job Scheduler Starting")
    logger.info("="*50)
    
    scheduler = Scheduler()
    scheduler.start()

if __name__ == '__main__':
    main()
