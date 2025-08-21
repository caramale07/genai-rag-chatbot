# RAG-based AI Chatbot Project Prompt

## Project Overview
Build a complete Retrieval-Augmented Generation (RAG) AI chatbot system with FastAPI backend, Streamlit frontend, containerized deployment, and AWS EC2 hosting with CI/CD pipeline.

## Project Structure Requirements

Create the following directory structure:
```
rag-chatbot/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── bedrock_service.py
│   │   │   ├── embedding_service.py
│   │   │   └── vector_store_service.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       └── chat.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── knowledge_base/
│       └── documents/
├── frontend/
│   ├── app.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── utils/
│       ├── __init__.py
│       └── api_client.py
├── assets/
│   ├── backend/
│   └── frontend/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Backend Requirements (FastAPI)

### 1. Main Application (backend/app/main.py)
- Create FastAPI application with CORS middleware
- Include chat router
- Add health check endpoint
- Configure logging

### 2. Models (backend/app/models.py)
- ChatRequest model with message and optional parameters
- ChatResponse model for streaming responses
- Document model for knowledge base entries

### 3. Bedrock Service (backend/app/services/bedrock_service.py)
- Initialize AWS Bedrock client using boto3
- Implement streaming chat completion using Claude or Llama models
- Handle authentication with AWS credentials from environment
- Error handling for API calls

### 4. Embedding Service (backend/app/services/embedding_service.py)
- Use Amazon Titan Embedding Model (amazon.titan-embed-text-v2:0)
- Generate embeddings for documents and queries
- Batch processing for multiple documents

### 5. Vector Store Service (backend/app/services/vector_store_service.py)
- Implement ChromaDB integration
- Methods for:
  - Adding documents to vector store
  - Similarity search for retrieval
  - Initialize and persist vector database

### 6. Chat Router (backend/app/routers/chat.py)
- POST endpoint `/chat` for regular chat
- POST endpoint `/chat/stream` for streaming responses
- Implement RAG pipeline:
  - Retrieve relevant documents using similarity search
  - Augment user query with retrieved context
  - Generate response using Bedrock LLM
- Return StreamingResponse for real-time responses

### 7. Backend Dockerfile
- Use Python 3.11 slim image
- Install dependencies
- Expose port 8000
- Use uvicorn to run the application

### 8. Backend Requirements
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
boto3==1.34.0
chromadb==0.4.18
pydantic==2.5.0
python-multipart==0.0.6
python-dotenv==1.0.0
```

## Frontend Requirements (Streamlit)

### 1. Main Application (frontend/app.py)
- Streamlit interface with chat UI
- Session state management for chat history
- Real-time streaming display of responses
- Input field for user messages
- Display chat history with user/bot message styling

### 2. API Client (frontend/utils/api_client.py)
- Functions to communicate with FastAPI backend
- Handle streaming responses
- Error handling and retry logic
- Environment-based backend URL configuration

### 3. Frontend Dockerfile
- Use Python 3.11 slim image
- Install dependencies
- Expose port 8501
- Run streamlit application

### 4. Frontend Requirements
```
streamlit==1.28.0
requests==2.31.0
python-dotenv==1.0.0
```

## Knowledge Base Implementation

### 1. Document Processing
- Create sample documents in `backend/knowledge_base/documents/`
- Include various formats (txt, md, pdf if needed)
- Implement document loader and text chunking

### 2. Vector Database Setup
- Initialize ChromaDB collection
- Process and embed documents on startup
- Persist vector database

## Containerization

### 1. Docker Compose (docker-compose.yml)
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - AWS_DEFAULT_REGION=${AWS_DEFAULT_REGION}
    volumes:
      - ./backend/knowledge_base:/app/knowledge_base
    networks:
      - rag-network

  frontend:
    build: ./frontend
    ports:
      - "8501:8501"
    environment:
      - BACKEND_URL=http://backend:8000
    depends_on:
      - backend
    networks:
      - rag-network

networks:
  rag-network:
    driver: bridge
```

## Environment Configuration

### 1. .env.example
```
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_DEFAULT_REGION=us-east-1
BACKEND_URL=http://localhost:8000
```

### 2. .gitignore
```
.env
__pycache__/
*.pyc
*.pyo
*.pyd
.venv/
venv/
.DS_Store
*.log
chromadb/
.streamlit/
```

## CI/CD Pipeline (.github/workflows/ci-cd.yml)

Create GitHub Actions workflow with:
- Code quality checks (ruff, black, isort)
- Docker image building
- Self-hosted runner deployment to EC2
- Environment variable handling
- Automatic deployment on main branch

## AWS EC2 Deployment Requirements

### 1. EC2 Setup Script
- Install Docker and Docker Compose
- Configure security groups (ports 8000, 8501, 22)
- Setup self-hosted GitHub Actions runner

### 2. Deployment Commands
```bash
# Clone repository
git clone <your-repo-url>
cd rag-chatbot

# Setup environment
cp .env.example .env
# Edit .env with your AWS credentials

# Deploy with Docker Compose
docker-compose up --build -d
```

## Documentation Requirements

### 1. README.md Sections
- Project description and architecture
- Local development setup
- Docker deployment instructions
- EC2 deployment guide
- API documentation
- Usage examples
- Troubleshooting guide
- Environment variables reference

### 2. Screenshots Required
- Backend API documentation (FastAPI docs)
- Backend logs showing successful startup
- Frontend Streamlit interface
- Chat conversation examples
- AWS EC2 instance running the application

## Technical Specifications

### 1. LLM Configuration
- Use Claude 3 Haiku or Llama 2 models via Bedrock
- Implement proper prompt engineering for RAG
- Handle streaming responses properly

### 2. RAG Pipeline
- Document chunking with overlap
- Semantic search with top-k retrieval
- Context window management
- Response quality optimization

### 3. Error Handling
- Comprehensive error handling throughout
- Graceful fallbacks for service failures
- User-friendly error messages

### 4. Performance Considerations
- Efficient vector similarity search
- Streaming response implementation
- Proper resource cleanup
- Connection pooling where applicable

## Security Requirements
- AWS credentials in environment variables only
- No hardcoded secrets in code
- Proper input validation and sanitization
- CORS configuration for frontend-backend communication

## Testing Requirements
- Unit tests for core services
- Integration tests for API endpoints
- Basic frontend functionality tests
- Docker container health checks

Create a production-ready RAG chatbot that demonstrates enterprise-level architecture, proper containerization, cloud deployment, and CI/CD practices. Ensure all code is well-documented, follows Python best practices.