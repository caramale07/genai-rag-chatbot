from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
import logging
from typing import List, Dict, Any
import json

from ..models import ChatRequest, ChatResponse
from ..services.bedrock_service import BedrockService
from ..services.embedding_service import EmbeddingService
from ..services.vector_store_service import VectorStoreService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

# Initialize services
bedrock_service = BedrockService()
embedding_service = EmbeddingService()
vector_store_service = VectorStoreService()


async def get_relevant_context(query: str, n_results: int = 3) -> str:
    """
    Retrieve relevant documents from vector store for the given query
    """
    try:
        # Generate embedding for the query
        query_embedding = embedding_service.generate_query_embedding(query)
        if not query_embedding:
            logger.warning("Failed to generate embedding for query")
            return ""
        
        # Search for similar documents
        search_results = vector_store_service.similarity_search(
            query_embedding, n_results=n_results
        )
        
        if not search_results:
            logger.info("No relevant documents found")
            return ""
        
        # Combine relevant documents into context
        context_parts = []
        for result in search_results:
            context_parts.append(result['content'])
        
        context = "\n\n".join(context_parts)
        logger.debug(f"Retrieved context with {len(context_parts)} documents, total length: {len(context)}")
        
        return context
        
    except Exception as e:
        logger.error(f"Error retrieving context: {e}")
        return ""


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process chat request and return complete response
    """
    try:
        # Get relevant context from vector store
        context = await get_relevant_context(request.message)
        
        # Generate response using Bedrock
        response = await bedrock_service.generate_response(
            message=request.message,
            context=context,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=request.top_p
        )
        
        return ChatResponse(
            response=response,
            sources=None  # Could be enhanced to return source document metadata
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """
    Process chat request and return streaming response
    """
    try:
        # Get relevant context from vector store
        context = await get_relevant_context(request.message)
        
        async def generate_stream():
            try:
                # Generate streaming response using Bedrock
                async for chunk in bedrock_service.stream_chat_completion(
                    message=request.message,
                    context=context,
                    max_tokens=request.max_tokens,
                    temperature=request.temperature,
                    top_p=request.top_p
                ):
                    # Format as SSE (Server-Sent Events)
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
                
                # Send end signal
                yield f"data: {json.dumps({'done': True})}\n\n"
                
            except Exception as e:
                logger.error(f"Error in streaming generation: {e}")
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/plain; charset=utf-8"
            }
        )
        
    except Exception as e:
        logger.error(f"Error in chat stream endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Health check endpoint for the chat service
    """
    try:
        # Check vector store
        collection_info = vector_store_service.get_collection_info()
        
        return {
            "status": "healthy",
            "vector_store": {
                "documents_count": collection_info.get('count', 0),
                "collection_name": collection_info.get('name', 'unknown')
            },
            "services": {
                "bedrock": "available",
                "embedding": "available",
                "vector_store": "available"
            }
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")