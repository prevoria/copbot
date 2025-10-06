# Copilot-Integrated Agentic AI Chatbot

A comprehensive AI-powered chatbot system that enables end-users to query structured and unstructured data from multiple repositories (SharePoint, DMS, local folders, SQL Server) with full traceability and audit logging.

## 🚀 Features

- **Multi-Repository Data Access**: Query data from SharePoint, Document Management Systems, local folders, and SQL Server
- **AI-Powered Responses**: Contextual, concise answers using advanced language models
- **Full Traceability**: Complete source references for all responses
- **Audit Logging**: Comprehensive logging for compliance and security
- **High Performance**: <5s response time with scalable architecture
- **Security**: Role-based access control and data encryption
- **Modern UI**: CoPilot-style interface with sidebar layout

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Client    │────│   FastAPI        │────│   AI Engine     │
│   (CoPilot UI)  │    │   Gateway        │    │   (OpenAI)      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                    ┌───────────┼───────────┐
                    │           │           │
            ┌───────▼───┐ ┌─────▼─────┐ ┌──▼────────┐
            │SharePoint │ │    DMS    │ │SQL Server │
            │Connector  │ │ Connector │ │ Connector │
            └───────────┘ └───────────┘ └───────────┘
```

## 🚀 Quick Start

### Development Setup

1. **Clone Repository**
   ```bash
   git clone https://github.com/prevoria/copbot.git
   cd copbot
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements-dev.txt
   ```

4. **Run the Application**
   ```bash
   python simple_main.py
   ```

5. **Access the Application**
   - Web Interface: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Production Setup

1. **Configure Environment**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

2. **Run with Docker**
   ```bash
   docker-compose up -d
   ```

## 📊 Demo Data

The application comes with sample data for testing:
- Q4 2023 Sales Report
- Product Launch Strategy
- Market Research 2024
- Remote Work Policy

## 🔧 Configuration

### Environment Variables

```bash
# Required
OPENAI_API_KEY=your-openai-api-key
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret

# Optional - Data Sources
SHAREPOINT_URL=https://your-tenant.sharepoint.com
SQL_SERVER_HOST=your-sql-server
LOCAL_FOLDERS_PATH=/path/to/documents
```

## 📚 Documentation

- [Architecture Guide](docs/architecture.md)
- [Development Guide](docs/development.md)
- [Deployment Guide](docs/deployment.md)
- [Quick Start](examples/quick_start.md)

## 🛠️ Development

### Project Structure

```
copbot/
├── app/                    # Main application code
│   ├── api/routes/        # API endpoints
│   ├── connectors/        # Data source connectors
│   ├── core/             # Core functionality
│   ├── models/           # Data models
│   └── services/         # Business logic
├── static/               # Web interface
├── docs/                 # Documentation
├── examples/             # Usage examples
└── main.py              # Application entry point
```

### API Endpoints

- `POST /api/v1/chat` - Process chat queries
- `GET /api/v1/health` - Health check
- `GET /api/v1/sources` - Available data sources

## 🚀 Deployment

### Docker Deployment

```bash
docker-compose up -d
```

### Kubernetes Deployment

```bash
kubectl apply -f k8s/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: See `docs/` directory
- **Issues**: GitHub Issues
- **Email**: support@prevoria.com

## 🌐 Integration with Prevoria.com

This chatbot is designed to integrate seamlessly with Prevoria.com as an additional product offering. It provides:

- Enterprise-grade AI chat capabilities
- Multi-repository data access
- Full audit logging and compliance
- Scalable architecture for enterprise deployment

For integration support, contact: integration@prevoria.com

