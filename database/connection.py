"""
Database connection management.
Provides connection pooling and initialization.
"""

import sqlite3
from pathlib import Path
from typing import Optional
from config import config
from .models import create_schema


_connection: Optional[sqlite3.Connection] = None


def get_connection() -> sqlite3.Connection:
    """
    Get or create database connection.
    Uses singleton pattern for connection reuse.
    
    Returns:
        SQLite database connection
    """
    global _connection
    
    if _connection is None:
        db_path = Path(config.DATABASE_PATH)
        
        # Ensure parent directory exists
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Connect to database
        _connection = sqlite3.connect(
            str(db_path),
            check_same_thread=False  # Allow multi-threaded access
        )
        
        # Enable foreign key constraints
        _connection.execute("PRAGMA foreign_keys = ON")
        
        # Use Row factory for named column access
        _connection.row_factory = sqlite3.Row
    
    return _connection


def init_database() -> None:
    """
    Initialize database with schema and seed data.
    Safe to call multiple times - will not recreate existing tables.
    """
    conn = get_connection()
    create_schema(conn)
    
    # Seed initial prompt templates if database is empty
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM prompts")
    count = cursor.fetchone()[0]
    
    if count == 0:
        _seed_initial_prompts(conn)


def _seed_initial_prompts(conn: sqlite3.Connection) -> None:
    """Seed database with initial prompt templates."""
    from prompts.templates import get_initial_prompts
    from .models import PromptRepository
    
    repo = PromptRepository(conn)
    initial_prompts = get_initial_prompts()
    
    for prompt in initial_prompts:
        repo.create(prompt)
    
    print(f"✓ Seeded {len(initial_prompts)} initial prompt templates")


def close_connection() -> None:
    """Close database connection."""
    global _connection
    if _connection:
        _connection.close()
        _connection = None
