import json
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from src.common.redis_client import RedisClient
from src.common.database import DatabaseClient
from src.common.models import Job, JobStatus, JobPriority
from src.common.logger import setup_logger
from config.settings import (
    JOB_QUEUE_KEY, JOB_PRIORITY_QUEUE_KEY, JOB_PROCESSING_KEY,
    JOB_COMPLETED_KEY, JOB_FAILED_KEY
)

logger = setup_logger('job_queue', 'logs/scheduler.log')

class JobQueue:
    """Manages job queue operations using Redis"""
    
    def __init__(self):
        self.redis_client = RedisClient().get_client()
        self.db_client = DatabaseClient()
        self.jobs_collection = self.db_client.get_collection('jobs')
        logger.info("Job queue initialized")
    
    def enqueue_job(self, job: Job) -> bool:
        """Add a job to the queue"""
        try:
            # Save job to database
            self.jobs_collection.insert_one(job.to_dict())
            
            # Add job to appropriate Redis queue based on priority
            job_data = json.dumps(job.to_dict())
            
            if job.priority >= JobPriority.HIGH.value:
                # High priority jobs go to priority queue
                self.redis_client.lpush(JOB_PRIORITY_QUEUE_KEY, job_data)
                logger.info(f"Job {job.job_id} enqueued to priority queue")
            else:
                # Normal jobs go to normal queue
                self.redis_client.lpush(JOB_QUEUE_KEY, job_data)
                logger.info(f"Job {job.job_id} enqueued to normal queue")
            
            # Update job status
            self._update_job_status(job.job_id, JobStatus.QUEUED.value)
            
            return True
        except Exception as e:
            logger.error(f"Error enqueueing job {job.job_id}: {e}")
            return False
    
    def dequeue_job(self) -> Optional[Job]:
        """Get next job from queue (priority queue first)"""
        try:
            # Check priority queue first
            job_data = self.redis_client.rpop(JOB_PRIORITY_QUEUE_KEY)
            
            # If no priority jobs, check normal queue
            if not job_data:
                job_data = self.redis_client.rpop(JOB_QUEUE_KEY)
            
            if job_data:
                job_dict = json.loads(job_data)
                job = Job.from_dict(job_dict)
                
                # Move to processing queue
                self.redis_client.lpush(JOB_PROCESSING_KEY, job_data)
                self._update_job_status(job.job_id, JobStatus.PROCESSING.value)
                
                logger.info(f"Job {job.job_id} dequeued for processing")
                return job
            
            return None
        except Exception as e:
            logger.error(f"Error dequeuing job: {e}")
            return None
    
    def complete_job(self, job_id: str, result: Dict[str, Any]):
        """Mark job as completed"""
        try:
            # Update job in database
            self.jobs_collection.update_one(
                {'job_id': job_id},
                {
                    '$set': {
                        'status': JobStatus.COMPLETED.value,
                        'result': result,
                        'completed_at': datetime.utcnow().isoformat(),
                        'updated_at': datetime.utcnow().isoformat()
                    }
                }
            )
            
            # Remove from processing queue
            self._remove_from_processing(job_id)
            
            # Add to completed set
            self.redis_client.sadd(JOB_COMPLETED_KEY, job_id)
            
            logger.info(f"Job {job_id} completed successfully")
        except Exception as e:
            logger.error(f"Error completing job {job_id}: {e}")
    
    def fail_job(self, job_id: str, error: str, retry: bool = True):
        """Mark job as failed"""
        try:
            job_doc = self.jobs_collection.find_one({'job_id': job_id})
            
            if not job_doc:
                logger.error(f"Job {job_id} not found in database")
                return
            
            retry_count = job_doc.get('retry_count', 0)
            max_retries = job_doc.get('max_retries', 3)
            
            # Check if we should retry
            if retry and retry_count < max_retries:
                # Increment retry count and re-queue
                self.jobs_collection.update_one(
                    {'job_id': job_id},
                    {
                        '$set': {
                            'status': JobStatus.PENDING.value,
                            'retry_count': retry_count + 1,
                            'error': error,
                            'updated_at': datetime.utcnow().isoformat()
                        }
                    }
                )
                
                # Re-enqueue the job
                job = Job.from_dict(job_doc)
                job.retry_count = retry_count + 1
                self.enqueue_job(job)
                
                logger.info(f"Job {job_id} failed, retrying (attempt {retry_count + 1}/{max_retries})")
            else:
                # Mark as permanently failed
                self.jobs_collection.update_one(
                    {'job_id': job_id},
                    {
                        '$set': {
                            'status': JobStatus.FAILED.value,
                            'error': error,
                            'completed_at': datetime.utcnow().isoformat(),
                            'updated_at': datetime.utcnow().isoformat()
                        }
                    }
                )
                
                # Add to failed set
                self.redis_client.sadd(JOB_FAILED_KEY, job_id)
                
                logger.error(f"Job {job_id} permanently failed: {error}")
            
            # Remove from processing queue
            self._remove_from_processing(job_id)
        except Exception as e:
            logger.error(f"Error failing job {job_id}: {e}")
    
    def get_queue_length(self) -> Dict[str, int]:
        """Get lengths of all queues"""
        try:
            return {
                'normal': self.redis_client.llen(JOB_QUEUE_KEY),
                'priority': self.redis_client.llen(JOB_PRIORITY_QUEUE_KEY),
                'processing': self.redis_client.llen(JOB_PROCESSING_KEY),
                'completed': self.redis_client.scard(JOB_COMPLETED_KEY),
                'failed': self.redis_client.scard(JOB_FAILED_KEY)
            }
        except Exception as e:
            logger.error(f"Error getting queue lengths: {e}")
            return {}
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID from database"""
        try:
            job_doc = self.jobs_collection.find_one({'job_id': job_id})
            if job_doc:
                job_doc.pop('_id', None)  # Remove MongoDB ID
                return Job.from_dict(job_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting job {job_id}: {e}")
            return None
    
    def list_jobs(self, status: Optional[str] = None, limit: int = 100) -> List[Job]:
        """List jobs with optional status filter"""
        try:
            query = {'status': status} if status else {}
            cursor = self.jobs_collection.find(query).sort('created_at', -1).limit(limit)
            
            jobs = []
            for job_doc in cursor:
                job_doc.pop('_id', None)
                jobs.append(Job.from_dict(job_doc))
            
            return jobs
        except Exception as e:
            logger.error(f"Error listing jobs: {e}")
            return []
    
    def _update_job_status(self, job_id: str, status: str):
        """Update job status in database"""
        try:
            update_data = {
                'status': status,
                'updated_at': datetime.utcnow().isoformat()
            }
            
            if status == JobStatus.PROCESSING.value:
                update_data['started_at'] = datetime.utcnow().isoformat()
            
            self.jobs_collection.update_one(
                {'job_id': job_id},
                {'$set': update_data}
            )
        except Exception as e:
            logger.error(f"Error updating job status {job_id}: {e}")
    
    def _remove_from_processing(self, job_id: str):
        """Remove job from processing queue"""
        try:
            # Get all items from processing queue
            processing_jobs = self.redis_client.lrange(JOB_PROCESSING_KEY, 0, -1)
            
            # Find and remove the job
            for job_data in processing_jobs:
                job_dict = json.loads(job_data)
                if job_dict['job_id'] == job_id:
                    self.redis_client.lrem(JOB_PROCESSING_KEY, 1, job_data)
                    break
        except Exception as e:
            logger.error(f"Error removing job {job_id} from processing queue: {e}")
