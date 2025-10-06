"""
SQL Server connector implementation
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import pymssql
import structlog

from app.connectors.base import BaseConnector
from app.models.data import SearchResult, Document, DataSourceType, DatabaseRecord
from app.core.config import settings

logger = structlog.get_logger()


class SQLServerConnector(BaseConnector):
    """SQL Server data connector"""
    
    def __init__(self, source_id: str, config: Dict[str, Any]):
        super().__init__(source_id, config)
        self.connection = None
    
    async def connect(self) -> bool:
        """Connect to SQL Server"""
        try:
            self.connection = pymssql.connect(
                server=config["host"],
                port=config.get("port", 1433),
                database=config["database"],
                user=config["username"],
                password=config["password"],
                timeout=30
            )
            
            self.logger.info("Connected to SQL Server successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to SQL Server: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from SQL Server"""
        if self.connection:
            self.connection.close()
        self.connection = None
    
    async def search(self, query: str, limit: int = 10) -> List[SearchResult]:
        """Search SQL Server tables"""
        if not self.connection:
            await self.connect()
        
        results = []
        try:
            cursor = self.connection.cursor(as_dict=True)
            
            # Get all tables
            tables = await self._get_searchable_tables()
            
            for table in tables:
                # Search in each table
                table_results = await self._search_table(table, query, limit)
                results.extend(table_results)
            
            # Sort by relevance and limit results
            results.sort(key=lambda x: x.relevance_score, reverse=True)
            results = results[:limit]
            
        except Exception as e:
            self.logger.error(f"SQL Server search failed: {e}")
        
        return results
    
    async def get_document(self, document_id: str) -> Optional[Document]:
        """Get specific record from SQL Server"""
        if not self.connection:
            await self.connect()
        
        try:
            cursor = self.connection.cursor(as_dict=True)
            
            # Parse document_id (format: table_name:record_id)
            if ":" not in document_id:
                return None
            
            table_name, record_id = document_id.split(":", 1)
            
            # Get record
            cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (record_id,))
            record = cursor.fetchone()
            
            if not record:
                return None
            
            # Convert to Document
            document = Document(
                id=document_id,
                source_id=self.source_id,
                title=f"Record from {table_name}",
                content=str(record),
                document_type=DocumentType.JSON,
                created_at=datetime.now(),
                modified_at=datetime.now(),
                metadata={
                    "table_name": table_name,
                    "record_id": record_id,
                    "data": record
                }
            )
            
            return document
            
        except Exception as e:
            self.logger.error(f"Failed to get SQL Server record {document_id}: {e}")
            return None
    
    async def list_documents(self, limit: int = 100, offset: int = 0) -> List[Document]:
        """List SQL Server records"""
        if not self.connection:
            await self.connect()
        
        documents = []
        try:
            cursor = self.connection.cursor(as_dict=True)
            
            # Get all tables
            tables = await self._get_searchable_tables()
            
            for table in tables:
                # Get records from table
                cursor.execute(f"SELECT * FROM {table} ORDER BY id OFFSET %s ROWS FETCH NEXT %s ROWS ONLY", 
                             (offset, limit))
                records = cursor.fetchall()
                
                for record in records:
                    document = Document(
                        id=f"{table}:{record.get('id', '')}",
                        source_id=self.source_id,
                        title=f"Record from {table}",
                        content=str(record),
                        document_type=DocumentType.JSON,
                        created_at=datetime.now(),
                        modified_at=datetime.now(),
                        metadata={
                            "table_name": table,
                            "record_id": record.get("id"),
                            "data": record
                        }
                    )
                    documents.append(document)
                    
        except Exception as e:
            self.logger.error(f"Failed to list SQL Server records: {e}")
        
        return documents
    
    async def index_documents(self) -> Dict[str, Any]:
        """Index SQL Server records"""
        self.logger.info("Starting SQL Server record indexing")
        
        indexed_count = 0
        error_count = 0
        
        try:
            # Get all tables
            tables = await self._get_searchable_tables()
            
            for table in tables:
                try:
                    # Get record count
                    cursor = self.connection.cursor()
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    record_count = cursor.fetchone()[0]
                    
                    # Process records in batches
                    batch_size = 100
                    for offset in range(0, record_count, batch_size):
                        cursor.execute(f"SELECT * FROM {table} ORDER BY id OFFSET {offset} ROWS FETCH NEXT {batch_size} ROWS ONLY")
                        records = cursor.fetchall()
                        
                        for record in records:
                            # Process record for indexing
                            await self._process_record_for_indexing(table, record)
                            indexed_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Failed to index table {table}: {e}")
                    error_count += 1
            
            self.logger.info(f"SQL Server indexing completed: {indexed_count} indexed, {error_count} errors")
            
            return {
                "total_documents": indexed_count,
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "completed"
            }
            
        except Exception as e:
            self.logger.error(f"SQL Server indexing failed: {e}")
            return {
                "total_documents": 0,
                "indexed_documents": indexed_count,
                "error_count": error_count,
                "status": "error",
                "error_message": str(e)
            }
    
    def get_source_type(self) -> DataSourceType:
        """Get SQL Server source type"""
        return DataSourceType.SQL_SERVER
    
    async def _get_searchable_tables(self) -> List[str]:
        """Get list of searchable tables"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT TABLE_NAME 
                FROM INFORMATION_SCHEMA.TABLES 
                WHERE TABLE_TYPE = 'BASE TABLE'
                AND TABLE_NAME NOT LIKE 'sys%'
            """)
            
            tables = [row[0] for row in cursor.fetchall()]
            return tables
            
        except Exception as e:
            self.logger.error(f"Failed to get searchable tables: {e}")
            return []
    
    async def _search_table(self, table_name: str, query: str, limit: int) -> List[SearchResult]:
        """Search within a specific table"""
        if not self.connection:
            return []
        
        results = []
        try:
            cursor = self.connection.cursor(as_dict=True)
            
            # Get table columns
            cursor.execute(f"""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME = '{table_name}'
            """)
            columns = [row[0] for row in cursor.fetchall()]
            
            # Build search query
            search_conditions = []
            for column in columns:
                search_conditions.append(f"{column} LIKE %s")
            
            search_query = f"""
                SELECT TOP {limit} *, 
                (CASE 
                    WHEN {table_name}.id LIKE %s THEN 1.0
                    ELSE 0.5
                END) as relevance_score
                FROM {table_name}
                WHERE {' OR '.join(search_conditions)}
                ORDER BY relevance_score DESC
            """
            
            # Execute search
            search_params = [f"%{query}%"] * (len(columns) + 1)
            cursor.execute(search_query, search_params)
            records = cursor.fetchall()
            
            for record in records:
                result = SearchResult(
                    id=f"{table_name}:{record.get('id', '')}",
                    source_type=DataSourceType.SQL_SERVER,
                    source_id=self.source_id,
                    title=f"Record from {table_name}",
                    content=str(record),
                    relevance_score=record.get("relevance_score", 0.0),
                    table_name=table_name,
                    record_id=str(record.get("id", "")),
                    created_at=datetime.now(),
                    modified_at=datetime.now(),
                    metadata={"data": record}
                )
                results.append(result)
                
        except Exception as e:
            self.logger.error(f"Failed to search table {table_name}: {e}")
        
        return results
    
    async def _process_record_for_indexing(self, table_name: str, record: Dict[str, Any]):
        """Process record for vector indexing"""
        # This would integrate with your vector database
        # For now, just log the processing
        self.logger.info(f"Processing record for indexing: {table_name}:{record.get('id', '')}")

