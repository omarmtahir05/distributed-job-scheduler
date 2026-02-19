from flask import Flask, send_file
import os
from src.common.logger import setup_logger

app = Flask(__name__)
logger = setup_logger('dashboard', 'logs/dashboard.log')

@app.route('/')
def index():
    """Serve the dashboard HTML"""
    dashboard_path = os.path.join(os.path.dirname(__file__), 'dashboard.html')
    return send_file(dashboard_path)

def main():
    """Main entry point"""
    logger.info("="*50)
    logger.info("Starting Monitoring Dashboard")
    logger.info("Dashboard available at http://localhost:3000")
    logger.info("="*50)
    
    app.run(host='0.0.0.0', port=3000, debug=False)

if __name__ == '__main__':
    main()
