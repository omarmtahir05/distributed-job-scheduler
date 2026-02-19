import pytest
from unittest.mock import Mock, patch
from src.scheduler.job_queue import JobQueue
from src.common.models import Job, JobStatus, JobPriority
import uuid

@pytest.fixture
def mock_redis():
    """Mock Redis client"""
    with patch('src.common.redis_client.RedisClient') as mock:
        redis_client = Mock()
        mock.return_value.get_client.return_value = redis_client
        yield redis_client

@pytest.fixture
def mock_mongodb():
    """Mock MongoDB client"""
    with patch('src.common.database.DatabaseClient') as mock:
        db_client = Mock()
        collection = Mock()
        mock.return_value.get_collection.return_value = collection
        yield collection

def test_enqueue_job(mock_redis, mock_mongodb):
    """Test job enqueuing"""
    job_queue = JobQueue()
    
    job = Job(
        job_id=str(uuid.uuid4()),
        name="test_job",
        job_type="batch",
        priority=JobPriority.NORMAL.value
    )
    
    result = job_queue.enqueue_job(job)
    assert result == True
    
    # Verify Redis was called
    assert mock_redis.lpush.called

def test_prioritize_high_priority_jobs(mock_redis, mock_mongodb):
    """Test that high priority jobs go to priority queue"""
    job_queue = JobQueue()
    
    high_priority_job = Job(
        job_id=str(uuid.uuid4()),
        name="urgent_job",
        job_type="batch",
        priority=JobPriority.HIGH.value
    )
    
    job_queue.enqueue_job(high_priority_job)
    
    # Verify high priority job was added to priority queue
    assert mock_redis.lpush.called

def test_get_queue_length(mock_redis, mock_mongodb):
    """Test getting queue lengths"""
    mock_redis.llen.return_value = 5
    mock_redis.scard.return_value = 10
    
    job_queue = JobQueue()
    lengths = job_queue.get_queue_length()
    
    assert 'normal' in lengths
    assert 'priority' in lengths
    assert 'processing' in lengths
