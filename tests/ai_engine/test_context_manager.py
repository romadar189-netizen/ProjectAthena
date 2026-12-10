
from ai_engine.context_manager import ContextManager

manager = ContextManager(max_messages=4)

history = [
    {"role": "user", "content": "Сообщение 1"},
    {"role": "assistant", "content": "Ответ 1"},
    {"role": "user", "content": "Сообщение 2"},
    {"role": "assistant", "content": "Ответ 2"},
    {"role": "user", "content": "Сообщение 3"},
    {"role": "assistant", "content": "Ответ 3"}
]

context = manager.get_context(history)

for message in context:
    print(message)
