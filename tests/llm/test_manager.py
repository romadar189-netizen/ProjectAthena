
from llm.manager import LLMManager


manager = LLMManager()

print("Server ready:", manager.is_server_ready())

manager.start()

print("Server ready:", manager.is_server_ready())

manager.stop()

print("Server ready:", manager.is_server_ready())
