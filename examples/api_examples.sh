# Example: Submit a batch job
curl -X POST http://localhost:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data_processing_job",
    "type": "batch",
    "priority": 1,
    "params": {
      "input_file": "data.csv",
      "operation": "transform"
    }
  }'

# Example: Get job status
curl http://localhost:8000/api/jobs/{job_id}

# Example: List all jobs
curl http://localhost:8000/api/jobs

# Example: Get system statistics
curl http://localhost:8000/api/stats

# Example: Get active workers
curl http://localhost:8000/api/workers
