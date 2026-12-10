
import platform

from launcher.app_paths import (
    get_project_root,
    get_models_dir,
)


# Project paths

PROJECT_ROOT = get_project_root()

MODELS_DIR = get_models_dir()


# llama.cpp executable

SYSTEM = platform.system()

if SYSTEM == "Windows":
    LLAMA_SERVER_NAME = "llama-server.exe"
elif SYSTEM == "Linux":
    LLAMA_SERVER_NAME = "llama-server"
elif SYSTEM == "Darwin":
    LLAMA_SERVER_NAME = "llama-server"
else:
    raise RuntimeError(
        f"Unsupported operating system: {SYSTEM}"
    )


LLAMA_SERVER_PATH = (
    PROJECT_ROOT
    / "llama.cpp"
    / "build"
    / "bin"
    / LLAMA_SERVER_NAME
)


# Model path

MODEL_PATH = (
    MODELS_DIR
    / "Qwen3-1.7B-Q4_K_M.gguf"
)


# Server settings

LLM_HOST = "127.0.0.1"
LLM_PORT = 8080

LLM_URL = f"http://{LLM_HOST}:{LLM_PORT}"

LLM_API_URL = f"{LLM_URL}/v1/chat/completions"

LLM_HEALTH_URL = f"{LLM_URL}/health"


# Model settings

CONTEXT_SIZE = 2048
GPU_LAYERS = 0
