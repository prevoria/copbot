"""
Data service for managing data sources and search operations
"""

import asyncio
from typing import List, Dict, Any, Optional
import structlog

from app.connectors.base import BaseConnector
from app.connectors.sharepoint import SharePointConnector
from app.connectors.sql_server import SQLServerConnector
from app.connectors.local_folder import LocalFolderConnector
from app.models.data import SearchResult, DataSource, DataSourceType
from app.models.chat import ChatRequest
from app.core.config import settings

logger = structlog.get_logger()


class DataService:
    """Data service for managing multiple data sources"""
    
    def __init__(self):
        self.connectors: Dict[str, BaseConnector] = {}
        self.data_sources: Dict[str, DataSource] = {}
    
    async def initialize(self):
        """Initialize data service and all connectors"""
        try:
            # Initialize data sources from configuration
            await self._initialize_data_sources()
            
            # Initialize connectors
            await self._initialize_connectors()
            
            logger.info("Data service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize data service: {e}")
            raise
    
    async def _initialize_data_sources(self):
        """Initialize data sources from configuration"""
        # SharePoint
        if settings.SHAREPOINT_URL and settings.SHAREPOINT_USERNAME:
            sharepoint_config = {
                "site_url": settings.SHAREPOINT_SITE_URL,
                "username": settings.SHAREPOINT_USERNAME,
                "password": settings.SHAREPOINT_PASSWORD,
                "auth_type": "ntlm"
            }
            
            self.data_sources["sharepoint"] = DataSource(
                id="sharepoint",
                name="SharePoint",
                source_type=DataSourceType.SHAREPOINT,
                connection_config=sharepoint_config,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
        
        # SQL Server
        if settings.SQL_SERVER_HOST and settings.SQL_SERVER_DATABASE:
            sql_config = {
                "host": settings.SQL_SERVER_HOST,
                "port": settings.SQL_SERVER_PORT,
                "database": settings.SQL_SERVER_DATABASE,
                "username": settings.SQL_SERVER_USERNAME,
                "password": settings.SQL_SERVER_PASSWORD
            }
            
            self.data_sources["sql_server"] = DataSource(
                id="sql_server",
                name="SQL Server",
                source_type=DataSourceType.SQL_SERVER,
                connection_config=sql_config,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
        
        # Local Folders
        if settings.LOCAL_FOLDERS_PATH:
            local_config = {
                "path": settings.LOCAL_FOLDERS_PATH
            }
            
            self.data_sources["local_folder"] = DataSource(
                id="local_folder",
                name="Local Folder",
                source_type=DataSourceType.LOCAL_FOLDER,
                connection_config=local_config,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
        
        # DMS (if configured)
        if settings.DMS_API_URL and settings.DMS_API_KEY:
            dms_config = {
                "api_url": settings.DMS_API_URL,
                "api_key": settings.DMS_API_KEY
            }
            
            self.data_sources["dms"] = DataSource(
                id="dms",
                name="Document Management System",
                source_type=DataSourceType.DMS,
                connection_config=dms_config,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
    
    async def _initialize_connectors(self):
        """Initialize all data connectors"""
        for source_id, source in self.data_sources.items():
            try:
                connector = await self._create_connector(source_id, source)
                if connector:
                    self.connectors[source_id] = connector
                    logger.info(f"Initialized connector for {source.name}")
                    
            except Exception as e:
                logger.error(f"Failed to initialize connector for {source.name}: {e}")
    
    async def _create_connector(self, source_id: str, source: DataSource) -> Optional[BaseConnector]:
        """Create connector for data source"""
        try:
            if source.source_type == DataSourceType.SHAREPOINT:
                return SharePointConnector(source_id, source.connection_config)
            elif source.source_type == DataSourceType.SQL_SERVER:
                return SQLServerConnector(source_id, source.connection_config)
            elif source.source_type == DataSourceType.LOCAL_FOLDER:
                return LocalFolderConnector(source_id, source.connection_config)
            elif source.source_type == DataSourceType.DMS:
                # DMS connector would be implemented here
                logger.warning(f"DMS connector not implemented yet for {source_id}")
                return None
            else:
                logger.warning(f"Unknown source type: {source.source_type}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to create connector for {source_id}: {e}")
            return None
    
    async def search_all_sources(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Search across all data sources"""
        all_results = []
        
        # Search each connector in parallel
        tasks = []
        for source_id, connector in self.connectors.items():
            if connector:
                task = self._search_connector(connector, query, limit)
                tasks.append(task)
        
        # Wait for all searches to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Collect results
        for result in results:
            if isinstance(result, list):
                all_results.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Search failed: {result}")
        
        # Sort by relevance score and limit results
        all_results.sort(key=lambda x: x.relevance_score, reverse=True)
        return all_results[:limit]
    
    async def _search_connector(self, connector: BaseConnector, query: str, limit: int) -> List[SearchResult]:
        """Search a specific connector"""
        try:
            # Connect to data source
            if not await connector.connect():
                logger.error(f"Failed to connect to {connector.source_id}")
                return []
            
            # Perform search
            results = await connector.search(query, limit)
            
            # Disconnect
            await connector.disconnect()
            
            return results
            
        except Exception as e:
            logger.error(f"Search failed for {connector.source_id}: {e}")
            return []
    
    async def get_document(self, source_id: str, document_id: str) -> Optional[Dict[str, Any]]:
        """Get specific document from a data source"""
        try:
            connector = self.connectors.get(source_id)
            if not connector:
                logger.error(f"Connector not found for source: {source_id}")
                return None
            
            # Connect to data source
            if not await connector.connect():
                logger.error(f"Failed to connect to {source_id}")
                return None
            
            # Get document
            document = await connector.get_document(document_id)
            
            # Disconnect
            await connector.disconnect()
            
            return document
            
        except Exception as e:
            logger.error(f"Failed to get document {document_id} from {source_id}: {e}")
            return None
    
    async def index_all_sources(self) -> Dict[str, Any]:
        """Index all data sources"""
        index_results = {}
        
        for source_id, connector in self.connectors.items():
            if connector:
                try:
                    logger.info(f"Starting indexing for {source_id}")
                    
                    # Connect to data source
                    if not await connector.connect():
                        logger.error(f"Failed to connect to {source_id}")
                        continue
                    
                    # Perform indexing
                    result = await connector.index_documents()
                    index_results[source_id] = result
                    
                    # Disconnect
                    await connector.disconnect()
                    
                    logger.info(f"Completed indexing for {source_id}")
                    
                except Exception as e:
                    logger.error(f"Indexing failed for {source_id}: {e}")
                    index_results[source_id] = {
                        "status": "error",
                        "error_message": str(e)
                    }
        
        return index_results
    
    async def health_check_all_sources(self) -> Dict[str, bool]:
        """Check health of all data sources"""
        health_status = {}
        
        for source_id, connector in self.connectors.items():
            if connector:
                try:
                    health_status[source_id] = await connector.health_check()
                except Exception as e:
                    logger.error(f"Health check failed for {source_id}: {e}")
                    health_status[source_id] = False
            else:
                health_status[source_id] = False
        
        return health_status
    
    def get_available_sources(self) -> List[DataSource]:
        """Get list of available data sources"""
        return list(self.data_sources.values())
    
    def get_source_status(self, source_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific data source"""
        source = self.data_sources.get(source_id)
        if not source:
            return None
        
        connector = self.connectors.get(source_id)
        
        return {
            "source": source,
            "connector_available": connector is not None,
            "is_active": source.is_active
        }

