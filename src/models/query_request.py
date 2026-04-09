"""
Updated Query request model for JWT-enabled RAG.
"""

from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    """Request model for RAG queries with user context."""

    query: str = Field(..., example="How do I complete my assigned tasks?")
    
    # Optional: Keep session_id if you want to support multiple chat 
    # histories for the same logged-in user.
    session_id: Optional[str] = Field(None, description="Unique thread ID for chat history.")

    # Note: user_id and roles should NOT be sent in the request body.
    # They will be extracted from the JWT token in the API header.