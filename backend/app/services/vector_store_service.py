import chromadb
import logging
import os
from typing import List, Optional, Dict, Any
from chromadb.config import Settings
from ..models import Document

logger = logging.getLogger(__name__)


class VectorStoreService:
    def __init__(self, persist_directory: str = "./chromadb"):
        try:
            # Initialize ChromaDB with persistence
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Create or get collection
            self.collection = self.client.get_or_create_collection(
                name="knowledge_base",
                metadata={"description": "RAG chatbot knowledge base"}
            )
            
            logger.info(f"Vector store initialized with {self.collection.count()} documents")
            
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise

    def add_documents(self, documents: List[Document]) -> bool:
        """
        Add documents to the vector store
        """
        try:
            ids = [doc.id for doc in documents]
            documents_content = [doc.content for doc in documents]
            embeddings = [doc.embedding for doc in documents if doc.embedding]
            metadatas = [doc.metadata or {} for doc in documents]
            
            if not embeddings or len(embeddings) != len(documents):
                logger.error("All documents must have embeddings")
                return False
            
            self.collection.add(
                ids=ids,
                documents=documents_content,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            logger.info(f"Added {len(documents)} documents to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            return False

    def similarity_search(
        self, 
        query_embedding: List[float], 
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Perform similarity search in the vector store
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i]
                })
            
            logger.debug(f"Found {len(formatted_results)} similar documents")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error performing similarity search: {e}")
            return []

    def search_by_text(self, query_text: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search using text query (requires embeddings to be generated externally)
        This is a placeholder - in practice, you'd generate embeddings first
        """
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i]
                })
            
            logger.debug(f"Found {len(formatted_results)} similar documents for query: {query_text[:50]}...")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching by text: {e}")
            return []

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection
        """
        try:
            return {
                'count': self.collection.count(),
                'name': self.collection.name,
                'metadata': self.collection.metadata
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {}

    def reset_collection(self) -> bool:
        """
        Reset/clear the collection
        """
        try:
            self.client.delete_collection(name="knowledge_base")
            self.collection = self.client.create_collection(
                name="knowledge_base",
                metadata={"description": "RAG chatbot knowledge base"}
            )
            logger.info("Collection reset successfully")
            return True
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False