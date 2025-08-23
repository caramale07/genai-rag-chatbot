from typing import List, Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    max_tokens: Optional[int] = 1000
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.9


class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[str]] = None


class Document(BaseModel):
    id: str
    content: str
    metadata: Optional[dict] = None
    embedding: Optional[List[float]] = None
