import json
import logging
from typing import List, Optional

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self):
        try:
            self.bedrock_runtime = boto3.client("bedrock-runtime")
            self.model_id = "amazon.titan-embed-text-v2:0"
            logger.info("Embedding service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize embedding service: {e}")
            raise

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for a single text using Amazon Titan Embedding Model
        """
        try:
            # Prepare the request body
            body = json.dumps(
                {"inputText": text, "dimensions": 1024, "normalize": True}
            )

            # Invoke the model
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=body,
                contentType="application/json",
                accept="application/json",
            )

            # Parse the response
            response_body = json.loads(response["body"].read())
            embedding = response_body.get("embedding")

            if embedding:
                logger.debug(
                    f"Generated embedding of length {len(embedding)} for text: {text[:50]}..."
                )
                return embedding
            else:
                logger.warning("No embedding found in response")
                return None

        except (BotoCoreError, ClientError) as e:
            logger.error(f"AWS Bedrock error generating embedding: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error generating embedding: {e}")
            return None

    def generate_embeddings_batch(
        self, texts: List[str]
    ) -> List[Optional[List[float]]]:
        """
        Generate embeddings for multiple texts
        """
        embeddings = []
        for text in texts:
            embedding = self.generate_embedding(text)
            embeddings.append(embedding)

        logger.info(
            f"Generated {len([e for e in embeddings if e is not None])} embeddings out of {len(texts)} texts"
        )
        return embeddings

    def generate_query_embedding(self, query: str) -> Optional[List[float]]:
        """
        Generate embedding for a query text - same as generate_embedding but with query-specific logging
        """
        logger.debug(f"Generating embedding for query: {query[:50]}...")
        return self.generate_embedding(query)
