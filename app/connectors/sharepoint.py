"""
SharePoint connector implementation
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import aiohttp
from shareplum import Site
from shareplum.site import Version
import structlog

from app.connectors.base import BaseConnector
from app.models.data import SearchResult, Document, DataSourceType, DocumentType
from app.core.config import settings

logger = structlog.get_logger()


class SharePointConnector(BaseConnector):
    """SharePoint data connector"""
    
    def __init__(self, source_id: str, config: Dict[str, Any]):
        super().__init__(source_id, config)
        self.site = None
        self.session = None
    
    async def connect(self) -> bool:
        """Connect to SharePoint"""
        try:
            # Initialize SharePoint connection
            self.site = Site(
                config["site_url"],
                version=Version.v365,
                auth=config.get("auth_type", "ntlm")
            )
            
            # Initialize HTTP session for file downloads
            self.session = aiohttp.ClientSession()
            
            self.logger.info("Connected to SharePoint successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to SharePoint: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from SharePoint"""
        if self.session:
            await self.session.close()
        self.site = None
    
    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Search SharePoint documents"""
        if not self.site:
            await self.connect()
        
        results = []
        try:
            # Search using SharePoint search API
            search_results = self.site.search(query, limit=limit)
            
            for item in search_results:
                result = SearchResult(
                    id=item.get("UniqueId"),
                    source_type=DataSourceType.SHAREPOINT,
                    source_id=self.source_id,
                    title=item.get("Title", ""),
                    content=item.get("Content", ""),
                    relevance_score=item.get("Rank", 0.0) / 100.0,
                    file_url=item.get("Path"),
                    created_at=datetime.fromisoformat(item.get("Created", "").replace("Z", "+00:00")),
                    modified_at=datetime.fromisoformat(item.get("Modified", "").replace("Z", "+00:00")),
                    metadata={
                        "author": item.get("Author"),
                        "size": item.get("Size"),
                        "file_type": item.get("FileType")
                    }
                )
                results.append(result)
                
        except Exception as e:
            self.logger.error(f"SharePoint search failed: {e}")
        
        return results
    
    async def get_document(self, document_id: str) -> Optional[Document]:
        """Get specific document from SharePoint"""
        if not self.site:
            await self.connect()
        
        try:
            # Get document by ID
            doc = self.site.get_document(document_id)
            
            # Download file content
            file_content = ""
            if doc.get("FileType"):
                file_url = doc.get("Path")
                if file_url and self.session:
                    async with self.session.get(file_url) as response:
                        if response.status == 200:
                            file_content = await response.text()
            
            document = Document(
                id=document_id,
                source_id=self.source_id,
                title=doc.get("Title", ""),
                content=file_content,
                document_type=self._get_document_type(doc.get("FileType", "")),
                file_url=doc.get("Path"),
                file_size=doc.get("Size"),
                created_at=datetime.fromisoformat(doc.get("Created", "").replace("Z", "+00:00")),
                modified_at=datetime.fromisoformat(doc.get("Modified", "").replace("Z", "+00:00")),
                author=doc.get("Author"),
                metadata=doc
            )
            
            return document
            
        except Exception as e:
            self.logger.error(f"Failed to get SharePoint document {document_id}: {e}")
            return None
    
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List SharePoint documents"""
        if not self.site:
            await self.connect()
        
        documents = []
        try:
            # Get documents from default document library
            docs = self.site.get_documents(limit=limit, offset=offset)
            
            for doc in docs:
                document = Document(
                    id=doc.get("UniqueId"),
                    source_id=self.source_id,
                    title=doc.get("Title", ""),
                    content="",  # Content loaded on demand
                    document_type=self._get_document_type(doc.get("FileType", "")),
                    file_url=doc.get("Path"),
                    file_size=doc.get("Size"),
                    created_at=datetime.fromisoformat(doc.get("Created", "").replace("Z", "+00:00")),
                    modified_at=datetime.fromisoformat(doc.get("Modified", "").replace("Z", "+00:00")),
                    author=doc.get("Author"),
                    metadata=doc
                )
                documents.append(document)
                
        except Exception as e:
            self.logger.error(f"Failed to list SharePoint documents: {e}")
        
        return documents
    
    async def index_documents(self) -> Dict[str, Any]:
        """Index all SharePoint documents"""
        self.logger.info("Starting SharePoint document indexing")
        
        indexed_count = 0
        error_count = 0
        
        try:
            # Get all documents
            documents = await self.list_documents(limit=1000)
            
            for doc in documents:
                try:
                    # Process document for indexing
                    await self._process_document_for_indexing(doc)
                    indexed_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Failed to index document {doc.id}: {e}")
                    error_count += 1
            
            self.logger.info(f"SharePoint indexing completed: {indexed_count} indexed, {error_count} errors")
            
            return {
                "total_documents": len(documents),
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"SharePoint indexing failed: {e}")
            return {
                "total_documents": 0,
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "error",
                "error_message": str(e)
            }
    
    def get_source_type(self) -> DataSourceType:
        """Get SharePoint source type"""
        return DataSourceType.SHAREPOINT
    
    def _get_document_type(self, file_type: str) -> DocumentType:
        """Map SharePoint file type to DocumentType"""
        type_mapping = {
            "pdf": DocumentType.PDF,
            "docx": DocumentType.DOCX,
            "doc": DocumentType.DOCX,
            "txt": DocumentType.TXT,
            "xlsx": DocumentType.XLSX,
            "xls": DocumentType.XLSX,
            "pptx": DocumentType.PPTX,
            "ppt": DocumentType.PPTX,
            "html": DocumentType.HTML,
            "htm": DocumentType.HTML,
            "xml": DocumentType.XML,
            "json": DocumentType.JSON
        }
        
        return type_mapping.get(file_type.lower(), DocumentType.TXT)
    
    async def _process_document_for_indexing(self, document: Document):
        """Process document for vector indexing"""
        # This would integrate with your vector database
        # For now, just log the processing
        self.logger.info(f"Processing document for indexing: {document.title}")

