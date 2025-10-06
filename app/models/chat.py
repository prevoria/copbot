"""
Chat-related data models
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class MessageRole(str, Enum):
    """Message role enumeration"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    """Chat message model"""
    id: Optional[str] = None
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class SourceReference(BaseModel):
    """Source reference for traceability"""
    source_type: str  # "sharepoint", "sql", "dms", "local"
    source_id: str
    source_name: str
    source_url: Optional[str] = None
    relevance_score: float = Field(ge=0.0, le=1.0)
    excerpt: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    message: str
    sources: List[SourceReference] = []
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time: float
    query_id: str
    metadata: Optional[Dict[str, Any]] = None


class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    conversation_id: Optional[str] = None
    user_id: str
    context: Optional[Dict[str, Any]] = None
    max_sources: int = Field(default=5, ge=1, le=20)
    include_metadata: bool = True


class Conversation(BaseModel):
    """Conversation model"""
    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    metadata: Optional[Dict[str, Any]] = None


class QueryLog(BaseModel):
    """Query audit log model"""
    id: str
    user_id: str
    query: str
    response: str
    sources_used: List[SourceReference]
    processing_time: float
    timestamp: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    success: bool = True
    error_message: Optional[str] = None

