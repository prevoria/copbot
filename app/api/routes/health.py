"""
Health check API routes
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
import structlog
from datetime import datetime

from app.services.data_service import DataService
from app.services.ai_service import AIService
from app.core.database import get_db, get_redis
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

logger = structlog.get_logger()
router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "copilot-ai-chatbot"
    }


@router.get("/health/detailed")
async def detailed_health_check(
    db: AsyncSession = Depends(get_db),
    redis_client: redis.Redis = Depends(get_redis)
):
    """Detailed health check including all services"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {}
    }
    
    # Check database
    try:
        await db.execute("SELECT 1")
        health_status["services"]["database"] = {
            "status": "healthy",
            "response_time": "< 1ms"
        }
    except Exception as e:
        health_status["services"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Check Redis
    try:
        await redis_client.ping()
        health_status["services"]["redis"] = {
            "status": "healthy",
            "response_time": "< 1ms"
        }
    except Exception as e:
        health_status["services"]["redis"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Check AI service
    try:
        from main import app
        ai_service = app.state.ai_service
        if ai_service:
            health_status["services"]["ai_service"] = {
                "status": "healthy",
                "model": "OpenAI GPT-4"
            }
        else:
            health_status["services"]["ai_service"] = {
                "status": "unhealthy",
                "error": "AI service not initialized"
            }
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["services"]["ai_service"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Check data sources
    try:
        from main import app
        data_service = app.state.data_service
        if data_service:
            source_health = await data_service.health_check_all_sources()
            health_status["services"]["data_sources"] = {
                "status": "healthy" if all(source_health.values()) else "degraded",
                "sources": source_health
            }
        else:
            health_status["services"]["data_sources"] = {
                "status": "unhealthy",
                "error": "Data service not initialized"
            }
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["services"]["data_sources"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    return health_status


@router.get("/health/ready")
async def readiness_check():
    """Readiness check for Kubernetes"""
    try:
        # Check if all critical services are ready
        from main import app
        ai_service = app.state.ai_service
        data_service = app.state.data_service
        
        if not ai_service or not data_service:
            return JSONResponse(
                status_code=503,
                content={"status": "not ready", "reason": "Services not initialized"}
            )
        
        return {"status": "ready"}
        
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={"status": "not ready", "reason": str(e)}
        )


@router.get("/health/live")
async def liveness_check():
    """Liveness check for Kubernetes"""
    return {"status": "alive", "timestamp": datetime.utcnow().isoformat()}
