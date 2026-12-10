
import sqlite3

from contextlib import contextmanager


DATABASE_PATH = "database/conversations.db"


@contextmanager
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_tables():

    with get_connection() as connection:

        # Users

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Conversations

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL DEFAULT 'default',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations (conversation_id)
            )
        """)

        # Migration for existing databases

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        }

        if "user_id" not in columns:

            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN user_id TEXT NOT NULL DEFAULT 'default'
            """)

        # Indexes

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_user_id
            ON conversations(user_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
            ON messages(conversation_id)
        """)


# Validation

def _validate_identifier(value, name):

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} cannot be empty")

    return value.strip()


# Users

def create_user(username: str, password_hash: str) -> int:

    username = _validate_identifier(username, "Username")

    if not isinstance(password_hash, str) or not password_hash:
        raise ValueError("Password hash cannot be empty")

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO users (
                username,
                password_hash
            )
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        return cursor.lastrowid


def get_user_by_username(username: str):

    username = _validate_identifier(username, "Username")

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT id, username, password_hash
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        return dict(row) if row else None


def get_user_by_id(user_id: int):

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT id, username
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        return dict(row) if row else None


# Conversation ownership

def _ensure_conversation_owner(
    connection,
    conversation_id,
    user_id
):

    conversation = connection.execute(
        """
        SELECT 1
        FROM conversations
        WHERE conversation_id = ? AND user_id = ?
        """,
        (conversation_id, user_id)
    ).fetchone()

    if conversation is None:
        raise PermissionError(
            "Conversation does not exist or access is denied"
        )


# Conversations

def create_conversation(
    conversation_id: str,
    user_id: str = "default"
):

    conversation_id = _validate_identifier(
        conversation_id,
        "Conversation ID"
    )

    user_id = _validate_identifier(
        user_id,
        "User ID"
    )

    with get_connection() as connection:

        connection.execute(
            """
            INSERT OR IGNORE INTO conversations (
                conversation_id,
                user_id
            )
            VALUES (?, ?)
            """,
            (conversation_id, user_id)
        )

        _ensure_conversation_owner(
            connection,
            conversation_id,
            user_id
        )


def save_message(
    conversation_id: str,
    role: str,
    content: str,
    user_id: str = "default"
):

    conversation_id = _validate_identifier(
        conversation_id,
        "Conversation ID"
    )

    user_id = _validate_identifier(
        user_id,
        "User ID"
    )

    if role not in {"user", "assistant", "system"}:
        raise ValueError("Invalid message role")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Message content cannot be empty")

    with get_connection() as connection:

        _ensure_conversation_owner(
            connection,
            conversation_id,
            user_id
        )

        connection.execute(
            """
            INSERT INTO messages (
                conversation_id,
                role,
                content
            )
            VALUES (?, ?, ?)
            """,
            (
                conversation_id,
                role,
                content.strip()
            )
        )


def get_conversation_history(
    conversation_id: str,
    user_id: str = "default"
):

    conversation_id = _validate_identifier(
        conversation_id,
        "Conversation ID"
    )

    user_id = _validate_identifier(
        user_id,
        "User ID"
    )

    with get_connection() as connection:

        _ensure_conversation_owner(
            connection,
            conversation_id,
            user_id
        )

        cursor = connection.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]


def get_conversations(
    user_id: str,
    limit: int = 50
):

    user_id = _validate_identifier(
        user_id,
        "User ID"
    )

    if limit <= 0:
        raise ValueError("Limit must be greater than zero")

    with get_connection() as connection:

        cursor = connection.execute(
            """
            SELECT
                c.conversation_id,
                c.created_at,
                COUNT(m.id) AS message_count,
                MAX(m.created_at) AS last_message_at
            FROM conversations c
            LEFT JOIN messages m
                ON c.conversation_id = m.conversation_id
            WHERE c.user_id = ?
            GROUP BY c.id
            ORDER BY COALESCE(MAX(m.id), 0) DESC, c.id DESC
            LIMIT ?
            """,
            (user_id, limit)
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]


def delete_conversation(
    conversation_id: str,
    user_id: str
):

    conversation_id = _validate_identifier(
        conversation_id,
        "Conversation ID"
    )

    user_id = _validate_identifier(
        user_id,
        "User ID"
    )

    with get_connection() as connection:

        _ensure_conversation_owner(
            connection,
            conversation_id,
            user_id
        )

        connection.execute(
            """
            DELETE FROM messages
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        )

        connection.execute(
            """
            DELETE FROM conversations
            WHERE conversation_id = ? AND user_id = ?
            """,
            (conversation_id, user_id)
        )

        return True
