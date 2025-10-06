"""
Local folder connector implementation
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import aiofiles
import structlog

from app.connectors.base import BaseConnector
from app.models.data import SearchResult, Document, DataSourceType, DocumentType
from app.core.config import settings

logger = structlog.get_logger()


class LocalFolderConnector(BaseConnector):
    """Local folder data connector"""
    
    def __init__(self, source_id: str, config: Dict[str, Any]):
        super().__init__(source_id, config)
        self.folder_path = Path(config["path"])
        self.supported_extensions = {
            '.pdf': DocumentType.PDF,
            '.docx': DocumentType.DOCX,
            '.doc': DocumentType.DOCX,
            '.txt': DocumentType.TXT,
            '.xlsx': DocumentType.XLSX,
            '.xls': DocumentType.XLSX,
            '.pptx': DocumentType.PPTX,
            '.ppt': DocumentType.PPTX,
            '.html': DocumentType.HTML,
            '.htm': DocumentType.HTML,
            '.xml': DocumentType.XML,
            '.json': DocumentType.JSON
        }
    
    async def connect(self) -> bool:
        """Connect to local folder"""
        try:
            if not self.folder_path.exists():
                self.logger.error(f"Folder path does not exist: {self.folder_path}")
                return False
            
            if not self.folder_path.is_dir():
                self.logger.error(f"Path is not a directory: {self.folder_path}")
                return False
            
            self.logger.info(f"Connected to local folder: {self.folder_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to local folder: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from local folder"""
        # No connection to close for local files
        pass
    
    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Search local folder files"""
        results = []
        try:
            # Get all files
            files = await self._get_all_files()
            
            # Search in file names and content
            for file_path in files:
                try:
                    # Check if query matches file name
                    file_name = file_path.name.lower()
                    if query.lower() in file_name:
                        result = await self._create_search_result(file_path, query, 1.0)
                        if result:
                            results.append(result)
                    
                    # Search in file content
                    content_result = await self._search_file_content(file_path, query)
                    if content_result:
                        results.append(content_result)
                        
                except Exception as e:
                    self.logger.error(f"Failed to search file {file_path}: {e}")
            
            # Sort by relevance and limit results
            results.sort(key=lambda x: x.relevance_score, reverse=True)
            results = results[:limit]
            
        except Exception as e:
            self.logger.error(f"Local folder search failed: {e}")
        
        return results
    
    async def get_document(self, document_id: str) -> Optional[Document]:
        """Get specific document from local folder"""
        try:
            file_path = self.folder_path / document_id
            
            if not file_path.exists():
                return None
            
            # Read file content
            content = await self._read_file_content(file_path)
            
            # Get file stats
            stat = file_path.stat()
            
            document = Document(
                id=document_id,
                source_id=self.source_id,
                title=file_path.name,
                content=content,
                document_type=self._get_document_type(file_path.suffix),
                file_path=str(file_path),
                file_size=stat.st_size,
                created_at=datetime.fromtimestamp(stat.st_ctime),
                modified_at=datetime.fromtimestamp(stat.st_mtime),
                metadata={
                    "file_path": str(file_path),
                    "file_size": stat.st_size
                }
            )
            
            return document
            
        except Exception as e:
            self.logger.error(f"Failed to get local document {document_id}: {e}")
            return None
    
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List local folder documents"""
        documents = []
        try:
            files = await self._get_all_files()
            
            # Apply pagination
            files = files[offset:offset + limit]
            
            for file_path in files:
                try:
                    # Read file content
                    content = await self._read_file_content(file_path)
                    
                    # Get file stats
                    stat = file_path.stat()
                    
                    document = Document(
                        id=str(file_path.relative_to(self.folder_path)),
                        source_id=self.source_id,
                        title=file_path.name,
                        content=content,
                        document_type=self._get_document_type(file_path.suffix),
                        file_path=str(file_path),
                        file_size=stat.st_size,
                        created_at=datetime.fromtimestamp(stat.st_ctime),
                        modified_at=datetime.fromtimestamp(stat.st_mtime),
                        metadata={
                            "file_path": str(file_path),
                            "file_size": stat.st_size
                        }
                    )
                    documents.append(document)
                    
                except Exception as e:
                    self.logger.error(f"Failed to process file {file_path}: {e}")
            
        except Exception as e:
            self.logger.error(f"Failed to list local documents: {e}")
        
        return documents
    
    async def index_documents(self) -> Dict[str, Any]:
        """Index local folder documents"""
        self.logger.info("Starting local folder document indexing")
        
        indexed_count = 0
        error_count = 0
        
        try:
            files = await self._get_all_files()
            
            for file_path in files:
                try:
                    # Process file for indexing
                    await self._process_file_for_indexing(file_path)
                    indexed_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Failed to index file {file_path}: {e}")
                    error_count += 1
            
            self.logger.info(f"Local folder indexing completed: {indexed_count} indexed, {error_count} errors")
            
            return {
                "total_documents": len(files),
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"Local folder indexing failed: {e}")
            return {
                "total_documents": 0,
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "error",
                "error_message": str(e)
            }
    
    def get_source_type(self) -> DataSourceType:
        """Get local folder source type"""
        return DataSourceType.LOCAL_FOLDER
    
    async def _get_all_files(self) -> List[Path]:
        """Get all supported files in folder"""
        files = []
        
        for root, dirs, filenames in os.walk(self.folder_path):
            for filename in filenames:
                file_path = Path(root) / filename
                if file_path.suffix.lower() in self.supported_extensions:
                    files.append(file_path)
        
        return files
    
    def _get_document_type(self, extension: str) -> DocumentType:
        """Get document type from file extension"""
        return self.supported_extensions.get(extension.lower(), DocumentType.TXT)
    
    async def _read_file_content(self, file_path: Path) -> str:
        """Read file content"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
            return content
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                async with aiofiles.open(file_path, 'r', encoding='latin-1') as f:
                    content = await f.read()
                return content
            except Exception:
                return ""
        except Exception:
            return ""
    
    async def _search_file_content(self, file_path: Path, query: str) -> Optional[SearchResult]:
        """Search in file content"""
        try:
            content = await self._read_file_content(file_path)
            
            if query.lower() in content.lower():
                # Calculate relevance score based on number of matches
                matches = content.lower().count(query.lower())
                relevance_score = min(matches / 10.0, 1.0)  # Cap at 1.0
                
                result = SearchResult(
                    id=str(file_path.relative_to(self.folder_path)),
                    source_type=DataSourceType.LOCAL_FOLDER,
                    source_id=self.source_id,
                    title=file_path.name,
                    content=content[:500] + "..." if len(content) > 500 else content,
                    relevance_score=relevance_score,
                    document_type=self._get_document_type(file_path.suffix),
                    file_path=str(file_path),
                    created_at=datetime.fromtimestamp(file_path.stat().st_ctime),
                    modified_at=datetime.fromtimestamp(file_path.stat().st_mtime),
                    metadata={
                        "file_path": str(file_path),
                        "matches": matches
                    }
                )
                return result
                
        except Exception as e:
            self.logger.error(f"Failed to search content in {file_path}: {e}")
        
        return None
    
    async def _create_search_result(self, file_path: Path, query: str, relevance_score: float) -> Optional[SearchResult]:
        """Create search result from file"""
        try:
            content = await self._read_file_content(file_path)
            
            result = SearchResult(
                id=str(file_path.relative_to(self.folder_path)),
                source_type=DataSourceType.LOCAL_FOLDER,
                source_id=self.source_id,
                title=file_path.name,
                content=content[:500] + "..." if len(content) > 500 else content,
                relevance_score=relevance_score,
                document_type=self._get_document_type(file_path.suffix),
                file_path=str(file_path),
                created_at=datetime.fromtimestamp(file_path.stat().st_ctime),
                modified_at=datetime.fromtimestamp(file_path.stat().st_mtime),
                metadata={
                    "file_path": str(file_path)
                }
            )
            return result
            
        except Exception as e:
            self.logger.error(f"Failed to create search result for {file_path}: {e}")
            return None
    
    async def _process_file_for_indexing(self, file_path: Path):
        """Process file for vector indexing"""
        # This would integrate with your vector database
        # For now, just log the processing
        self.logger.info(f"Processing file for indexing: {file_path.name}")

