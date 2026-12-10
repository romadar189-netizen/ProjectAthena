
from ai_engine.prompt_manager import PromptManager

prompt_manager = PromptManager()

history = [
    {"role": "user", "content": "Привет!"},
    {"role": "assistant", "content": "Привет! Чем могу помочь?"}
]

messages = prompt_manager.build_messages(
    history,
    "Как тебя зовут?"
)

for message in messages:
    print(message)
