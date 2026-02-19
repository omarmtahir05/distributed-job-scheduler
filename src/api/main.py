import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from src.scheduler.job_queue import JobQueue
from src.common.models import Job, JobStatus, JobPriority
from src.common.redis_client import RedisClient
from src.common.database import DatabaseClient
from src.common.logger import setup_logger
from config.settings import API_HOST, API_PORT

app = Flask(__name__)
CORS(app)

logger = setup_logger('api', 'logs/api.log')

# Initialize services
job_queue = JobQueue()
redis_client = RedisClient()
db_client = DatabaseClient()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    redis_ok = redis_client.ping()
    mongo_ok = db_client.ping()
    
    return jsonify({
        'status': 'healthy' if (redis_ok and mongo_ok) else 'unhealthy',
        'redis': 'connected' if redis_ok else 'disconnected',
        'mongodb': 'connected' if mongo_ok else 'disconnected',
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create and enqueue a new job"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('type'):
            return jsonify({'error': 'Missing required fields: name, type'}), 400
        
        # Create job
        job = Job(
            job_id=str(uuid.uuid4()),
            name=data['name'],
            job_type=data['type'],
            priority=data.get('priority', JobPriority.NORMAL.value),
            params=data.get('params', {}),
            max_retries=data.get('max_retries', 3)
        )
        
        # Enqueue job
        if job_queue.enqueue_job(job):
            logger.info(f"Job {job.job_id} created and enqueued")
            return jsonify({
                'message': 'Job created successfully',
                'job': job.to_dict()
            }), 201
        else:
            logger.error(f"Failed to enqueue job {job.job_id}")
            return jsonify({'error': 'Failed to enqueue job'}), 500
    
    except Exception as e:
        logger.error(f"Error creating job: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get job details by ID"""
    try:
        job = job_queue.get_job(job_id)
        
        if job:
            return jsonify(job.to_dict()), 200
        else:
            return jsonify({'error': 'Job not found'}), 404
    
    except Exception as e:
        logger.error(f"Error getting job {job_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List jobs with optional filters"""
    try:
        status = request.args.get('status')
        limit = int(request.args.get('limit', 100))
        
        jobs = job_queue.list_jobs(status=status, limit=limit)
        
        return jsonify({
            'count': len(jobs),
            'jobs': [job.to_dict() for job in jobs]
        }), 200
    
    except Exception as e:
        logger.error(f"Error listing jobs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/jobs/<job_id>', methods=['DELETE'])
def cancel_job(job_id):
    """Cancel a job"""
    try:
        job = job_queue.get_job(job_id)
        
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        if job.status in [JobStatus.COMPLETED.value, JobStatus.FAILED.value]:
            return jsonify({'error': 'Cannot cancel completed or failed job'}), 400
        
        # Update job status to cancelled
        db_client.get_collection('jobs').update_one(
            {'job_id': job_id},
            {'$set': {
                'status': JobStatus.CANCELLED.value,
                'updated_at': datetime.utcnow().isoformat()
            }}
        )
        
        logger.info(f"Job {job_id} cancelled")
        return jsonify({'message': 'Job cancelled successfully'}), 200
    
    except Exception as e:
        logger.error(f"Error cancelling job {job_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        queue_stats = job_queue.get_queue_length()
        
        # Get job counts by status
        jobs_collection = db_client.get_collection('jobs')
        
        total_jobs = jobs_collection.count_documents({})
        completed_jobs = jobs_collection.count_documents({'status': JobStatus.COMPLETED.value})
        failed_jobs = jobs_collection.count_documents({'status': JobStatus.FAILED.value})
        processing_jobs = jobs_collection.count_documents({'status': JobStatus.PROCESSING.value})
        
        # Get active workers
        from src.worker.worker_registry import WorkerRegistry
        workers = WorkerRegistry.get_active_workers(redis_client.get_client())
        
        return jsonify({
            'queue': queue_stats,
            'jobs': {
                'total': total_jobs,
                'completed': completed_jobs,
                'failed': failed_jobs,
                'processing': processing_jobs,
                'success_rate': (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0
            },
            'workers': {
                'active': len(workers)
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/workers', methods=['GET'])
def get_workers():
    """Get active workers"""
    try:
        from src.worker.worker_registry import WorkerRegistry
        workers = WorkerRegistry.get_active_workers(redis_client.get_client())
        
        return jsonify({
            'count': len(workers),
            'workers': list(workers.keys())
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting workers: {e}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

def main():
    """Main entry point"""
    logger.info("="*50)
    logger.info("Starting REST API Server")
    logger.info(f"Listening on {API_HOST}:{API_PORT}")
    logger.info("="*50)
    
    app.run(host=API_HOST, port=API_PORT, debug=False)

if __name__ == '__main__':
    main()
