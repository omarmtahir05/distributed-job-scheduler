# AWS EC2 Deployment Guide

## Prerequisites

- AWS Account
- AWS CLI configured
- SSH key pair for EC2 access

## EC2 Instance Requirements

- **Instance Type**: t3.medium or larger (2 vCPU, 4 GB RAM minimum)
- **OS**: Ubuntu 22.04 LTS
- **Storage**: 20 GB or more
- **Security Group**: Open ports 22, 5000, 8000, 3000, 6379, 27017

## Step-by-Step Deployment

### 1. Launch EC2 Instance

```bash
# Create security group
aws ec2 create-security-group \
    --group-name job-scheduler-sg \
    --description "Security group for job scheduler"

# Add inbound rules
aws ec2 authorize-security-group-ingress \
    --group-name job-scheduler-sg \
    --protocol tcp --port 22 --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
    --group-name job-scheduler-sg \
    --protocol tcp --port 5000 --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
    --group-name job-scheduler-sg \
    --protocol tcp --port 8000 --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
    --group-name job-scheduler-sg \
    --protocol tcp --port 3000 --cidr 0.0.0.0/0

# Launch instance
aws ec2 run-instances \
    --image-id ami-0c7217cdde317cfec \
    --instance-type t3.medium \
    --key-name your-key-pair \
    --security-groups job-scheduler-sg \
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=job-scheduler}]'
```

### 2. Connect to Instance

```bash
ssh -i your-key.pem ubuntu@<instance-public-ip>
```

### 3. Run Deployment Script

```bash
# Download and run deployment script
curl -O https://raw.githubusercontent.com/omarmtahir05/distributed-job-scheduler/main/deploy/aws_deploy.sh
chmod +x aws_deploy.sh
./aws_deploy.sh
```

### 4. Configure Environment

Edit the `.env` file with your configuration:

```bash
cd /opt/distributed-job-scheduler
nano .env
```

### 5. Restart Services

```bash
cd /opt/distributed-job-scheduler
docker-compose down
docker-compose up -d
```

## Scaling Workers

To scale the number of workers:

```bash
docker-compose up -d --scale worker=5
```

## Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f scheduler
docker-compose logs -f worker
docker-compose logs -f api
```

### Check Service Status

```bash
docker-compose ps
```

### Access Dashboard

Open your browser and navigate to:
```
http://<instance-public-ip>:3000
```

## Backup and Restore

### Backup MongoDB Data

```bash
docker-compose exec mongodb mongodump --out /backup
docker cp $(docker-compose ps -q mongodb):/backup ./backup
```

### Restore MongoDB Data

```bash
docker cp ./backup $(docker-compose ps -q mongodb):/backup
docker-compose exec mongodb mongorestore /backup
```

## Troubleshooting

### Services Not Starting

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart
```

### Connection Issues

1. Verify security group rules
2. Check if services are running: `docker-compose ps`
3. Test connectivity: `curl http://localhost:8000/health`

### Performance Issues

1. Check system resources: `htop`
2. Scale workers: `docker-compose up -d --scale worker=5`
3. Monitor Redis: `docker-compose exec redis redis-cli INFO`

## Maintenance

### Update Application

```bash
cd /opt/distributed-job-scheduler
git pull
docker-compose build
docker-compose up -d
```

### Clean Up

```bash
# Remove stopped containers
docker-compose rm

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune
```

## Cost Optimization

- Use Spot Instances for workers
- Schedule auto-scaling based on load
- Use Reserved Instances for production
- Monitor costs with AWS Cost Explorer
