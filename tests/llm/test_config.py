
from llm.config import (
    PROJECT_ROOT,
    LLAMA_SERVER_PATH,
    MODEL_PATH,
    LLM_API_URL
)


print("Project root:", PROJECT_ROOT)
print("Server:", LLAMA_SERVER_PATH)
print("Model:", MODEL_PATH)
print("API:", LLM_API_URL)

print("Server exists:", LLAMA_SERVER_PATH.exists())
print("Model exists:", MODEL_PATH.exists())
