#!/bin/bash

# AWS EC2 Deployment Script for Distributed Job Scheduler

set -e

echo "================================"
echo "Deploying Job Scheduler to AWS"
echo "================================"

# Configuration
APP_DIR="/opt/distributed-job-scheduler"
REPO_URL="https://github.com/omarmtahir05/distributed-job-scheduler.git"

# Update system
echo "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
fi

# Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Clone or update repository
if [ -d "$APP_DIR" ]; then
    echo "Updating application..."
    cd $APP_DIR
    git pull
else
    echo "Cloning repository..."
    sudo mkdir -p $APP_DIR
    sudo chown $USER:$USER $APP_DIR
    git clone $REPO_URL $APP_DIR
    cd $APP_DIR
fi

# Create environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
fi

# Create logs directory
mkdir -p logs

# Build and start services
echo "Building Docker images..."
docker-compose build

echo "Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo "Waiting for services to start..."
sleep 10

# Check service health
echo "Checking service health..."
if docker-compose ps | grep -q "Up"; then
    echo "✓ Services are running"
else
    echo "✗ Some services failed to start"
    docker-compose logs
    exit 1
fi

# Display service URLs
echo ""
echo "================================"
echo "Deployment Complete!"
echo "================================"
echo "API: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4):8000"
echo "Dashboard: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4):3000"
echo "Scheduler: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4):5000"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo "================================"
