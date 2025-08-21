import boto3
import json
import logging
from typing import AsyncGenerator, Dict, Any
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger(__name__)


class BedrockService:
    def __init__(self):
        try:
            self.bedrock_runtime = boto3.client('bedrock-runtime')
            logger.info("Bedrock client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {e}")
            raise

    async def stream_chat_completion(
        self,
        message: str,
        context: str = "",
        model_id: str = "anthropic.claude-3-haiku-20240307-v1:0",
        max_tokens: int = 1000,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> AsyncGenerator[str, None]:
        """
        Generate streaming chat completion using AWS Bedrock
        """
        try:
            # Construct the prompt with context if provided
            if context:
                prompt = f"""Human: Based on the following context, please answer the question.

Context:
{context}

Question: {message}

Assistant:"""
            else:
                prompt = f"""Human: {message}

Assistant:"""

            # Prepare request body for Claude model
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": top_p,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })

            # Invoke Bedrock streaming
            response = self.bedrock_runtime.invoke_model_with_response_stream(
                modelId=model_id,
                body=body,
                contentType="application/json",
                accept="application/json"
            )

            # Process streaming response
            for event in response['body']:
                chunk = json.loads(event['chunk']['bytes'])
                if chunk['type'] == 'content_block_delta':
                    if 'delta' in chunk and 'text' in chunk['delta']:
                        yield chunk['delta']['text']
                elif chunk['type'] == 'message_stop':
                    break

        except (BotoCoreError, ClientError) as e:
            logger.error(f"AWS Bedrock error: {e}")
            yield f"Error: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error in stream_chat_completion: {e}")
            yield f"Unexpected error: {str(e)}"

    async def generate_response(
        self,
        message: str,
        context: str = "",
        model_id: str = "anthropic.claude-3-haiku-20240307-v1:0",
        max_tokens: int = 1000,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> str:
        """
        Generate a complete (non-streaming) response using AWS Bedrock
        """
        response_text = ""
        async for chunk in self.stream_chat_completion(
            message, context, model_id, max_tokens, temperature, top_p
        ):
            response_text += chunk
        return response_text