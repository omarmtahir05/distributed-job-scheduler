import time
import uuid
import signal
import sys
from threading import Thread
from src.worker.worker_registry import WorkerRegistry
from src.worker.job_processor import JobProcessor
from src.scheduler.job_queue import JobQueue
from src.common.redis_client import RedisClient
from src.common.database import DatabaseClient
from src.common.logger import setup_logger
from config.settings import WORKER_HEARTBEAT_INTERVAL, JOB_PROCESSING_TIMEOUT

logger = setup_logger('worker', 'logs/worker.log')

class Worker:
    """Worker service that processes jobs from the queue"""
    
    def __init__(self):
        self.worker_id = f"worker-{uuid.uuid4()}"
        self.registry = WorkerRegistry(self.worker_id)
        self.processor = JobProcessor()
        self.job_queue = JobQueue()
        self.redis_client = RedisClient()
        self.db_client = DatabaseClient()
        self.running = False
        self.jobs_processed = 0
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info(f"Worker {self.worker_id} initialized")
    
    def start(self):
        """Start the worker service"""
        logger.info(f"Starting worker {self.worker_id}...")
        
        # Check dependencies
        if not self._check_dependencies():
            logger.error("Failed to connect to dependencies. Exiting...")
            sys.exit(1)
        
        # Register worker
        if not self.registry.register():
            logger.error("Failed to register worker. Exiting...")
            sys.exit(1)
        
        self.running = True
        
        # Start heartbeat thread
        heartbeat_thread = Thread(target=self._send_heartbeats, daemon=True)
        heartbeat_thread.start()
        
        # Main worker loop
        self._run_worker()
    
    def stop(self):
        """Stop the worker service"""
        logger.info(f"Stopping worker {self.worker_id}...")
        self.running = False
        self.registry.unregister()
    
    def _check_dependencies(self) -> bool:
        """Check if Redis and MongoDB are available"""
        redis_ok = self.redis_client.ping()
        mongo_ok = self.db_client.ping()
        
        if not redis_ok:
            logger.error("Failed to connect to Redis")
        
        if not mongo_ok:
            logger.error("Failed to connect to MongoDB")
        
        return redis_ok and mongo_ok
    
    def _send_heartbeats(self):
        """Send periodic heartbeats"""
        while self.running:
            self.registry.send_heartbeat(self.jobs_processed)
            time.sleep(WORKER_HEARTBEAT_INTERVAL)
    
    def _run_worker(self):
        """Main worker loop"""
        logger.info(f"Worker {self.worker_id} started processing jobs")
        
        while self.running:
            try:
                # Get next job from queue
                job = self.job_queue.dequeue_job()
                
                if job:
                    logger.info(f"Worker {self.worker_id} picked up job {job.job_id}")
                    
                    # Update job with worker ID
                    job.worker_id = self.worker_id
                    
                    # Process the job
                    try:
                        result = self.processor.process(job)
                        
                        # Mark job as completed
                        self.job_queue.complete_job(job.job_id, result)
                        self.jobs_processed += 1
                        
                        logger.info(
                            f"Worker {self.worker_id} completed job {job.job_id}. "
                            f"Total processed: {self.jobs_processed}"
                        )
                    except Exception as e:
                        # Mark job as failed
                        error_msg = f"Job processing failed: {str(e)}"
                        self.job_queue.fail_job(job.job_id, error_msg)
                        logger.error(f"Worker {self.worker_id} failed job {job.job_id}: {e}")
                else:
                    # No jobs available, wait
                    logger.debug(f"Worker {self.worker_id} waiting for jobs...")
                    time.sleep(2)
            
            except Exception as e:
                logger.error(f"Error in worker loop: {e}")
                time.sleep(5)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Worker {self.worker_id} received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)

def main():
    """Main entry point"""
    logger.info("="*50)
    logger.info("Distributed Job Worker Starting")
    logger.info("="*50)
    
    worker = Worker()
    worker.start()

if __name__ == '__main__':
    main()
