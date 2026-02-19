import pytest
import uuid
from datetime import datetime
from src.common.models import Job, JobStatus, JobPriority

def test_job_creation():
    """Test job creation"""
    job_id = str(uuid.uuid4())
    job = Job(
        job_id=job_id,
        name="test_job",
        job_type="batch",
        priority=JobPriority.NORMAL.value
    )
    
    assert job.job_id == job_id
    assert job.name == "test_job"
    assert job.job_type == "batch"
    assert job.priority == JobPriority.NORMAL.value
    assert job.status == JobStatus.PENDING.value

def test_job_to_dict():
    """Test job serialization to dictionary"""
    job = Job(
        job_id="test-123",
        name="test_job",
        job_type="batch"
    )
    
    job_dict = job.to_dict()
    
    assert job_dict['job_id'] == "test-123"
    assert job_dict['name'] == "test_job"
    assert job_dict['job_type'] == "batch"
    assert 'created_at' in job_dict
    assert 'status' in job_dict

def test_job_from_dict():
    """Test job deserialization from dictionary"""
    job_data = {
        'job_id': "test-456",
        'name': "test_job",
        'job_type': "data_processing",
        'priority': JobPriority.HIGH.value,
        'params': {'key': 'value'},
        'status': JobStatus.PENDING.value,
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat()
    }
    
    job = Job.from_dict(job_data)
    
    assert job.job_id == "test-456"
    assert job.name == "test_job"
    assert job.job_type == "data_processing"
    assert job.priority == JobPriority.HIGH.value
    assert job.params == {'key': 'value'}

def test_job_status_enum():
    """Test job status enumeration"""
    assert JobStatus.PENDING.value == "pending"
    assert JobStatus.QUEUED.value == "queued"
    assert JobStatus.PROCESSING.value == "processing"
    assert JobStatus.COMPLETED.value == "completed"
    assert JobStatus.FAILED.value == "failed"
    assert JobStatus.CANCELLED.value == "cancelled"

def test_job_priority_enum():
    """Test job priority enumeration"""
    assert JobPriority.LOW.value == 0
    assert JobPriority.NORMAL.value == 1
    assert JobPriority.HIGH.value == 2
    assert JobPriority.CRITICAL.value == 3
