"""
Base connector interface
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
import structlog

from app.models.data import SearchResult, Document, DataSourceType

logger = structlog.get_logger()


class BaseConnector(ABC):
    """Base connector interface for all data sources"""
    
    def __init__(self, source_id: str, config: Dict[str, Any]):
        self.source_id = source_id
        self.config = config
        self.logger = logger.bind(source_id=source_id)
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to data source"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Close connection to data source"""
        pass
    
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Search for documents/records matching query"""
        pass
    
    @abstractmethod
    async def get_document(self, document_id: str) -> Optional[Document]:
        """Get specific document by ID"""
        pass
    
    @abstractmethod
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List all documents from source"""
        pass
    
    @abstractmethod
    async def index_documents(self) -> Dict[str, Any]:
        """Index all documents from source"""
        pass
    
    @abstractmethod
    def get_source_type(self) -> DataSourceType:
        """Get the type of data source"""
        pass
    
    async def health_check(self) -> bool:
        """Check if connector is healthy"""
        try:
            await self.connect()
            return True
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
        finally:
            await self.disconnect()

