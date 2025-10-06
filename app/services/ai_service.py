"""
AI service for processing queries and generating responses
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import openai
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.llms import OpenAI
import structlog

from app.core.config import settings
from app.models.chat import ChatRequest, ChatResponse, SourceReference
from app.models.data import SearchResult

logger = structlog.get_logger()


class AIService:
    """AI service for query processing and response generation"""
    
    def __init__(self):
        self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.OPENAI_API_KEY,
            model=settings.EMBEDDING_MODEL
        )
        self.vectorstore = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.qa_chain = None
    
    async def initialize(self):
        """Initialize AI service components"""
        try:
            # Initialize vector store
            self.vectorstore = Chroma(
                persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
                embedding_function=self.embeddings
            )
            
            # Initialize QA chain
            llm = OpenAI(
                openai_api_key=settings.OPENAI_API_KEY,
                model_name=settings.OPENAI_MODEL,
                temperature=0.1
            )
            
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=self.vectorstore.as_retriever(
                    search_kwargs={"k": settings.VECTOR_SEARCH_LIMIT}
                ),
                return_source_documents=True
            )
            
            logger.info("AI service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI service: {e}")
            raise
    
    async def process_query(self, request: ChatRequest, search_results: List[SearchResult]) -> ChatResponse:
        """Process user query and generate response"""
        start_time = time.time()
        
        try:
            # Generate response using OpenAI
            response = await self._generate_response(request.message, search_results)
            
            # Create source references
            sources = await self._create_source_references(search_results)
            
            # Calculate confidence score
            confidence_score = await self._calculate_confidence_score(response, search_results)
            
            # Generate query ID
            query_id = f"query_{int(time.time())}_{hash(request.message) % 10000}"
            
            processing_time = time.time() - start_time
            
            return ChatResponse(
                message=response,
                sources=sources,
                confidence_score=confidence_score,
                processing_time=processing_time,
                query_id=query_id,
                metadata={
                    "model": settings.OPENAI_MODEL,
                    "search_results_count": len(search_results),
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to process query: {e}")
            raise
    
    async def _generate_response(self, query: str, search_results: List[SearchResult]) -> str:
        """Generate AI response using OpenAI"""
        try:
            # Prepare context from search results
            context = self._prepare_context(search_results)
            
            # Create system prompt
            system_prompt = """You are an AI assistant that helps users find information from various data sources. 
            You have access to search results from SharePoint, SQL Server, DMS, and local folders.
            
            Guidelines:
            1. Provide accurate, concise answers based on the search results
            2. Always cite your sources when providing information
            3. If you cannot find relevant information, say so clearly
            4. Be helpful and professional in your responses
            5. If the query is ambiguous, ask for clarification
            
            Search Results Context:
            {context}
            """
            
            # Create user message
            user_message = f"Query: {query}\n\nPlease provide a comprehensive answer based on the search results above."
            
            # Call OpenAI API
            response = await self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt.format(context=context)},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=1000,
                temperature=0.1
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            return "I apologize, but I encountered an error while processing your query. Please try again."
    
    def _prepare_context(self, search_results: List[SearchResult]) -> str:
        """Prepare context from search results"""
        context_parts = []
        
        for i, result in enumerate(search_results, 1):
            context_part = f"""
Source {i}:
- Title: {result.title}
- Source: {result.source_type.value} ({result.source_id})
- Content: {result.content[:500]}{'...' if len(result.content) > 500 else ''}
- Relevance Score: {result.relevance_score:.2f}
"""
            if result.file_path:
                context_part += f"- File Path: {result.file_path}\n"
            if result.table_name:
                context_part += f"- Table: {result.table_name}\n"
            
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    async def _create_source_references(self, search_results: List[SearchResult]) -> List[SourceReference]:
        """Create source references from search results"""
        sources = []
        
        for result in search_results:
            source = SourceReference(
                source_type=result.source_type.value,
                source_id=result.id,
                source_name=result.title,
                source_url=result.file_url,
                relevance_score=result.relevance_score,
                excerpt=result.content[:200] + "..." if len(result.content) > 200 else result.content,
                metadata={
                    "file_path": result.file_path,
                    "table_name": result.table_name,
                    "record_id": result.record_id,
                    "created_at": result.created_at.isoformat(),
                    "modified_at": result.modified_at.isoformat()
                }
            )
            sources.append(source)
        
        return sources
    
    async def _calculate_confidence_score(self, response: str, search_results: List[SearchResult]) -> float:
        """Calculate confidence score for the response"""
        if not search_results:
            return 0.0
        
        # Base confidence on number and quality of search results
        avg_relevance = sum(r.relevance_score for r in search_results) / len(search_results)
        result_count_factor = min(len(search_results) / 5.0, 1.0)  # Cap at 1.0
        
        # Combine factors
        confidence = (avg_relevance * 0.7) + (result_count_factor * 0.3)
        
        return min(confidence, 1.0)
    
    async def add_documents_to_vectorstore(self, documents: List[Dict[str, Any]]):
        """Add documents to vector store for semantic search"""
        try:
            if not self.vectorstore:
                await self.initialize()
            
            # Prepare documents for vector store
            texts = []
            metadatas = []
            
            for doc in documents:
                # Split document into chunks
                chunks = self.text_splitter.split_text(doc["content"])
                
                for chunk in chunks:
                    texts.append(chunk)
                    metadatas.append({
                        "source_id": doc["id"],
                        "title": doc["title"],
                        "source_type": doc["source_type"],
                        "created_at": doc["created_at"],
                        "modified_at": doc["modified_at"]
                    })
            
            # Add to vector store
            self.vectorstore.add_texts(texts, metadatas)
            
            logger.info(f"Added {len(texts)} document chunks to vector store")
            
        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {e}")
            raise
    
    async def semantic_search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Perform semantic search using vector store"""
        try:
            if not self.vectorstore:
                await self.initialize()
            
            # Perform similarity search
            results = self.vectorstore.similarity_search_with_score(query, k=limit)
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "similarity_score": 1 - score  # Convert distance to similarity
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []

