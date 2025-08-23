#!/usr/bin/env python3
"""
Knowledge Base Initialization Script

This script processes documents in the knowledge_base/documents directory,
generates embeddings using AWS Bedrock Titan, and stores them in ChromaDB.
"""

import asyncio
import logging
import os
import uuid
from pathlib import Path
from typing import List

from models import Document
from services.embedding_service import EmbeddingService
from services.vector_store_service import VectorStoreService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_documents_from_directory(directory_path: str) -> List[str]:
    """
    Load text documents from the specified directory
    """
    documents = []
    directory = Path(directory_path)

    if not directory.exists():
        logger.error(f"Directory {directory_path} does not exist")
        return documents

    # Supported file extensions
    supported_extensions = {".md", ".txt", ".py", ".js", ".json", ".yaml", ".yml"}

    for file_path in directory.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    if content.strip():  # Only add non-empty documents
                        documents.append(
                            {
                                "content": content,
                                "filename": file_path.name,
                                "path": str(file_path),
                                "size": len(content),
                            }
                        )
                        logger.info(
                            f"Loaded document: {file_path.name} ({len(content)} characters)"
                        )
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")

    logger.info(f"Loaded {len(documents)} documents from {directory_path}")
    return documents


def chunk_document(
    content: str, chunk_size: int = 1000, overlap: int = 200
) -> List[str]:
    """
    Split a document into overlapping chunks
    """
    if len(content) <= chunk_size:
        return [content]

    chunks = []
    start = 0

    while start < len(content):
        end = start + chunk_size

        # Try to break at a sentence or paragraph boundary
        if end < len(content):
            # Look for sentence endings
            for i in range(end, max(start + chunk_size - 200, start), -1):
                if content[i - 1] in ".!?\n":
                    end = i
                    break

        chunk = content[start:end].strip()
        if chunk:
            chunks.append(chunk)

        start = end - overlap

    return chunks


async def initialize_knowledge_base():
    """
    Initialize the knowledge base by processing documents and creating embeddings
    """
    logger.info("Starting knowledge base initialization...")

    # Initialize services
    try:
        embedding_service = EmbeddingService()
        vector_store_service = VectorStoreService()
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        return False

    # Load documents
    knowledge_base_path = os.path.join(
        os.path.dirname(__file__), "..", "knowledge_base", "documents"
    )
    raw_documents = load_documents_from_directory(knowledge_base_path)

    if not raw_documents:
        logger.warning("No documents found to process")
        return False

    # Process documents into chunks
    all_documents = []

    for doc in raw_documents:
        logger.info(f"Processing document: {doc['filename']}")

        # Chunk the document
        chunks = chunk_document(doc["content"])
        logger.info(f"Created {len(chunks)} chunks for {doc['filename']}")

        # Create Document objects for each chunk
        for i, chunk in enumerate(chunks):
            # Generate embedding for the chunk
            logger.info(
                f"Generating embedding for chunk {i+1}/{len(chunks)} of {doc['filename']}"
            )
            embedding = embedding_service.generate_embedding(chunk)

            if embedding:
                document = Document(
                    id=str(uuid.uuid4()),
                    content=chunk,
                    metadata={
                        "filename": doc["filename"],
                        "path": doc["path"],
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "source_size": doc["size"],
                    },
                    embedding=embedding,
                )
                all_documents.append(document)
            else:
                logger.warning(
                    f"Failed to generate embedding for chunk {i+1} of {doc['filename']}"
                )

    if not all_documents:
        logger.error("No documents were successfully processed")
        return False

    # Store documents in vector database
    logger.info(f"Storing {len(all_documents)} document chunks in vector database...")

    # Clear existing collection
    logger.info("Clearing existing vector store...")
    vector_store_service.reset_collection()

    # Add documents in batches
    batch_size = 10
    for i in range(0, len(all_documents), batch_size):
        batch = all_documents[i : i + batch_size]
        logger.info(
            f"Adding batch {i//batch_size + 1}/{(len(all_documents)-1)//batch_size + 1}"
        )

        success = vector_store_service.add_documents(batch)
        if not success:
            logger.error(f"Failed to add batch {i//batch_size + 1}")
            return False

    # Verify the knowledge base
    collection_info = vector_store_service.get_collection_info()
    logger.info("Knowledge base initialized successfully!")
    logger.info(f"Total documents in vector store: {collection_info.get('count', 0)}")

    return True


def main():
    """
    Main function to run the knowledge base initialization
    """
    try:
        success = asyncio.run(initialize_knowledge_base())
        if success:
            logger.info("✅ Knowledge base initialization completed successfully!")
            return 0
        else:
            logger.error("❌ Knowledge base initialization failed!")
            return 1
    except KeyboardInterrupt:
        logger.info("Knowledge base initialization interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error during initialization: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
