# 🚀 Deployment Guide

Comprehensive deployment guide for the AI Voice Assistant application in various environments.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Systemd Service (Linux)](#systemd-service-linux)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Nginx Reverse Proxy](#nginx-reverse-proxy)
6. [SSL/TLS Configuration](#ssltls-configuration)
7. [Environment Configuration](#environment-configuration)
8. [Monitoring and Logging](#monitoring-and-logging)
9. [Scaling and Load Balancing](#scaling-and-load-balancing)
10. [Troubleshooting](#troubleshooting)

---

## Local Development

### Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd AI-Voice-Assistant-Web

# 2. Run setup script
chmod +x setup.sh
./setup.sh

# 3. Configure environment
cp .env.example .env
# Edit .env and add your API keys

# 4. Activate virtual environment
source venv/bin/activate

# 5. Run the application
python app.py
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create logs directory
mkdir -p logs

# Run application
python app.py
```

### Development Mode

```bash
# Enable debug mode in .env
FLASK_ENV=development
FLASK_DEBUG=True

# Run with auto-reload
python app.py
```

---

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# 1. Create environment file
cp .env.example .env
# Edit .env with your configuration

# 2. Start services
docker-compose up -d

# 3. View logs
docker-compose logs -f

# 4. Stop services
docker-compose down
```

### Using Docker Directly

```bash
# Build image
docker build -t ai-voice-assistant:latest .

# Run container
docker run -d \
  -p 5000:5000 \
  --env-file .env \
  --name voice-assistant \
  --restart unless-stopped \
  ai-voice-assistant:latest

# View logs
docker logs -f voice-assistant

# Stop container
docker stop voice-assistant
docker rm voice-assistant
```

### Production Docker Setup

```bash
# Use production environment
docker run -d \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e FLASK_DEBUG=False \
  -e OPENAI_API_KEY=your_key \
  -e AI_PROVIDER=openai \
  -e SECRET_KEY=your_secret_key \
  -v $(pwd)/logs:/app/logs \
  --name voice-assistant \
  --restart unless-stopped \
  --health-cmd "python -c 'import requests; requests.get(\"http://localhost:5000/health\")'" \
  --health-interval 30s \
  --health-timeout 10s \
  --health-retries 3 \
  ai-voice-assistant:latest
```

---

## Systemd Service (Linux)

### Installation

```bash
# 1. Copy application to /var/www
sudo cp -r . /var/www/AI-Voice-Assistant-Web
cd /var/www/AI-Voice-Assistant-Web

# 2. Set up virtual environment
sudo -u www-data ./setup.sh

# 3. Configure environment
sudo nano .env
# Add your configuration

# 4. Copy systemd service file
sudo cp voice-assistant.service /etc/systemd/system/

# 5. Edit service file if needed
sudo nano /etc/systemd/system/voice-assistant.service

# 6. Reload systemd
sudo systemctl daemon-reload

# 7. Enable and start service
sudo systemctl enable voice-assistant
sudo systemctl start voice-assistant
```

### Service Management

```bash
# Start service
sudo systemctl start voice-assistant

# Stop service
sudo systemctl stop voice-assistant

# Restart service
sudo systemctl restart voice-assistant

# Check status
sudo systemctl status voice-assistant

# View logs
sudo journalctl -u voice-assistant -f

# View recent logs
sudo journalctl -u voice-assistant -n 100
```

---

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (v1.20+)
- kubectl configured
- Ingress controller (nginx-ingress recommended)
- cert-manager for SSL certificates

### Deployment Steps

```bash
# 1. Create namespace
kubectl create namespace voice-assistant

# 2. Create secrets
kubectl create secret generic voice-assistant-secrets \
  --from-literal=openai_api_key=your_openai_key \
  --from-literal=anthropic_api_key=your_anthropic_key \
  --from-literal=secret_key=your_secret_key \
  -n voice-assistant

# 3. Update ConfigMap (edit k8s/deployment.yaml)
kubectl apply -f k8s/deployment.yaml -n voice-assistant

# 4. Apply ingress (update domain first)
kubectl apply -f k8s/ingress.yaml -n voice-assistant

# 5. Verify deployment
kubectl get pods -n voice-assistant
kubectl get svc -n voice-assistant
kubectl get ingress -n voice-assistant
```

### Scaling

```bash
# Manual scaling
kubectl scale deployment ai-voice-assistant --replicas=5 -n voice-assistant

# Auto-scaling is configured via HPA in k8s/ingress.yaml
kubectl get hpa -n voice-assistant

# Check scaling events
kubectl describe hpa ai-voice-assistant-hpa -n voice-assistant
```

### Monitoring

```bash
# View logs
kubectl logs -f deployment/ai-voice-assistant -n voice-assistant

# View logs from specific pod
kubectl logs -f <pod-name> -n voice-assistant

# Execute command in pod
kubectl exec -it <pod-name> -n voice-assistant -- /bin/bash

# Check resource usage
kubectl top pods -n voice-assistant
kubectl top nodes
```

---

## Nginx Reverse Proxy

### Installation

```bash
# Install Nginx
sudo apt update
sudo apt install nginx

# Copy configuration
sudo cp nginx.conf /etc/nginx/sites-available/voice-assistant

# Update domain name
sudo nano /etc/nginx/sites-available/voice-assistant
# Change voice-assistant.yourdomain.com to your domain

# Enable site
sudo ln -s /etc/nginx/sites-available/voice-assistant /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

### Load Balancing

```nginx
# Edit nginx.conf upstream block
upstream voice_assistant {
    least_conn;  # Use least_conn or ip_hash
    server localhost:5000 weight=3;
    server localhost:5001 weight=2;
    server localhost:5002 weight=1;
    keepalive 32;
}
```

---

## SSL/TLS Configuration

### Using Let's Encrypt (Certbot)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d voice-assistant.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run

# Certificate will auto-renew via cron/systemd
```

### Manual SSL Certificate

```bash
# Update nginx.conf with your certificate paths
ssl_certificate /path/to/fullchain.pem;
ssl_certificate_key /path/to/privkey.pem;

# Reload Nginx
sudo systemctl reload nginx
```

---

## Environment Configuration

### Production Environment Variables

```bash
# .env for production
FLASK_ENV=production
FLASK_DEBUG=False
HOST=0.0.0.0
PORT=5000

# AI Provider
AI_PROVIDER=openai
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4o-mini

# Security
SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">
CORS_ORIGINS=https://yourdomain.com

# Performance
MAX_CONVERSATION_HISTORY=20
SESSION_TIMEOUT=3600

# Security Features
ENABLE_RATE_LIMITING=True
ENABLE_SECURITY_HEADERS=True
REQUIRE_HTTPS=True

# Monitoring
ENABLE_METRICS=True
LOG_LEVEL=INFO
```

### Generating Secrets

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# Generate random API key
python -c "import secrets; print('sk-' + secrets.token_hex(16))"
```

---

## Monitoring and Logging

### Health Checks

```bash
# Check application health
curl http://localhost:5000/health

# Expected response:
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "ai_provider": "openai",
  "ai_available": true,
  "active_sessions": 5
}
```

### Metrics

```bash
# Prometheus metrics
curl http://localhost:5000/metrics

# Application statistics
curl http://localhost:5000/api/stats
```

### Centralized Logging

```bash
# View application logs
tail -f logs/app.log

# View logs with jq (JSON formatting)
tail -f logs/app.log | jq

# Search logs for errors
grep ERROR logs/app.log

# Count errors
grep ERROR logs/app.log | wc -l
```

### Log Rotation

```bash
# Install logrotate configuration
sudo nano /etc/logrotate.d/voice-assistant

# Add:
/var/www/AI-Voice-Assistant-Web/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    missingok
    create 0640 www-data www-data
}
```

---

## Scaling and Load Balancing

### Horizontal Scaling

#### Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml voice-assistant

# Scale service
docker service scale voice-assistant_voice-assistant=5

# View services
docker service ls
```

#### Kubernetes Scaling

```bash
# Manual scaling
kubectl scale deployment ai-voice-assistant --replicas=10 -n voice-assistant

# Auto-scaling is handled by HPA
# Configured in k8s/ingress.yaml
```

### Vertical Scaling

```yaml
# Kubernetes resources (k8s/deployment.yaml)
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "2000m"
```

### Session Management

For multi-instance deployments, use Redis for session storage:

```python
# Install redis
pip install redis flask-session

# Configure in app.py
from flask_session import Session
import redis

app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url('redis://localhost:6379')
Session(app)
```

---

## Troubleshooting

### Common Issues

#### Port Already in Use

```bash
# Find process using port 5000
sudo lsof -i :5000

# Kill process
sudo kill -9 <PID>
```

#### Permission Denied

```bash
# Fix file permissions
sudo chown -R www-data:www-data /var/www/AI-Voice-Assistant-Web

# Fix directory permissions
sudo chmod -R 755 /var/www/AI-Voice-Assistant-Web
```

#### WebSocket Connection Failed

1. Check CORS settings in `.env`
2. Verify firewall allows WebSocket connections
3. Ensure Nginx is configured for WebSocket support
4. Check browser console for errors

#### AI Provider Errors

```bash
# Test API key
python << EOF
import openai
openai.api_key = "your_key"
response = openai.ChatCompletion.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "test"}]
)
print(response)
EOF
```

#### High Memory Usage

```bash
# Check memory usage
free -h

# Check application memory
ps aux | grep python

# Reduce MAX_CONVERSATION_HISTORY in .env
MAX_CONVERSATION_HISTORY=10
```

### Debug Mode

```bash
# Enable debug mode
FLASK_DEBUG=True
LOG_LEVEL=DEBUG

# View detailed logs
tail -f logs/app.log
```

### Performance Tuning

```bash
# Gunicorn with optimal settings
gunicorn --worker-class eventlet \
  -w 4 \
  --threads 2 \
  --bind 0.0.0.0:5000 \
  --timeout 120 \
  --max-requests 1000 \
  --max-requests-jitter 100 \
  app:app
```

---

## Security Checklist

- [ ] HTTPS enabled with valid SSL certificate
- [ ] API keys stored in environment variables
- [ ] SECRET_KEY generated and unique
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Security headers enabled
- [ ] Firewall configured
- [ ] Regular security updates applied
- [ ] Logs monitored for suspicious activity
- [ ] Backups configured

---

## Backup and Recovery

### Backup

```bash
# Backup application
tar -czf backup-$(date +%Y%m%d).tar.gz \
  /var/www/AI-Voice-Assistant-Web \
  --exclude=venv \
  --exclude=logs

# Backup environment
cp .env .env.backup
```

### Recovery

```bash
# Restore from backup
tar -xzf backup-YYYYMMDD.tar.gz -C /var/www/

# Restore environment
cp .env.backup .env

# Restart service
sudo systemctl restart voice-assistant
```

---

For more information, see the main [README.md](README.md) file.
