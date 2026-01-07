"""
Database models and schema for Scripter application.

Schema Design:
- prompts: Stores versioned system prompts with conversation type mapping
- conversations: Stores conversation history for reference
- responses: Stores generated responses linked to conversations
"""

import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass


@dataclass
class Prompt:
    """Prompt template model."""
    id: Optional[int] = None
    name: str = ""
    conversation_type: str = ""
    template: str = ""
    version: int = 1
    is_active: bool = True
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    description: Optional[str] = None


@dataclass
class Conversation:
    """Conversation model."""
    id: Optional[int] = None
    conversation_type: str = ""
    context: str = ""
    what_they_said: str = ""
    what_you_said: Optional[str] = None
    desired_outcome: str = ""
    created_at: Optional[str] = None


@dataclass
class Response:
    """Generated response model."""
    id: Optional[int] = None
    conversation_id: int = 0
    tone: str = ""
    response_text: str = ""
    explanation: str = ""
    prompt_used: Optional[str] = None
    model_used: Optional[str] = None
    created_at: Optional[str] = None


# SQL Schema Definitions
CREATE_PROMPTS_TABLE = """
CREATE TABLE IF NOT EXISTS prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    conversation_type TEXT NOT NULL,
    template TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    UNIQUE(name, version)
);
"""

CREATE_CONVERSATIONS_TABLE = """
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_type TEXT NOT NULL,
    context TEXT NOT NULL,
    what_they_said TEXT NOT NULL,
    what_you_said TEXT,
    desired_outcome TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_RESPONSES_TABLE = """
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    tone TEXT NOT NULL,
    response_text TEXT NOT NULL,
    explanation TEXT NOT NULL,
    prompt_used TEXT,
    model_used TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
"""

# Indexes for performance
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_prompts_type ON prompts(conversation_type, is_active);",
    "CREATE INDEX IF NOT EXISTS idx_prompts_active ON prompts(is_active);",
    "CREATE INDEX IF NOT EXISTS idx_conversations_type ON conversations(conversation_type);",
    "CREATE INDEX IF NOT EXISTS idx_conversations_date ON conversations(created_at);",
    "CREATE INDEX IF NOT EXISTS idx_responses_conversation ON responses(conversation_id);",
]


def create_schema(conn: sqlite3.Connection) -> None:
    """
    Create database schema with all tables and indexes.
    
    Args:
        conn: SQLite database connection
    """
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute(CREATE_PROMPTS_TABLE)
    cursor.execute(CREATE_CONVERSATIONS_TABLE)
    cursor.execute(CREATE_RESPONSES_TABLE)
    
    # Create indexes
    for index_sql in CREATE_INDEXES:
        cursor.execute(index_sql)
    
    conn.commit()


class PromptRepository:
    """Repository for prompt operations."""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def create(self, prompt: Prompt) -> int:
        """Create a new prompt."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO prompts (name, conversation_type, template, version, is_active, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            prompt.name,
            prompt.conversation_type,
            prompt.template,
            prompt.version,
            prompt.is_active,
            prompt.description
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_by_id(self, prompt_id: int) -> Optional[Prompt]:
        """Get prompt by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM prompts WHERE id = ?", (prompt_id,))
        row = cursor.fetchone()
        return self._row_to_prompt(row) if row else None
    
    def get_active_by_type(self, conversation_type: str) -> Optional[Prompt]:
        """Get active prompt for conversation type."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM prompts 
            WHERE conversation_type = ? AND is_active = 1
            ORDER BY version DESC
            LIMIT 1
        """, (conversation_type,))
        row = cursor.fetchone()
        return self._row_to_prompt(row) if row else None
    
    def get_all_active(self) -> List[Prompt]:
        """Get all active prompts."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM prompts 
            WHERE is_active = 1
            ORDER BY conversation_type, version DESC
        """)
        return [self._row_to_prompt(row) for row in cursor.fetchall()]
    
    def get_versions(self, name: str) -> List[Prompt]:
        """Get all versions of a prompt by name."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM prompts 
            WHERE name = ?
            ORDER BY version DESC
        """, (name,))
        return [self._row_to_prompt(row) for row in cursor.fetchall()]
    
    def update(self, prompt: Prompt) -> None:
        """Update existing prompt."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE prompts 
            SET template = ?, is_active = ?, description = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (prompt.template, prompt.is_active, prompt.description, prompt.id))
        self.conn.commit()
    
    def deactivate(self, prompt_id: int) -> None:
        """Deactivate a prompt."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE prompts 
            SET is_active = 0, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (prompt_id,))
        self.conn.commit()
    
    @staticmethod
    def _row_to_prompt(row: tuple) -> Prompt:
        """Convert database row to Prompt object."""
        return Prompt(
            id=row[0],
            name=row[1],
            conversation_type=row[2],
            template=row[3],
            version=row[4],
            is_active=bool(row[5]),
            created_at=row[6],
            updated_at=row[7],
            description=row[8]
        )


class ConversationRepository:
    """Repository for conversation operations."""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def create(self, conversation: Conversation) -> int:
        """Create a new conversation."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO conversations 
            (conversation_type, context, what_they_said, what_you_said, desired_outcome)
            VALUES (?, ?, ?, ?, ?)
        """, (
            conversation.conversation_type,
            conversation.context,
            conversation.what_they_said,
            conversation.what_you_said,
            conversation.desired_outcome
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_by_id(self, conversation_id: int) -> Optional[Conversation]:
        """Get conversation by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM conversations WHERE id = ?", (conversation_id,))
        row = cursor.fetchone()
        return self._row_to_conversation(row) if row else None
    
    def get_recent(self, limit: int = 10) -> List[Conversation]:
        """Get recent conversations."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM conversations 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        return [self._row_to_conversation(row) for row in cursor.fetchall()]
    
    def get_by_type(self, conversation_type: str, limit: int = 10) -> List[Conversation]:
        """Get conversations by type."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM conversations 
            WHERE conversation_type = ?
            ORDER BY created_at DESC 
            LIMIT ?
        """, (conversation_type, limit))
        return [self._row_to_conversation(row) for row in cursor.fetchall()]
    
    @staticmethod
    def _row_to_conversation(row: tuple) -> Conversation:
        """Convert database row to Conversation object."""
        return Conversation(
            id=row[0],
            conversation_type=row[1],
            context=row[2],
            what_they_said=row[3],
            what_you_said=row[4],
            desired_outcome=row[5],
            created_at=row[6]
        )


class ResponseRepository:
    """Repository for response operations."""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def create(self, response: Response) -> int:
        """Create a new response."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO responses 
            (conversation_id, tone, response_text, explanation, prompt_used, model_used)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            response.conversation_id,
            response.tone,
            response.response_text,
            response.explanation,
            response.prompt_used,
            response.model_used
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_by_conversation(self, conversation_id: int) -> List[Response]:
        """Get all responses for a conversation."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM responses 
            WHERE conversation_id = ?
            ORDER BY created_at DESC
        """, (conversation_id,))
        return [self._row_to_response(row) for row in cursor.fetchall()]
    
    @staticmethod
    def _row_to_response(row: tuple) -> Response:
        """Convert database row to Response object."""
        return Response(
            id=row[0],
            conversation_id=row[1],
            tone=row[2],
            response_text=row[3],
            explanation=row[4],
            prompt_used=row[5],
            model_used=row[6],
            created_at=row[7]
        )
