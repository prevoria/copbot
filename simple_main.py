"""
Simplified Copilot-Integrated AI Chatbot for development
"""

import os
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
import uvicorn

# Simple models for development
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    user_id: str = "demo-user"
    max_sources: int = 5
    include_metadata: bool = True

class SourceReference(BaseModel):
    source_type: str
    source_id: str
    source_name: str
    source_url: Optional[str] = None
    relevance_score: float
    excerpt: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    message: str
    sources: List[SourceReference] = []
    confidence_score: float
    processing_time: float
    query_id: str
    metadata: Optional[Dict[str, Any]] = None

# Create FastAPI application
app = FastAPI(
    title="Copilot-Integrated AI Chatbot",
    description="AI-powered chatbot for querying multi-repository data",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sample data for demonstration
SAMPLE_DOCUMENTS = [
    {
        "id": "doc1",
        "title": "Q4 2023 Sales Report",
        "content": "Q4 2023 sales increased by 15% compared to Q3, reaching $2.3M. Top products were Product A (35%) and Product B (28%).",
        "source_type": "sql_server",
        "relevance_score": 0.95
    },
    {
        "id": "doc2", 
        "title": "Product Launch Strategy",
        "content": "New product launch scheduled for March 2024 targeting enterprise market with AI-powered features.",
        "source_type": "sharepoint",
        "relevance_score": 0.88
    },
    {
        "id": "doc3",
        "title": "Market Research 2024",
        "content": "Market research shows 12% annual growth in target market with increasing demand for AI solutions.",
        "source_type": "local_folder",
        "relevance_score": 0.91
    },
    {
        "id": "doc4",
        "title": "Remote Work Policy",
        "content": "Remote work policy allows up to 3 days per week with manager approval. Includes home office setup guidelines.",
        "source_type": "sharepoint",
        "relevance_score": 0.96
    }
]

@app.get("/")
async def root():
    """Root endpoint - serve the web interface"""
    return FileResponse("static/index.html")

@app.get("/api/v1/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "copilot-ai-chatbot"
    }

@app.get("/api/v1/sources")
async def get_sources():
    """Get available data sources"""
    return {
        "sources": [
            {
                "id": "sharepoint",
                "name": "SharePoint Documents",
                "source_type": "sharepoint",
                "is_active": True
            },
            {
                "id": "sql_server",
                "name": "SQL Server Database", 
                "source_type": "sql_server",
                "is_active": True
            },
            {
                "id": "local_folder",
                "name": "Local Documents",
                "source_type": "local_folder", 
                "is_active": True
            }
        ]
    }

@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chat query and return AI response"""
    import time
    start_time = time.time()
    
    # Enhanced keyword-based search for demonstration
    query_lower = request.message.lower()
    relevant_docs = []
    
    # Extract key terms from query
    query_terms = query_lower.split()
    
    # Check for specific quarter queries
    is_q1_query = "q1" in query_lower or "quarter 1" in query_lower
    is_q4_query = "q4" in query_lower or "quarter 4" in query_lower
    
    # Search through sample documents with better matching
    for doc in SAMPLE_DOCUMENTS:
        doc_content_lower = doc["content"].lower()
        doc_title_lower = doc["title"].lower()
        
        # For Q1 queries, only match if the document is specifically about Q1
        if is_q1_query:
            if not ("q1" in doc_content_lower or "q1" in doc_title_lower):
                continue
                
        # For Q4 queries, only match if the document is specifically about Q4
        if is_q4_query:
            if not ("q4" in doc_content_lower or "q4" in doc_title_lower):
                continue
        
        # Check for exact matches
        if any(term in doc_content_lower or term in doc_title_lower for term in query_terms):
            # Calculate relevance score based on number of matches
            matches = sum(1 for term in query_terms if term in doc_content_lower or term in doc_title_lower)
            relevance_score = min(matches / len(query_terms), 1.0)
            
            # Create a copy with calculated relevance
            doc_copy = doc.copy()
            doc_copy["relevance_score"] = relevance_score
            relevant_docs.append(doc_copy)
    
    # Sort by relevance
    relevant_docs.sort(key=lambda x: x["relevance_score"], reverse=True)
    relevant_docs = relevant_docs[:request.max_sources]
    
    # Generate response based on found documents
    if relevant_docs:
        response_message = f"Based on the available data, I found {len(relevant_docs)} relevant sources:\n\n"
        
        for i, doc in enumerate(relevant_docs, 1):
            response_message += f"{i}. {doc['title']}: {doc['content'][:100]}...\n\n"
        
        # Add contextual response based on query
        if "sales" in query_lower or "revenue" in query_lower:
            if "q4" in query_lower or "quarter 4" in query_lower:
                response_message += "The Q4 2023 sales data shows strong growth with a 15% increase."
            elif "q1" in query_lower or "quarter 1" in query_lower:
                response_message += "I don't have Q1 sales data available in the current dataset. The most recent sales information I have is from Q4 2023."
            else:
                response_message += "The sales data shows strong growth in Q4 2023 with a 15% increase."
        elif "product" in query_lower or "launch" in query_lower:
            response_message += "The product launch is scheduled for March 2024 with enterprise focus."
        elif "market" in query_lower or "research" in query_lower:
            response_message += "Market research indicates 12% annual growth in our target market."
        elif "remote" in query_lower or "work" in query_lower:
            response_message += "The remote work policy allows up to 3 days per week with manager approval."
    else:
        # Provide natural response when no data matches
        if "q1" in query_lower or "quarter 1" in query_lower:
            response_message = "I don't have Q1 sales data available in the current dataset. The most recent sales information I have is from Q4 2023, which showed a 15% increase compared to Q3. Would you like me to provide details about the Q4 data instead?"
        elif "sales" in query_lower or "revenue" in query_lower:
            response_message = "I don't have specific sales data matching your query in the available sources. The most recent sales information I have is from Q4 2023. Would you like me to provide details about that data instead?"
        else:
            response_message = "I couldn't find specific information about that topic in the available data sources. Please try rephrasing your question or ask about sales, products, market research, or company policies."
    
    # Create source references
    sources = []
    for doc in relevant_docs:
        source = SourceReference(
            source_type=doc["source_type"],
            source_id=doc["id"],
            source_name=doc["title"],
            relevance_score=doc["relevance_score"],
            excerpt=doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
            metadata={"content": doc["content"]}
        )
        sources.append(source)
    
    processing_time = time.time() - start_time
    query_id = f"query_{int(time.time())}_{hash(request.message) % 10000}"
    
    return ChatResponse(
        message=response_message,
        sources=sources,
        confidence_score=0.85 if relevant_docs else 0.3,
        processing_time=processing_time,
        query_id=query_id,
        metadata={
            "model": "demo-model",
            "search_results_count": len(relevant_docs),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.get("/api/v1/health/detailed")
async def detailed_health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "database": {
                "status": "healthy",
                "response_time": "< 1ms"
            },
            "ai_service": {
                "status": "healthy",
                "model": "Demo Model"
            },
            "data_sources": {
                "status": "healthy",
                "sources": {
                    "sharepoint": True,
                    "sql_server": True,
                    "local_folder": True
                }
            }
        }
    }

if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    os.makedirs("data/chroma", exist_ok=True)
    
    print("Starting Copilot-Integrated AI Chatbot...")
    print("Web Interface: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/api/v1/health")
    print("\nThis is a simplified demo version. For full functionality, configure your OpenAI API key and data sources.")
    
    uvicorn.run(
        "simple_main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
