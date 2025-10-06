# Deployment Guide

## Prerequisites

### System Requirements
- **Operating System**: Linux (Ubuntu 20.04+ recommended)
- **Memory**: Minimum 4GB RAM, 8GB recommended
- **Storage**: 20GB free space minimum
- **CPU**: 2+ cores recommended
- **Network**: Internet access for AI service calls

### Software Dependencies
- **Docker**: Version 20.10+
- **Docker Compose**: Version 2.0+
- **Python**: Version 3.11+ (for development)
- **Git**: For source code management

## Quick Start

### 1. Clone Repository
```bash
git clone <repository-url>
cd copbot
```

### 2. Configure Environment
```bash
cp env.example .env
# Edit .env with your configuration
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Verify Deployment
```bash
# Check service status
docker-compose ps

# Check application health
curl http://localhost/api/v1/health

# Access web interface
open http://localhost
```

## Configuration

### Environment Variables

#### Required Configuration
```bash
# Application Settings
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key

# Database
DATABASE_URL=postgresql://copbot:copbot123@postgres:5432/copbot_db

# AI Service
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4-turbo-preview
```

#### Data Source Configuration
```bash
# SharePoint
SHAREPOINT_URL=https://your-tenant.sharepoint.com
SHAREPOINT_USERNAME=your-username
SHAREPOINT_PASSWORD=your-password
SHAREPOINT_SITE_URL=https://your-tenant.sharepoint.com/sites/your-site

# SQL Server
SQL_SERVER_HOST=your-sql-server-host
SQL_SERVER_DATABASE=your-database
SQL_SERVER_USERNAME=your-username
SQL_SERVER_PASSWORD=your-password

# Local Folders
LOCAL_FOLDERS_PATH=/path/to/local/folders
```

### Database Setup

#### PostgreSQL Configuration
```sql
-- Create database
CREATE DATABASE copbot_db;

-- Create user
CREATE USER copbot WITH PASSWORD 'copbot123';
GRANT ALL PRIVILEGES ON DATABASE copbot_db TO copbot;
```

#### Initialize Database
```bash
# Run database migrations
docker-compose exec copbot python -c "
from app.core.database import init_database
import asyncio
asyncio.run(init_database())
"
```

## Production Deployment

### Docker Compose Production

#### Production Configuration
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  copbot:
    build: .
    environment:
      - DEBUG=False
      - LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
        reservations:
          memory: 1G
          cpus: '0.5'

  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_DB=copbot_db
      - POSTGRES_USER=copbot
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '0.25'
```

#### Start Production Services
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Kubernetes Deployment

#### Namespace
```yaml
# namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: copbot
```

#### ConfigMap
```yaml
# configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: copbot-config
  namespace: copbot
data:
  DEBUG: "False"
  LOG_LEVEL: "INFO"
  OPENAI_MODEL: "gpt-4-turbo-preview"
```

#### Secret
```yaml
# secret.yaml
apiVersion: v1
kind: Secret
metadata:
  name: copbot-secrets
  namespace: copbot
type: Opaque
data:
  SECRET_KEY: <base64-encoded-secret-key>
  JWT_SECRET_KEY: <base64-encoded-jwt-secret>
  OPENAI_API_KEY: <base64-encoded-openai-key>
  DATABASE_URL: <base64-encoded-database-url>
```

#### Deployment
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: copbot
  namespace: copbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: copbot
  template:
    metadata:
      labels:
        app: copbot
    spec:
      containers:
      - name: copbot
        image: copbot:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: copbot-config
        - secretRef:
            name: copbot-secrets
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /api/v1/health/live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health/ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

#### Service
```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: copbot-service
  namespace: copbot
spec:
  selector:
    app: copbot
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

#### Ingress
```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: copbot-ingress
  namespace: copbot
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - copbot.yourdomain.com
    secretName: copbot-tls
  rules:
  - host: copbot.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: copbot-service
            port:
              number: 80
```

### SSL/TLS Configuration

#### Let's Encrypt Certificate
```bash
# Install certbot
sudo apt-get install certbot

# Generate certificate
sudo certbot certonly --standalone -d copbot.yourdomain.com

# Copy certificates to application
sudo cp /etc/letsencrypt/live/copbot.yourdomain.com/fullchain.pem ./ssl/
sudo cp /etc/letsencrypt/live/copbot.yourdomain.com/privkey.pem ./ssl/
```

#### Nginx SSL Configuration
```nginx
server {
    listen 443 ssl http2;
    server_name copbot.yourdomain.com;

    ssl_certificate /etc/ssl/certs/fullchain.pem;
    ssl_certificate_key /etc/ssl/private/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=63072000" always;
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    
    location / {
        proxy_pass http://copbot_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Monitoring & Logging

### Application Monitoring

#### Health Checks
```bash
# Application health
curl http://localhost/api/v1/health

# Detailed health check
curl http://localhost/api/v1/health/detailed

# Kubernetes readiness
curl http://localhost/api/v1/health/ready

# Kubernetes liveness
curl http://localhost/api/v1/health/live
```

#### Log Monitoring
```bash
# View application logs
docker-compose logs -f copbot

# View specific service logs
docker-compose logs -f postgres
docker-compose logs -f redis

# View logs with timestamps
docker-compose logs -f --timestamps copbot
```

### Prometheus Monitoring

#### Prometheus Configuration
```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'copbot'
    static_configs:
      - targets: ['copbot:8000']
    metrics_path: '/metrics'
    scrape_interval: 30s
```

#### Grafana Dashboard
```json
{
  "dashboard": {
    "title": "Copilot AI Chatbot",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{endpoint}}"
          }
        ]
      },
      {
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      }
    ]
  }
}
```

## Backup & Recovery

### Database Backup
```bash
# Create backup
docker-compose exec postgres pg_dump -U copbot copbot_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore backup
docker-compose exec -T postgres psql -U copbot copbot_db < backup_20240101_120000.sql
```

### Application Data Backup
```bash
# Backup application data
tar -czf copbot_data_$(date +%Y%m%d_%H%M%S).tar.gz data/ logs/

# Restore application data
tar -xzf copbot_data_20240101_120000.tar.gz
```

### Automated Backup Script
```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
docker-compose exec postgres pg_dump -U copbot copbot_db > $BACKUP_DIR/db_$DATE.sql

# Application data backup
tar -czf $BACKUP_DIR/data_$DATE.tar.gz data/ logs/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

## Troubleshooting

### Common Issues

#### Application Won't Start
```bash
# Check logs
docker-compose logs copbot

# Check configuration
docker-compose config

# Restart services
docker-compose restart
```

#### Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U copbot

# Check database logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d
```

#### AI Service Issues
```bash
# Check OpenAI API key
echo $OPENAI_API_KEY

# Test API connectivity
curl -H "Authorization: Bearer $OPENAI_API_KEY" https://api.openai.com/v1/models

# Check application logs
docker-compose logs copbot | grep -i openai
```

### Performance Issues

#### High Memory Usage
```bash
# Check memory usage
docker stats

# Adjust memory limits
# Edit docker-compose.yml
deploy:
  resources:
    limits:
      memory: 4G
```

#### Slow Response Times
```bash
# Check database performance
docker-compose exec postgres psql -U copbot -d copbot_db -c "SELECT * FROM pg_stat_activity;"

# Check Redis performance
docker-compose exec redis redis-cli info memory

# Monitor application metrics
curl http://localhost/api/v1/health/detailed
```

### Security Issues

#### Authentication Problems
```bash
# Check JWT configuration
echo $JWT_SECRET_KEY

# Verify user permissions
docker-compose exec postgres psql -U copbot -d copbot_db -c "SELECT username, permissions FROM users;"
```

#### SSL/TLS Issues
```bash
# Check certificate validity
openssl x509 -in ssl/fullchain.pem -text -noout

# Test SSL connection
openssl s_client -connect copbot.yourdomain.com:443
```

## Scaling

### Horizontal Scaling

#### Load Balancer Configuration
```nginx
upstream copbot_backend {
    server copbot-1:8000;
    server copbot-2:8000;
    server copbot-3:8000;
}
```

#### Database Scaling
```yaml
# postgres-replica.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres-replica
spec:
  replicas: 2
  selector:
    matchLabels:
      app: postgres-replica
  template:
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: PGUSER
          value: copbot
        - name: PGPASSWORD
          value: copbot123
        - name: POSTGRES_DB
          value: copbot_db
```

### Vertical Scaling

#### Resource Optimization
```yaml
# Resource limits
resources:
  requests:
    memory: "2Gi"
    cpu: "1000m"
  limits:
    memory: "4Gi"
    cpu: "2000m"
```

#### Database Optimization
```sql
-- Increase shared_buffers
ALTER SYSTEM SET shared_buffers = '1GB';

-- Optimize work_mem
ALTER SYSTEM SET work_mem = '64MB';

-- Enable query optimization
ALTER SYSTEM SET random_page_cost = 1.1;
```

