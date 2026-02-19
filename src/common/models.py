from enum import Enum
from datetime import datetime
from typing import Dict, Any, Optional

class JobStatus(Enum):
    """Job status enumeration"""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class JobPriority(Enum):
    """Job priority levels"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3

class Job:
    """Job model"""
    def __init__(
        self,
        job_id: str,
        name: str,
        job_type: str,
        priority: int = JobPriority.NORMAL.value,
        params: Optional[Dict[str, Any]] = None,
        status: str = JobStatus.PENDING.value,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        started_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        worker_id: Optional[str] = None,
        result: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
        retry_count: int = 0,
        max_retries: int = 3
    ):
        self.job_id = job_id
        self.name = name
        self.job_type = job_type
        self.priority = priority
        self.params = params or {}
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.started_at = started_at
        self.completed_at = completed_at
        self.worker_id = worker_id
        self.result = result
        self.error = error
        self.retry_count = retry_count
        self.max_retries = max_retries
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary"""
        return {
            'job_id': self.job_id,
            'name': self.name,
            'job_type': self.job_type,
            'priority': self.priority,
            'params': self.params,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'worker_id': self.worker_id,
            'result': self.result,
            'error': self.error,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Job':
        """Create job from dictionary"""
        return cls(
            job_id=data['job_id'],
            name=data['name'],
            job_type=data['job_type'],
            priority=data.get('priority', JobPriority.NORMAL.value),
            params=data.get('params', {}),
            status=data.get('status', JobStatus.PENDING.value),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else None,
            started_at=datetime.fromisoformat(data['started_at']) if data.get('started_at') else None,
            completed_at=datetime.fromisoformat(data['completed_at']) if data.get('completed_at') else None,
            worker_id=data.get('worker_id'),
            result=data.get('result'),
            error=data.get('error'),
            retry_count=data.get('retry_count', 0),
            max_retries=data.get('max_retries', 3)
        )
