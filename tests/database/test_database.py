import sqlite3
from database.database import (
    create_tables,
    create_conversation,
    save_message,
    get_conversation_history
)

create_tables()

conversation_id = "test_sqlite"


connection = sqlite3.connect("database/conversations.db")

connection.execute(
    "DELETE FROM messages WHERE conversation_id = ?",
    ("test_sqlite",)
)

connection.execute(
    "DELETE FROM conversations WHERE conversation_id = ?",
    ("test_sqlite",)
)

connection.commit()
connection.close()

create_conversation(conversation_id)

save_message(conversation_id, "user", "Привет, Athena!")
save_message(conversation_id, "assistant", "Привет! Чем могу помочь?")

history = get_conversation_history(conversation_id)

for message in history:
    print(message)
