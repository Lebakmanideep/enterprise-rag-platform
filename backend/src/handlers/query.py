"""
RAG Query Handler - Processes user queries through the RAG pipeline
"""

import json
import logging
from typing import Dict, Any, List
import boto3
from datetime import datetime

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


class RAGQueryHandler:
    """Handles RAG query processing with AWS Bedrock"""
    
    def __init__(self):
        """Initialize AWS Bedrock client"""
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name='us-east-1'
        )
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"
    
    def retrieve_context(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents from vector store
        
        In production, this would query OpenSearch/Pinecone
        For POC, returns mock data
        """
        # Mock retrieval results
        mock_documents = [
            {
                "content": "RAG (Retrieval-Augmented Generation) combines retrieval and generation...",
                "source": "rag_overview.pdf",
                "score": 0.92,
                "metadata": {"page": 1, "section": "Introduction"}
            },
            {
                "content": "Vector databases enable semantic search by storing embeddings...",
                "source": "vector_db_guide.pdf",
                "score": 0.88,
                "metadata": {"page": 3, "section": "Architecture"}
            },
            {
                "content": "AWS Bedrock provides foundation models through a serverless API...",
                "source": "bedrock_docs.pdf",
                "score": 0.85,
                "metadata": {"page": 5, "section": "Services"}
            }
        ]
        
        logger.info(f"Retrieved {len(mock_documents)} documents for query: {query}")
        return mock_documents[:top_k]
    
    def format_context(self, documents: List[Dict[str, Any]]) -> str:
        """Format retrieved documents into context string"""
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(
                f"[Document {i}] (Source: {doc['source']}, Score: {doc['score']:.2f})\n"
                f"{doc['content']}\n"
            )
        return "\n".join(context_parts)
    
    def generate_response(self, query: str, context: str) -> Dict[str, Any]:
        """
        Generate response using AWS Bedrock
        
        For POC without actual AWS credentials, returns mock response
        """
        prompt = f"""You are a helpful AI assistant. Answer the question based on the provided context.
If the answer cannot be found in the context, say so.

Context:
{context}

Question: {query}

Answer:"""
        
        try:
            # In production, this would call AWS Bedrock
            # response = self.bedrock_runtime.invoke_model(
            #     modelId=self.model_id,
            #     body=json.dumps({
            #         "prompt": prompt,
            #         "max_tokens": 1024,
            #         "temperature": 0.7
            #     })
            # )
            
            # Mock response for POC
            mock_answer = f"""Based on the provided documents, I can answer your question about "{query}".

RAG (Retrieval-Augmented Generation) is an advanced AI technique that combines information retrieval with text generation. The system works by:

1. **Retrieval Phase**: Searching through a knowledge base to find relevant documents using semantic similarity
2. **Augmentation Phase**: Incorporating the retrieved information as context
3. **Generation Phase**: Using a large language model to generate a response based on the retrieved context

Key benefits include:
- Reduced hallucinations by grounding responses in actual documents
- Up-to-date information without model retraining
- Traceable answers with source citations

This approach is particularly effective for enterprise applications where accuracy and verifiability are crucial.

Sources: rag_overview.pdf, vector_db_guide.pdf, bedrock_docs.pdf"""
            
            return {
                "answer": mock_answer,
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return {
                "answer": "I apologize, but I encountered an error processing your query.",
                "status": "error",
                "error": str(e)
            }
    
    def process_query(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Main query processing pipeline
        
        Args:
            query: User query string
            max_results: Number of documents to retrieve
            
        Returns:
            Complete response with answer and metadata
        """
        start_time = datetime.now()
        
        # Step 1: Retrieve relevant documents
        documents = self.retrieve_context(query, top_k=max_results)
        
        # Step 2: Format context
        context = self.format_context(documents)
        
        # Step 3: Generate response
        result = self.generate_response(query, context)
        
        # Add metadata
        result.update({
            "query": query,
            "sources": [
                {
                    "source": doc["source"],
                    "score": doc["score"],
                    "metadata": doc["metadata"]
                }
                for doc in documents
            ],
            "processing_time_ms": int((datetime.now() - start_time).total_seconds() * 1000),
            "timestamp": datetime.now().isoformat()
        })
        
        return result


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler for RAG queries
    
    Args:
        event: Lambda event containing query
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        query = body.get('query', '')
        max_results = body.get('max_results', 5)
        
        if not query:
            return {
                'statusCode': 400,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'Query parameter is required'
                })
            }
        
        # Process query
        handler = RAGQueryHandler()
        result = handler.process_query(query, max_results)
        
        return {
            'statusCode': 200,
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
            'query': 'What is RAG and how does it work?',
            'max_results': 3
        })
    }
    
    response = lambda_handler(test_event, None)
    print(json.dumps(json.loads(response['body']), indent=2))

