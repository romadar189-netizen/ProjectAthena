
import sqlite3

from pathlib import Path


class MemoryManager:

    def __init__(self, database_path="database/conversations.db"):
        self.database_path = Path(database_path)

    def _connect(self):
        return sqlite3.connect(self.database_path)

    def initialize(self):

        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    conversation_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(memories)"
                ).fetchall()
            }

            if "user_id" not in columns:

                connection.execute(
                    "ALTER TABLE memories ADD COLUMN user_id TEXT"
                )

                connection.execute("""
                    UPDATE memories
                    SET user_id = 'default'
                    WHERE user_id IS NULL
                """)

            if "importance" not in columns:
                connection.execute("""
                    ALTER TABLE memories
                    ADD COLUMN importance INTEGER NOT NULL DEFAULT 3
                """)

            if "last_accessed" not in columns:
                connection.execute("""
                    ALTER TABLE memories
                    ADD COLUMN last_accessed TIMESTAMP
                """)

            if "access_count" not in columns:
                connection.execute("""
                    ALTER TABLE memories
                    ADD COLUMN access_count INTEGER NOT NULL DEFAULT 0
                """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_memories_user_id
                ON memories(user_id)
            """)

    def save_memory(
        self,
        user_id: str,
        conversation_id: str,
        content: str,
        importance: int = 3
    ):

        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")

        if not conversation_id or not conversation_id.strip():
            raise ValueError("Conversation ID cannot be empty")

        if not content or not content.strip():
            raise ValueError("Memory content cannot be empty")

        if not isinstance(importance, int) or not 1 <= importance <= 5:
            raise ValueError("Importance must be between 1 and 5")

        with self._connect() as connection:

            connection.execute(
                """
                INSERT INTO memories (
                    user_id,
                    conversation_id,
                    content,
                    importance
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id.strip(),
                    conversation_id.strip(),
                    content.strip(),
                    importance
                )
            )

    def get_memories(
        self,
        user_id: str,
        limit: int = 20
    ):

        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        with self._connect() as connection:

            cursor = connection.execute(
                """
                SELECT id, conversation_id, content, created_at,
                       importance, last_accessed, access_count
                FROM memories
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id.strip(), limit)
            )

            rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "conversation_id": row[1],
                "content": row[2],
                "created_at": row[3],
                "importance": row[4],
                "last_accessed": row[5],
                "access_count": row[6]
            }
            for row in reversed(rows)
        ]

    def get_relevant_memories(
        self,
        user_id: str,
        limit: int = 10
    ):

        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        with self._connect() as connection:

            cursor = connection.execute(
                """
                SELECT id, conversation_id, content, created_at,
                       importance, last_accessed, access_count
                FROM memories
                WHERE user_id = ?
                ORDER BY importance DESC,
                         COALESCE(last_accessed, created_at) DESC,
                         access_count DESC,
                         id DESC
                LIMIT ?
                """,
                (user_id.strip(), limit)
            )

            rows = cursor.fetchall()

            memory_ids = [row[0] for row in rows]

            if memory_ids:

                placeholders = ",".join("?" for _ in memory_ids)

                connection.execute(
                    f"""
                    UPDATE memories
                    SET last_accessed = CURRENT_TIMESTAMP,
                        access_count = access_count + 1
                    WHERE user_id = ?
                    AND id IN ({placeholders})
                    """,
                    [user_id.strip(), *memory_ids]
                )

        return [
            {
                "id": row[0],
                "conversation_id": row[1],
                "content": row[2],
                "created_at": row[3],
                "importance": row[4],
                "last_accessed": row[5],
                "access_count": row[6] + 1
            }
            for row in rows
        ]

    def update_memory(
        self,
        memory_id: int,
        user_id: str,
        content: str,
        importance: int | None = None
    ):

        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")

        if not content or not content.strip():
            raise ValueError("Memory content cannot be empty")

        if importance is not None:
            if not isinstance(importance, int) or not 1 <= importance <= 5:
                raise ValueError("Importance must be between 1 and 5")

        with self._connect() as connection:

            if importance is None:

                cursor = connection.execute(
                    """
                    UPDATE memories
                    SET content = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        content.strip(),
                        memory_id,
                        user_id.strip()
                    )
                )

            else:

                cursor = connection.execute(
                    """
                    UPDATE memories
                    SET content = ?, importance = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        content.strip(),
                        importance,
                        memory_id,
                        user_id.strip()
                    )
                )

            return cursor.rowcount > 0

    def delete_memory(
        self,
        memory_id: int,
        user_id: str
    ):

        with self._connect() as connection:

            cursor = connection.execute(
                """
                DELETE FROM memories
                WHERE id = ? AND user_id = ?
                """,
                (memory_id, user_id)
            )

            return cursor.rowcount > 0
