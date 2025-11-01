"""
MongoDB Service for Chat History and Sessions
"""
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import PyMongoError
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
from config import settings
from models import ChatMessage, SessionDocument, ConversationDocument


class MongoDBService:
    """Async MongoDB service for managing sessions and conversations"""

    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None
        self.sessions = None
        self.conversations = None

    async def connect(self):
        """Connect to MongoDB"""
        try:
            self.client = AsyncIOMotorClient(settings.mongodb_uri)
            self.db = self.client[settings.mongodb_database]
            self.sessions = self.db[settings.mongodb_sessions_collection]
            self.conversations = self.db[settings.mongodb_conversations_collection]

            # Create indexes
            await self.sessions.create_index("session_id", unique=True)
            await self.conversations.create_index("session_id")
            await self.conversations.create_index("created_at")

            print("✅ Connected to MongoDB")
        except PyMongoError as e:
            print(f"❌ MongoDB connection failed: {e}")
            raise

    async def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()

    async def create_session(self, user_id: str = "default_user") -> str:
        """Create a new session"""
        session_id = str(uuid.uuid4())
        now = datetime.utcnow()

        session_doc = {
            "session_id": session_id,
            "user_id": user_id,
            "started_at": now,
            "last_active_at": now,
            "active_goal_ids": [],
            "preferred_currency": settings.default_currency,
            "llm_provider": settings.llm_provider,
            "model": "gemini-pro" if settings.llm_provider == "gemini" else "grok-beta"
        }

        await self.sessions.insert_one(session_doc)
        return session_id

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session by ID"""
        return await self.sessions.find_one({"session_id": session_id})

    async def update_session_activity(self, session_id: str):
        """Update last active timestamp"""
        await self.sessions.update_one(
            {"session_id": session_id},
            {"$set": {"last_active_at": datetime.utcnow()}}
        )

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        tool_calls: Optional[List[Dict[str, Any]]] = None,
        tool_results: Optional[List[Dict[str, Any]]] = None
    ):
        """Add a message to the conversation"""
        message = {
            "role": role,
            "content": content,
            "tool_calls": tool_calls,
            "tool_results": tool_results,
            "timestamp": datetime.utcnow()
        }

        # Find existing conversation or create new
        conversation = await self.conversations.find_one(
            {"session_id": session_id}
        )

        if conversation:
            await self.conversations.update_one(
                {"session_id": session_id},
                {
                    "$push": {"messages": message},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
        else:
            conversation_doc = {
                "conversation_id": str(uuid.uuid4()),
                "session_id": session_id,
                "messages": [message],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "summary": None,
                "pinned_insights": []
            }
            await self.conversations.insert_one(conversation_doc)

        # Update session activity
        await self.update_session_activity(session_id)

    async def get_conversation_history(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        conversation = await self.conversations.find_one(
            {"session_id": session_id}
        )

        if not conversation:
            return []

        messages = conversation.get("messages", [])

        if limit:
            messages = messages[-limit:]

        return messages

    async def get_formatted_history(
        self,
        session_id: str,
        limit: int = 10
    ) -> List[Dict[str, str]]:
        """Get formatted conversation history for LLM context"""
        messages = await self.get_conversation_history(session_id, limit)

        formatted = []
        for msg in messages:
            formatted.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        return formatted

    async def update_summary(self, session_id: str, summary: str):
        """Update conversation summary"""
        await self.conversations.update_one(
            {"session_id": session_id},
            {"$set": {"summary": summary}}
        )

    async def add_pinned_insight(self, session_id: str, insight: str):
        """Add a pinned insight"""
        await self.conversations.update_one(
            {"session_id": session_id},
            {"$push": {"pinned_insights": insight}}
        )

    async def get_all_sessions(self, user_id: str = "default_user") -> List[Dict[str, Any]]:
        """Get all sessions for a user"""
        cursor = self.sessions.find({"user_id": user_id}).sort("last_active_at", -1)
        return await cursor.to_list(length=100)

    async def delete_session(self, session_id: str):
        """Delete a session and its conversations"""
        await self.sessions.delete_one({"session_id": session_id})
        await self.conversations.delete_one({"session_id": session_id})


# Singleton instance
mongo_service = MongoDBService()
