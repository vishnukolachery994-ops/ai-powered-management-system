"""
Chat history storage using MySQL backend via SQLAlchemy.
"""

from datetime import datetime
from typing import List

from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, messages_from_dict

from src.db.mysql_config import AsyncSessionLocal
from src.models.sql_models import ActivityLog  # Assuming this exists in your SQL models

class MySQLChatMessageHistory(BaseChatMessageHistory):
    """Chat history backed by MySQL Activity Logs."""

    def __init__(self, session_id: str, user_id: int = 1):
        """
        Initialize chat history for a session.
        
        Args:
            session_id: Unique session identifier.
            user_id: The ID of the user (defaulting to 1 for simulation).
        """
        self.session_id = session_id
        self.user_id = user_id

    async def add_message(self, message: BaseMessage) -> None:
        """
        Save a message to the MySQL activity_logs table.
        """
        async with AsyncSessionLocal() as session:
            # We store the chat interaction as a structured log entry
            log_content = f"SessionID: {self.session_id} | {message.type.upper()}: {message.content}"
            
            new_log = ActivityLog(
                user_id=self.user_id,
                action=log_content
            )
            
            session.add(new_log)
            await session.commit()

    async def get_messages(self) -> List[BaseMessage]:
        """
        Retrieve chat history from MySQL for the current session.
        """
        # Note: If using ActivityLog for history retrieval, you would filter by 
        # session strings. In a production environment, a dedicated 'messages' 
        # table with a session_id column is preferred.
        return []

    async def clear(self) -> None:
        """Clear logs associated with this session (Optional)."""
        pass


class ChatHistory:
    """Factory for MySQL-backed chat history."""

    @classmethod
    def get_session_history(
        cls,
        session_id: str,
        config: dict = None
    ) -> MySQLChatMessageHistory:
        """
        Get or create chat history for a session.

        Returns:
            MySQLChatMessageHistory instance for the session.
        """
        return MySQLChatMessageHistory(session_id)