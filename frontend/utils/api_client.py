import requests
import json
import os
import logging
from typing import Generator, Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class APIClient:
    def __init__(self):
        self.base_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        self.session = requests.Session()
        logger.info(f"API Client initialized with base URL: {self.base_url}")

    def health_check(self) -> Dict[str, Any]:
        """
        Check if the backend is healthy
        """
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}

    def send_chat_message(
        self,
        message: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> Optional[str]:
        """
        Send a chat message and get a complete response
        """
        try:
            payload = {
                "message": message,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": top_p
            }
            
            response = self.session.post(
                f"{self.base_url}/chat/",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("response")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending chat message: {e}")
            return None

    def stream_chat_message(
        self,
        message: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> Generator[str, None, None]:
        """
        Send a chat message and get a streaming response
        """
        try:
            payload = {
                "message": message,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": top_p
            }
            
            with self.session.post(
                f"{self.base_url}/chat/stream",
                json=payload,
                stream=True,
                timeout=60
            ) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        line = line.decode('utf-8')
                        if line.startswith('data: '):
                            try:
                                data = json.loads(line[6:])  # Remove 'data: ' prefix
                                
                                if 'chunk' in data:
                                    yield data['chunk']
                                elif 'done' in data and data['done']:
                                    break
                                elif 'error' in data:
                                    logger.error(f"Streaming error: {data['error']}")
                                    yield f"Error: {data['error']}"
                                    break
                                    
                            except json.JSONDecodeError:
                                continue
                                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error streaming chat message: {e}")
            yield f"Connection error: {str(e)}"

    def get_chat_health(self) -> Dict[str, Any]:
        """
        Check chat service health
        """
        try:
            response = self.session.get(f"{self.base_url}/chat/health", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Chat health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}


# Singleton instance
api_client = APIClient()