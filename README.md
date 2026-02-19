# Distributed Job Scheduling System

A fault-tolerant distributed job scheduler that supports 500+ jobs per hour with automatic failover, multi-worker architecture, and real-time monitoring.

## Features

- **Fault-Tolerant Architecture**: Leader election using Redis locks for automatic failover
- **Multi-Worker Support**: Horizontal scaling with multiple worker nodes
- **Job Queue Management**: Redis-based job queue with priority support
- **Real-Time Monitoring**: Web-based dashboard for job tracking and system metrics
- **REST API**: Comprehensive API for job submission and status tracking
- **Containerized Deployment**: Docker containers for easy deployment
- **AWS Ready**: Deployment scripts for AWS EC2

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Scheduler  │────▶│    Redis    │◀────│   Workers   │
│  (Leader)   │     │   (Queue)   │     │  (3+ nodes) │
└─────────────┘     └─────────────┘     └─────────────┘
       │                   │                    │
       │                   │                    │
       ▼                   ▼                    ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  REST API   │────▶│   MongoDB   │◀────│  Dashboard  │
│  (Port 8000)│     │  (Storage)  │     │ (Port 3000) │
└─────────────┘     └─────────────┘     └─────────────┘
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Redis
- MongoDB

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/omarmtahir05/distributed-job-scheduler.git
cd distributed-job-scheduler
```

2. Create environment file:
```bash
cp .env.example .env
```

3. Start services with Docker Compose:
```bash
docker-compose up -d
```

4. Access the services:
- API: http://localhost:8000
- Dashboard: http://localhost:3000
- Scheduler: http://localhost:5000

### Manual Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start Redis and MongoDB:
```bash
# Redis
redis-server

# MongoDB
mongod --dbpath /data/db
```

3. Start the scheduler:
```bash
python src/scheduler/main.py
```

4. Start workers (in separate terminals):
```bash
python src/worker/main.py
```

5. Start the API:
```bash
python src/api/main.py
```

6. Start the dashboard:
```bash
python src/monitoring/dashboard.py
```

## API Usage

### Submit a Job

```bash
curl -X POST http://localhost:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data_processing",
    "type": "batch",
    "priority": 1,
    "params": {
      "input_file": "data.csv",
      "operation": "transform"
    }
  }'
```

### Get Job Status

```bash
curl http://localhost:8000/api/jobs/{job_id}
```

### List All Jobs

```bash
curl http://localhost:8000/api/jobs
```

## AWS Deployment

### EC2 Setup

1. Launch EC2 instances (t3.medium or larger recommended)
2. Install Docker and Docker Compose
3. Clone the repository
4. Configure security groups (ports: 5000, 8000, 3000, 6379, 27017)
5. Run deployment script:

```bash
chmod +x deploy/aws_deploy.sh
./deploy/aws_deploy.sh
```

## Configuration

Edit `.env` file to configure:

- Redis connection settings
- MongoDB connection string
- Leader election timeout
- Worker heartbeat interval
- Job processing timeout
- AWS credentials (for EC2 deployment)

## Monitoring

The dashboard provides:

- Real-time job queue status
- Worker health and performance metrics
- Job success/failure rates
- System resource utilization
- Leader election status

## Development

### Project Structure

```
distributed-job-scheduler/
├── src/
│   ├── scheduler/      # Leader election and job scheduling
│   ├── worker/         # Job processing workers
│   ├── api/           # REST API server
│   ├── monitoring/    # Dashboard and metrics
│   └── common/        # Shared utilities
├── tests/             # Unit and integration tests
├── deploy/            # Deployment scripts
├── config/            # Configuration files
└── docs/              # Additional documentation
```

### Running Tests

```bash
pytest tests/
```

## Performance

- Handles 500+ jobs per hour
- Sub-second job scheduling latency
- Automatic failover in <30 seconds
- Horizontal scaling up to 10+ workers

## License

MIT License

## Contributing

Pull requests are welcome. For major changes, please open an issue first.
