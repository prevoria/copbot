"""
Admin API routes
"""

from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
import structlog
from datetime import datetime

from app.services.data_service import DataService
from app.services.ai_service import AIService
from app.core.security import get_current_user, require_permission
from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

logger = structlog.get_logger()
router = APIRouter()


@router.post("/admin/index-all-sources")
async def index_all_sources(
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Index all data sources (admin only)"""
    try:
        # Check admin permission
        if not check_permissions(current_user, "admin"):
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )
        
        # Start indexing in background
        background_tasks.add_task(index_sources_async, data_service)
        
        return {
            "message": "Indexing started",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start indexing: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to start indexing"
        )


@router.get("/admin/sources/status")
async def get_all_sources_status(
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Get status of all data sources (admin only)"""
    try:
        # Check admin permission
        if not check_permissions(current_user, "admin"):
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )
        
        # Get health status of all sources
        health_status = await data_service.health_check_all_sources()
        
        # Get detailed status for each source
        sources_status = {}
        for source_id in data_service.get_available_sources():
            status = data_service.get_source_status(source_id.id)
            sources_status[source_id.id] = {
                "source": status["source"],
                "connector_available": status["connector_available"],
                "is_active": status["is_active"],
                "health_status": health_status.get(source_id.id, False)
            }
        
        return {
            "sources": sources_status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get sources status: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve sources status"
        )


@router.post("/admin/sources/{source_id}/index")
async def index_specific_source(
    source_id: str,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Index specific data source (admin only)"""
    try:
        # Check admin permission
        if not check_permissions(current_user, "admin"):
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )
        
        # Check if source exists
        source_status = data_service.get_source_status(source_id)
        if not source_status:
            raise HTTPException(
                status_code=404,
                detail="Data source not found"
            )
        
        # Start indexing in background
        background_tasks.add_task(index_specific_source_async, data_service, source_id)
        
        return {
            "message": f"Indexing started for source: {source_id}",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start indexing for source {source_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to start indexing"
        )


@router.get("/admin/query-logs")
async def get_query_logs(
    limit: int = 100,
    offset: int = 0,
    user_id: str = None,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get query logs (admin only)"""
    try:
        # Check admin permission
        if not check_permissions(current_user, "admin"):
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )
        
        # This would query the database for query logs
        # For now, return empty list
        return {
            "logs": [],
            "total": 0,
            "limit": limit,
            "offset": offset
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get query logs: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve query logs"
        )


@router.get("/admin/stats")
async def get_system_stats(
    current_user: Dict[str, Any] = Depends(get_current_user),
    data_service: DataService = Depends(get_data_service)
):
    """Get system statistics (admin only)"""
    try:
        # Check admin permission
        if not check_permissions(current_user, "admin"):
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )
        
        # Get basic stats
        sources = data_service.get_available_sources()
        health_status = await data_service.health_check_all_sources()
        
        stats = {
            "total_sources": len(sources),
            "active_sources": sum(1 for status in health_status.values() if status),
            "inactive_sources": sum(1 for status in health_status.values() if not status),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return stats
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get system stats: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve system statistics"
        )


async def index_sources_async(data_service: DataService):
    """Index all sources asynchronously"""
    try:
        logger.info("Starting full indexing process")
        results = await data_service.index_all_sources()
        logger.info(f"Indexing completed: {results}")
        
    except Exception as e:
        logger.error(f"Indexing failed: {e}")


async def index_specific_source_async(data_service: DataService, source_id: str):
    """Index specific source asynchronously"""
    try:
        logger.info(f"Starting indexing for source: {source_id}")
        
        # Get connector for the source
        connector = data_service.connectors.get(source_id)
        if not connector:
            logger.error(f"Connector not found for source: {source_id}")
            return
        
        # Connect and index
        if await connector.connect():
            result = await connector.index_documents()
            await connector.disconnect()
            logger.info(f"Indexing completed for {source_id}: {result}")
        else:
            logger.error(f"Failed to connect to source: {source_id}")
            
    except Exception as e:
        logger.error(f"Indexing failed for source {source_id}: {e}")


def get_data_service() -> DataService:
    """Get data service from app state"""
    from main import app
    return app.state.data_service


def check_permissions(user: Dict[str, Any], permission: str) -> bool:
    """Check if user has required permission"""
    user_permissions = user.get("permissions", [])
    return permission in user_permissions or "admin" in user_permissions
