# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Docker and Docker Compose installed
- OpenAI API key
- Basic understanding of REST APIs

### Step 1: Clone and Configure

```bash
# Clone the repository
git clone <repository-url>
cd copbot

# Copy environment configuration
cp env.example .env

# Edit configuration
nano .env
```

### Step 2: Configure Your Data Sources

Edit `.env` file with your data source configurations:

```bash
# OpenAI Configuration (Required)
OPENAI_API_KEY=your-openai-api-key-here

# SharePoint (Optional)
SHAREPOINT_URL=https://your-tenant.sharepoint.com
SHAREPOINT_USERNAME=your-username
SHAREPOINT_PASSWORD=your-password
SHAREPOINT_SITE_URL=https://your-tenant.sharepoint.com/sites/your-site

# SQL Server (Optional)
SQL_SERVER_HOST=your-sql-server-host
SQL_SERVER_DATABASE=your-database
SQL_SERVER_USERNAME=your-username
SQL_SERVER_PASSWORD=your-password

# Local Folders (Optional)
LOCAL_FOLDERS_PATH=/path/to/your/documents
```

### Step 3: Start the Services

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 4: Access the Application

```bash
# Web Interface
open http://localhost

# API Documentation
open http://localhost/docs

# Health Check
curl http://localhost/api/v1/health
```

## 🎯 First Query

### Using the Web Interface

1. Open http://localhost in your browser
2. Type your question in the chat box
3. Press Enter or click Send
4. View the AI response with source references

### Using the API

```bash
# Send a test query
curl -X POST http://localhost/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer demo-token" \
  -d '{
    "message": "What documents do we have about project planning?",
    "user_id": "demo-user",
    "max_sources": 5
  }'
```

## 📊 Example Queries

### Structured Data Queries
```json
{
  "message": "What are our Q4 sales figures?",
  "user_id": "user123"
}
```

### Document Search Queries
```json
{
  "message": "Find all contracts expiring in the next 3 months",
  "user_id": "user123"
}
```

### Policy and Procedure Queries
```json
{
  "message": "What is our remote work policy?",
  "user_id": "user123"
}
```

## 🔧 Configuration Options

### Chat Settings
- **max_sources**: Maximum number of sources to return (1-20)
- **include_metadata**: Include source metadata in responses
- **conversation_id**: Link queries to conversation threads

### Data Source Settings
- **SharePoint**: Configure site URL, credentials, and document libraries
- **SQL Server**: Set up database connection and table access
- **Local Folders**: Specify folder paths for document indexing

## 🚨 Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose logs copbot

# Restart services
docker-compose restart
```

#### Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready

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
```

### Performance Issues

#### Slow Response Times
```bash
# Check system resources
docker stats

# Monitor application logs
docker-compose logs -f copbot | grep -i "processing"
```

#### High Memory Usage
```bash
# Check memory usage
docker stats

# Adjust memory limits in docker-compose.yml
```

## 📈 Next Steps

### Production Deployment
1. **Security**: Configure proper authentication and SSL
2. **Scaling**: Set up load balancing and horizontal scaling
3. **Monitoring**: Implement comprehensive monitoring and alerting
4. **Backup**: Configure automated backups and disaster recovery

### Advanced Configuration
1. **Custom Connectors**: Add support for additional data sources
2. **AI Models**: Configure different AI models for specific use cases
3. **Caching**: Optimize performance with advanced caching strategies
4. **Analytics**: Implement usage analytics and reporting

### Integration
1. **API Integration**: Integrate with existing business systems
2. **Webhook Support**: Set up real-time notifications
3. **Single Sign-On**: Configure SSO with your identity provider
4. **Custom UI**: Build custom interfaces for specific use cases

## 🆘 Support

### Documentation
- **Architecture**: See `docs/architecture.md`
- **Development**: See `docs/development.md`
- **Deployment**: See `docs/deployment.md`

### Community
- **GitHub Issues**: Report bugs and request features
- **Discussions**: Ask questions and share experiences
- **Contributing**: Contribute to the project

### Professional Support
- **Enterprise Support**: Available for enterprise deployments
- **Custom Development**: Tailored solutions for specific needs
- **Training**: Comprehensive training programs available

