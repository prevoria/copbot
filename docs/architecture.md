# Copilot-Integrated AI Chatbot Architecture

## Overview

The Copilot-Integrated AI Chatbot is a comprehensive system designed to enable end-users to query structured and unstructured data from multiple repositories with full traceability and audit logging. The system provides contextual, concise answers with source references and maintains <5s response time.

## System Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Client    │────│   Nginx Proxy    │────│   FastAPI       │
│   (React/Vue)   │    │   (Load Balancer)│    │   Application   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                    ┌───────────┼───────────┐
                    │           │           │
            ┌───────▼───┐ ┌─────▼─────┐ ┌──▼────────┐
            │PostgreSQL │ │   Redis   │ │   AI      │
            │Database   │ │   Cache   │ │  Service  │
            └───────────┘ └───────────┘ └───────────┘
                                │
                    ┌───────────┼───────────┐
                    │           │           │
            ┌───────▼───┐ ┌─────▼─────┐ ┌──▼────────┐
            │SharePoint │ │SQL Server │ │Local Files│
            │Connector  │ │ Connector │ │ Connector │
            └───────────┘ └───────────┘ └───────────┘
```

### Core Components

#### 1. API Gateway (FastAPI)
- **Purpose**: Main application server handling HTTP requests
- **Features**:
  - RESTful API endpoints
  - Authentication and authorization
  - Request validation and rate limiting
  - Response formatting and error handling

#### 2. Data Connectors
- **SharePoint Connector**: Access SharePoint document libraries
- **SQL Server Connector**: Query relational databases
- **Local Folder Connector**: Index local file systems
- **DMS Connector**: Interface with document management systems

#### 3. AI Service
- **OpenAI Integration**: GPT-4 for natural language processing
- **Vector Search**: Semantic search using embeddings
- **Response Generation**: Context-aware answer generation
- **Source Attribution**: Automatic source reference generation

#### 4. Data Layer
- **PostgreSQL**: Primary database for metadata and logs
- **Redis**: Caching layer for performance optimization
- **ChromaDB**: Vector database for semantic search

#### 5. Web Interface
- **Modern UI**: Responsive design with Tailwind CSS
- **Real-time Chat**: Interactive conversation interface
- **Source Visualization**: Display of source references
- **Settings Management**: User preferences and configuration

## Data Flow

### Query Processing Flow

1. **User Input**: User submits query through web interface
2. **Authentication**: Verify user credentials and permissions
3. **Query Analysis**: Parse and understand user intent
4. **Multi-Source Search**: Search across all configured data sources
5. **Result Aggregation**: Combine and rank search results
6. **AI Processing**: Generate contextual response using GPT-4
7. **Source Attribution**: Create source references for traceability
8. **Response Delivery**: Return formatted response to user
9. **Audit Logging**: Log query and response for compliance

### Data Indexing Flow

1. **Source Discovery**: Identify available documents/records
2. **Content Extraction**: Extract text content from documents
3. **Chunking**: Split content into manageable chunks
4. **Embedding Generation**: Create vector embeddings for semantic search
5. **Vector Storage**: Store embeddings in ChromaDB
6. **Metadata Storage**: Store document metadata in PostgreSQL
7. **Index Update**: Update search indexes

## Security Architecture

### Authentication & Authorization
- **JWT Tokens**: Secure token-based authentication
- **Role-Based Access**: Granular permission system
- **API Key Management**: Secure API key storage
- **Session Management**: Secure session handling

### Data Security
- **Encryption at Rest**: Database encryption
- **Encryption in Transit**: HTTPS/TLS for all communications
- **Access Controls**: Source-level access restrictions
- **Audit Logging**: Comprehensive activity logging

### Network Security
- **Firewall Rules**: Restricted network access
- **Rate Limiting**: API rate limiting and DDoS protection
- **Input Validation**: SQL injection and XSS prevention
- **CORS Configuration**: Cross-origin request security

## Performance Optimization

### Caching Strategy
- **Redis Caching**: Response caching for frequently asked questions
- **Database Query Caching**: Optimized database queries
- **Static Asset Caching**: CDN for static resources
- **Session Caching**: User session optimization

### Scalability Features
- **Horizontal Scaling**: Multi-instance deployment
- **Load Balancing**: Nginx load balancer
- **Database Connection Pooling**: Efficient database connections
- **Async Processing**: Non-blocking I/O operations

### Performance Targets
- **Response Time**: <5 seconds for typical queries
- **Throughput**: 100+ concurrent users
- **Availability**: 99.9% uptime
- **Search Latency**: <2 seconds for vector search

## Deployment Architecture

### Containerization
- **Docker**: Application containerization
- **Docker Compose**: Multi-service orchestration
- **Health Checks**: Container health monitoring
- **Resource Limits**: Memory and CPU constraints

### Infrastructure
- **Load Balancer**: Nginx reverse proxy
- **Database Cluster**: PostgreSQL with replication
- **Cache Cluster**: Redis with persistence
- **File Storage**: Persistent volume mounts

### Monitoring & Logging
- **Application Logs**: Structured logging with structlog
- **Health Endpoints**: Kubernetes-ready health checks
- **Metrics Collection**: Performance and usage metrics
- **Error Tracking**: Comprehensive error logging

## Data Models

### Core Entities

#### User
- User authentication and authorization
- Permission management
- Activity tracking

#### Conversation
- Chat session management
- Message history
- Context preservation

#### Document
- Source document metadata
- Content indexing
- Vector embeddings

#### Query Log
- Audit trail for all queries
- Performance metrics
- Source attribution

### Relationships
- Users have many Conversations
- Conversations have many Messages
- Documents belong to Data Sources
- Query Logs reference Users and Sources

## API Design

### RESTful Endpoints
- **Chat API**: `/api/v1/chat` - Process user queries
- **Health API**: `/api/v1/health` - System health checks
- **Admin API**: `/api/v1/admin/*` - Administrative functions
- **Sources API**: `/api/v1/sources` - Data source management

### Response Format
```json
{
  "message": "AI-generated response",
  "sources": [
    {
      "source_type": "sharepoint",
      "source_id": "doc-123",
      "source_name": "Document Title",
      "relevance_score": 0.95,
      "excerpt": "Relevant content excerpt"
    }
  ],
  "confidence_score": 0.87,
  "processing_time": 2.3,
  "query_id": "query_1234567890_1234"
}
```

## Configuration Management

### Environment Variables
- **Database Configuration**: Connection strings and credentials
- **AI Service Settings**: OpenAI API keys and model selection
- **Data Source Configs**: Connection parameters for each source
- **Security Settings**: JWT secrets and encryption keys

### Feature Flags
- **Source Enablement**: Toggle data sources on/off
- **AI Model Selection**: Switch between different AI models
- **Caching Controls**: Enable/disable caching features
- **Rate Limiting**: Adjust rate limiting parameters

## Monitoring & Observability

### Health Checks
- **Liveness Probe**: Application is running
- **Readiness Probe**: Application is ready to serve requests
- **Dependency Checks**: Database and external service health

### Metrics
- **Response Times**: API endpoint performance
- **Error Rates**: Application error tracking
- **Resource Usage**: CPU, memory, and disk utilization
- **User Activity**: Query patterns and usage statistics

### Alerting
- **Performance Thresholds**: Response time alerts
- **Error Rate Alerts**: High error rate notifications
- **Resource Alerts**: High resource usage warnings
- **Security Alerts**: Suspicious activity detection

