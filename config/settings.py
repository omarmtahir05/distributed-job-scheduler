import os
from dotenv import load_dotenv

load_dotenv()

# Redis Configuration
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

# MongoDB Configuration
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'job_scheduler')

# API Configuration
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = int(os.getenv('API_PORT', 5000))

# Scheduler Configuration
LEADER_ELECTION_TIMEOUT = int(os.getenv('LEADER_ELECTION_TIMEOUT', 30))
WORKER_HEARTBEAT_INTERVAL = int(os.getenv('WORKER_HEARTBEAT_INTERVAL', 5))
JOB_PROCESSING_TIMEOUT = int(os.getenv('JOB_PROCESSING_TIMEOUT', 300))
LEADER_LOCK_KEY = 'scheduler:leader:lock'
LEADER_LOCK_TIMEOUT = 30

# Job Queue Configuration
JOB_QUEUE_KEY = 'scheduler:job:queue'
JOB_PRIORITY_QUEUE_KEY = 'scheduler:job:priority:queue'
JOB_PROCESSING_KEY = 'scheduler:job:processing'
JOB_COMPLETED_KEY = 'scheduler:job:completed'
JOB_FAILED_KEY = 'scheduler:job:failed'

# Worker Configuration
WORKER_REGISTRY_KEY = 'scheduler:workers'
WORKER_HEARTBEAT_KEY = 'scheduler:worker:heartbeat'

# AWS Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', '')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', '')
