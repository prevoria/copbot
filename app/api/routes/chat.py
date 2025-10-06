"""
Chat API routes
"""

import asyncio
import time
from typing import List, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
import structlog

from app.models.chat import ChatRequest, ChatResponse, Conversation, QueryLog
from app.services.ai_service import AIService
from app.services.data_service import DataService
from app.core.security import get_current_user
from app.core.database import get_db, get_redis
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

logger = structlog.get_logger()
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis_client: redis.Redis = Depends(get_redis)
):
    """Process chat query and return AI response"""
    try:
        start_time = time.time()
        
        # Get services from app state
        from main import app
        ai_service = app.state.ai_service
        data_service = app.state.data_service
        
        # Search across all data sources
        logger.info(f"Processing query: {request.message[:100]}...")
        search_results = await data_service.search_all_sources(
            request.message, 
            limit=request.max_sources
        )
        
        # Generate AI response
        response = await ai_service.process_query(request, search_results)
        
        # Log query for audit
        query_log = QueryLog(
            id=f"query_{int(time.time())}_{hash(request.message) % 10000}",
            user_id=request.user_id,
            query=request.message,
            response=response.message,
            sources_used=response.sources,
            processing_time=response.processing_time,
            timestamp=datetime.utcnow(),
            success=True
        )
        
        # Add to background tasks for async processing
        background_tasks.add_task(log_query_async, query_log, db)
        
        # Cache response for potential follow-up questions
        await cache_response(redis_client, request.conversation_id, response)
        
        logger.info(f"Query processed successfully in {response.processing_time:.2f}s")
        
        return response
        
    except Exception as e:
        logger.error(f"Chat processing failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.get("/conversations", response_model=List[Conversation])
async def get_conversations(
    user_id: str,
    limit: int = 20,
    offset: int = 0,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's conversation history"""
    try:
        # This would query the database for user conversations
        # For now, return empty list
        return []
        
    except Exception as e:
        logger.error(f"Failed to get conversations: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversations"
        )


@router.get("/conversations/{conversation_id}", response_model=Conversation)
async def get_conversation(
    conversation_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get specific conversation"""
    try:
        # This would query the database for specific conversation
        # For now, return a placeholder
        return Conversation(
            id=conversation_id,
            user_id=current_user["sub"],
            title="Sample Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            message_count=0
        )
        
    except Exception as e:
        logger.error(f"Failed to get conversation: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversation"
        )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a conversation"""
    try:
        # This would delete the conversation from database
        # For now, just return success
        return {"message": "Conversation deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete conversation: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete conversation"
        )


@router.get("/sources")
async def get_available_sources(
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Get available data sources"""
    try:
        sources = data_service.get_available_sources()
        return {"sources": sources}
        
    except Exception as e:
        logger.error(f"Failed to get sources: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve data sources"
        )


@router.get("/sources/{source_id}/status")
async def get_source_status(
    source_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Get status of a specific data source"""
    try:
        status = data_service.get_source_status(source_id)
        if not status:
            raise HTTPException(
                status_code=404,
                detail="Data source not found"
            )
        
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get source status: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve source status"
        )


async def log_query_async(query_log: QueryLog, db: AsyncSession):
    """Log query asynchronously"""
    try:
        # This would save the query log to database
        # For now, just log it
        logger.info(f"Query logged: {query_log.id}")
        
    except Exception as e:
        logger.error(f"Failed to log query: {e}")


async def cache_response(redis_client: redis.Redis, conversation_id: str, response: ChatResponse):
    """Cache response for potential follow-up questions"""
    try:
        if conversation_id:
            cache_key = f"conversation:{conversation_id}:latest"
            await redis_client.setex(
                cache_key,
                3600,  # 1 hour TTL
                response.json()
            )
            
    except Exception as e:
        logger.error(f"Failed to cache response: {e}")


def get_data_service() -> DataService:
    """Get data service from app state"""
    from main import app
    return app.state.data_service
