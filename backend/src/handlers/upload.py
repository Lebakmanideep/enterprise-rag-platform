"""
Document Upload Handler - Processes document uploads and indexing
"""

import json
import logging
import base64
import uuid
from typing import Dict, Any
from datetime import datetime

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


class DocumentUploadHandler:
    """Handles document upload and processing"""
    
    def __init__(self):
        """Initialize upload handler"""
        self.supported_formats = ['.pdf', '.docx', '.txt', '.md']
    
    def validate_file(self, filename: str) -> bool:
        """Validate file format"""
        return any(filename.lower().endswith(fmt) for fmt in self.supported_formats)
    
    def chunk_document(self, content: str) -> list[str]:
        """
        Chunk document into manageable pieces
        
        In production, would use advanced chunking strategies
        """
        # Simple chunking by characters (512 token chunks ~= 2000 chars)
        chunk_size = 2000
        overlap = 200
        
        chunks = []
        start = 0
        while start < len(content):
            end = start + chunk_size
            chunk = content[start:end]
            chunks.append(chunk)
            start = end - overlap
        
        logger.info(f"Created {len(chunks)} chunks from document")
        return chunks
    
    def generate_embeddings(self, chunks: list[str]) -> list[Dict[str, Any]]:
        """
        Generate embeddings for chunks
        
        In production, would call AWS Bedrock Titan Embeddings
        """
        # Mock embeddings
        embeddings = []
        for i, chunk in enumerate(chunks):
            embeddings.append({
                "chunk_id": str(uuid.uuid4()),
                "text": chunk,
                "embedding": [0.1] * 1536,  # Mock 1536-dim embedding
                "metadata": {
                    "chunk_index": i,
                    "chunk_size": len(chunk)
                }
            })
        
        return embeddings
    
    def index_to_vectorstore(self, embeddings: list[Dict[str, Any]], document_id: str):
        """
        Index embeddings to vector store
        
        In production, would store in OpenSearch/Pinecone
        """
        logger.info(f"Indexed {len(embeddings)} chunks for document {document_id}")
        # Mock indexing - in production would use OpenSearch client
        return True
    
    def process_upload(self, filename: str, file_content: str) -> Dict[str, Any]:
        """
        Main upload processing pipeline
        
        Args:
            filename: Name of uploaded file
            file_content: File content (base64 encoded for binary)
            
        Returns:
            Processing result with document ID
        """
        start_time = datetime.now()
        
        # Validate file
        if not self.validate_file(filename):
            return {
                "status": "error",
                "message": f"Unsupported file format. Supported: {', '.join(self.supported_formats)}"
            }
        
        try:
            # Generate document ID
            document_id = str(uuid.uuid4())
            
            # In production, would:
            # 1. Upload to S3
            # 2. Extract text (PDF/DOCX parsing)
            # 3. Clean and preprocess
            
            # Mock content for POC
            mock_content = f"""
            This is the extracted content from {filename}.
            
            In a production system, this would contain the actual text extracted from the uploaded document.
            The content would be processed, cleaned, and prepared for chunking and embedding generation.
            
            The RAG system would then:
            1. Split this into semantic chunks
            2. Generate embeddings for each chunk
            3. Store in a vector database with metadata
            4. Enable semantic search during query time
            """
            
            # Step 1: Chunk document
            chunks = self.chunk_document(mock_content)
            
            # Step 2: Generate embeddings
            embeddings = self.generate_embeddings(chunks)
            
            # Step 3: Index to vector store
            self.index_to_vectorstore(embeddings, document_id)
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return {
                "status": "success",
                "document_id": document_id,
                "filename": filename,
                "chunks_created": len(chunks),
                "processing_time_ms": processing_time,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing upload: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for document uploads
    
    Args:
        event: Lambda event with file data
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    try:
        # Parse request
        body = json.loads(event.get('body', '{}'))
        filename = body.get('filename', '')
        file_content = body.get('content', '')
        
        if not filename or not file_content:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'filename and content are required'
                })
            }
        
        # Process upload
        handler = DocumentUploadHandler()
        result = handler.process_upload(filename, file_content)
        
        status_code = 200 if result['status'] == 'success' else 400
        
        return {
            'statusCode': status_code,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(result)
        }
        
    except Exception as e:
        logger.error(f"Lambda handler error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': 'Internal server error',
                'message': str(e)
            })
        }


if __name__ == "__main__":
    # Test locally
    test_event = {
        'body': json.dumps({
            'filename': 'test_document.pdf',
            'content': 'base64_encoded_content_here'
        })
    }
    
    response = lambda_handler(test_event, None)
    print(json.dumps(json.loads(response['body']), indent=2))

