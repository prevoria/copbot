# Development Guide

## Development Environment Setup

### Prerequisites
- **Python**: 3.11+
- **Node.js**: 18+ (for frontend development)
- **Docker**: 20.10+
- **Git**: Latest version
- **IDE**: VS Code, PyCharm, or similar

### Local Development Setup

#### 1. Clone Repository
```bash
git clone <repository-url>
cd copbot
```

#### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Configure Environment
```bash
cp env.example .env
# Edit .env with your development configuration
```

#### 5. Start Development Services
```bash
# Start database and Redis
docker-compose up -d postgres redis

# Run database migrations
python -c "
from app.core.database import init_database
import asyncio
asyncio.run(init_database())
"
```

#### 6. Start Development Server
```bash
python main.py
```

## Project Structure

```
copbot/
├── app/                    # Main application code
│   ├── api/               # API routes
│   │   └── routes/        # Route modules
│   ├── connectors/        # Data source connectors
│   ├── core/              # Core functionality
│   ├── models/            # Data models
│   └── services/          # Business logic services
├── static/                # Static web assets
├── docs/                  # Documentation
├── tests/                 # Test files
├── data/                  # Application data
├── logs/                  # Log files
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── Dockerfile           # Container configuration
├── docker-compose.yml   # Service orchestration
└── README.md           # Project documentation
```

## Development Workflow

### Code Organization

#### API Routes
- **Location**: `app/api/routes/`
- **Pattern**: One file per resource (chat.py, health.py, admin.py)
- **Structure**: FastAPI router with dependency injection

#### Data Connectors
- **Location**: `app/connectors/`
- **Pattern**: One connector per data source
- **Interface**: Inherit from `BaseConnector`

#### Services
- **Location**: `app/services/`
- **Pattern**: Business logic separation
- **Dependencies**: Minimal coupling between services

#### Models
- **Location**: `app/models/`
- **Pattern**: Pydantic models for data validation
- **Structure**: Separate files for different domains

### Coding Standards

#### Python Code Style
```python
# Use type hints
def process_query(self, request: ChatRequest) -> ChatResponse:
    """Process user query and return AI response."""
    pass

# Use async/await for I/O operations
async def search_documents(self, query: str) -> List[Document]:
    """Search documents across all sources."""
    pass

# Use structured logging
logger = structlog.get_logger()
logger.info("Processing query", query_id=query_id, user_id=user_id)
```

#### API Design
```python
# Use dependency injection
@router.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Process chat query."""
    pass

# Use proper HTTP status codes
raise HTTPException(status_code=404, detail="Resource not found")

# Use response models
@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Process chat query."""
    pass
```

### Testing

#### Unit Tests
```python
# tests/test_ai_service.py
import pytest
from app.services.ai_service import AIService

@pytest.fixture
def ai_service():
    return AIService()

@pytest.mark.asyncio
async def test_process_query(ai_service):
    """Test query processing."""
    request = ChatRequest(message="Test query", user_id="test-user")
    response = await ai_service.process_query(request, [])
    assert response.message is not None
    assert response.confidence_score >= 0.0
```

#### Integration Tests
```python
# tests/test_api.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_chat_endpoint():
    """Test chat API endpoint."""
    response = client.post("/api/v1/chat", json={
        "message": "Test query",
        "user_id": "test-user"
    })
    assert response.status_code == 200
    assert "message" in response.json()
```

#### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_ai_service.py

# Run with verbose output
pytest -v
```

### Database Development

#### Database Migrations
```python
# Create migration
alembic revision --autogenerate -m "Add user permissions"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

#### Database Seeding
```python
# scripts/seed_data.py
from app.core.database import get_db
from app.models.user import User

async def seed_users():
    """Seed database with initial users."""
    db = next(get_db())
    
    admin_user = User(
        username="admin",
        email="admin@example.com",
        permissions=["admin", "read", "write"]
    )
    
    db.add(admin_user)
    db.commit()
```

### Frontend Development

#### Web Interface
- **Location**: `static/index.html`
- **Framework**: Vanilla JavaScript with Tailwind CSS
- **Features**: Real-time chat, source visualization, settings

#### Development Server
```bash
# Serve static files
python -m http.server 8001 --directory static

# Or use live reload
npx live-server static
```

#### Frontend Testing
```javascript
// tests/frontend/chat.test.js
describe('Chat Interface', () => {
    test('should send message', () => {
        const chatBot = new ChatBot();
        const message = 'Test message';
        
        chatBot.sendMessage(message);
        expect(chatBot.messages).toContain(message);
    });
});
```

### Debugging

#### Application Debugging
```python
# Enable debug mode
DEBUG=True

# Use debugger
import pdb; pdb.set_trace()

# Use logging
logger.debug("Debug information", variable=value)
```

#### Database Debugging
```python
# Enable SQL logging
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

# Use database inspector
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
```

#### API Debugging
```bash
# Use curl for API testing
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Test query", "user_id": "test-user"}'

# Use HTTPie for better formatting
http POST localhost:8000/api/v1/chat message="Test query" user_id="test-user"
```

### Performance Optimization

#### Database Optimization
```python
# Use connection pooling
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)

# Use database indexes
CREATE INDEX idx_documents_title ON documents(title);
CREATE INDEX idx_documents_content ON documents(content);
```

#### Caching Optimization
```python
# Use Redis caching
import redis
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Cache expensive operations
@cache(ttl=3600)
async def search_documents(query: str):
    """Search documents with caching."""
    pass
```

#### Async Optimization
```python
# Use asyncio.gather for parallel operations
async def search_all_sources(query: str):
    """Search all sources in parallel."""
    tasks = [
        connector.search(query) 
        for connector in self.connectors.values()
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

### Security Development

#### Authentication
```python
# JWT token validation
def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

#### Input Validation
```python
# Use Pydantic for validation
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    user_id: str = Field(..., regex=r'^[a-zA-Z0-9_-]+$')
    max_sources: int = Field(default=5, ge=1, le=20)
```

#### SQL Injection Prevention
```python
# Use parameterized queries
cursor.execute("SELECT * FROM documents WHERE title = %s", (title,))

# Use SQLAlchemy ORM
session.query(Document).filter(Document.title == title).all()
```

### Documentation

#### Code Documentation
```python
def process_query(self, request: ChatRequest) -> ChatResponse:
    """
    Process user query and generate AI response.
    
    Args:
        request: Chat request containing user message and context
        
    Returns:
        Chat response with AI-generated message and source references
        
    Raises:
        ValueError: If request is invalid
        AIServiceError: If AI processing fails
    """
    pass
```

#### API Documentation
```python
@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Process chat query and return AI response.
    
    This endpoint processes user queries across all configured data sources
    and returns contextual AI-generated responses with source attribution.
    
    - **message**: User's question or query
    - **conversation_id**: Optional conversation ID for context
    - **user_id**: User identifier for audit logging
    - **max_sources**: Maximum number of sources to return (1-20)
    - **include_metadata**: Whether to include source metadata
    
    Returns:
        - **message**: AI-generated response
        - **sources**: List of source references
        - **confidence_score**: Response confidence (0.0-1.0)
        - **processing_time**: Time taken to process query
        - **query_id**: Unique identifier for the query
    """
    pass
```

### Deployment Development

#### Local Docker Development
```bash
# Build development image
docker build -t copbot:dev .

# Run with development configuration
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

#### Development Configuration
```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  copbot:
    build: .
    environment:
      - DEBUG=True
      - LOG_LEVEL=DEBUG
    volumes:
      - .:/app
    command: python main.py
```

### Monitoring Development

#### Health Checks
```python
@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check for development."""
    return {
        "status": "healthy",
        "services": {
            "database": await check_database_health(),
            "redis": await check_redis_health(),
            "ai_service": await check_ai_service_health()
        }
    }
```

#### Metrics Collection
```python
# Use Prometheus metrics
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests')
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

@REQUEST_COUNT.inc()
@REQUEST_DURATION.time()
async def process_request():
    """Process request with metrics."""
    pass
```

### Troubleshooting Development

#### Common Issues

#### Import Errors
```bash
# Check Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Install in development mode
pip install -e .
```

#### Database Connection Issues
```bash
# Check database status
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

#### AI Service Issues
```bash
# Check OpenAI API key
echo $OPENAI_API_KEY

# Test API connectivity
curl -H "Authorization: Bearer $OPENAI_API_KEY" https://api.openai.com/v1/models
```

#### Performance Issues
```bash
# Profile application
python -m cProfile main.py

# Monitor memory usage
python -m memory_profiler main.py

# Check database queries
# Enable SQL logging in development
```

### Contributing

#### Code Review Process
1. **Create Feature Branch**: `git checkout -b feature/new-feature`
2. **Write Tests**: Add tests for new functionality
3. **Update Documentation**: Update relevant documentation
4. **Submit Pull Request**: Create PR with description
5. **Code Review**: Address review feedback
6. **Merge**: Merge after approval

#### Commit Standards
```bash
# Use conventional commits
git commit -m "feat: add new data connector"
git commit -m "fix: resolve authentication issue"
git commit -m "docs: update API documentation"
```

#### Pull Request Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

