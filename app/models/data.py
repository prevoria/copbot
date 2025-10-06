"""
Data source models
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field
from enum import Enum


class DataSourceType(str, Enum):
    """Data source type enumeration"""
    SHAREPOINT = "sharepoint"
    SQL_SERVER = "sql_server"
    DMS = "dms"
    LOCAL_FOLDER = "local_folder"


class DocumentType(str, Enum):
    """Document type enumeration"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    XLSX = "xlsx"
    PPTX = "pptx"
    HTML = "html"
    XML = "xml"
    JSON = "json"


class DataSource(BaseModel):
    """Data source configuration"""
    id: str
    name: str
    source_type: DataSourceType
    connection_config: Dict[str, Any]
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class Document(BaseModel):
    """Document model"""
    id: str
    source_id: str
    title: str
    content: str
    document_type: DocumentType
    file_path: Optional[str] = None
    file_url: Optional[str] = None
    file_size: Optional[int] = None
    created_at: datetime
    modified_at: datetime
    author: Optional[str] = None
    tags: List[str] = []
    metadata: Optional[Dict[str, Any]] = None
    embedding: Optional[List[float]] = None


class DatabaseRecord(BaseModel):
    """Database record model"""
    id: str
    source_id: str
    table_name: str
    record_id: str
    data: Dict[str, Any]
    created_at: datetime
    modified_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class SearchResult(BaseModel):
    """Search result model"""
    id: str
    source_type: DataSourceType
    source_id: str
    title: str
    content: str
    relevance_score: float = Field(ge=0.0, le=1.0)
    document_type: Optional[DocumentType] = None
    table_name: Optional[str] = None
    record_id: Optional[str] = None
    file_path: Optional[str] = None
    file_url: Optional[str] = None
    created_at: datetime
    modified_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class IndexStatus(BaseModel):
    """Index status model"""
    source_id: str
    source_name: str
    source_type: DataSourceType
    total_documents: int
    indexed_documents: int
    last_indexed: Optional[datetime] = None
    status: str  # "indexing", "completed", "error"
    error_message: Optional[str] = None
    progress_percentage: float = Field(ge=0.0, le=100.0)

