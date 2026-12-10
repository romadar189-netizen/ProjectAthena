
import os
import platform
import sys
from pathlib import Path


APP_NAME = "Athena"


def get_project_root() -> Path:
    """Return the application root directory."""

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent.parent


def get_models_dir() -> Path:
    return get_project_root() / "models"


def get_user_data_dir() -> Path:
    """Return the user data directory."""

    if platform.system() == "Windows":
        base = Path(os.environ["LOCALAPPDATA"])
    else:
        base = Path(
            os.environ.get(
                "XDG_DATA_HOME",
                Path.home() / ".local" / "share"
            )
        )

    return base / APP_NAME.lower()


def get_config_dir() -> Path:
    """Return the user configuration directory."""

    if platform.system() == "Windows":
        base = Path(os.environ["APPDATA"])
    else:
        base = Path(
            os.environ.get(
                "XDG_CONFIG_HOME",
                Path.home() / ".config"
            )
        )

    return base / APP_NAME.lower()


def get_cache_dir() -> Path:
    """Return the user cache directory."""

    if platform.system() == "Windows":
        base = Path(os.environ["LOCALAPPDATA"])
    else:
        base = Path(
            os.environ.get(
                "XDG_CACHE_HOME",
                Path.home() / ".cache"
            )
        )

    return base / APP_NAME.lower()


def get_database_path() -> Path:
    return get_user_data_dir() / "conversations.db"


def initialize_user_directories() -> None:
    """Create required user directories."""

    get_user_data_dir().mkdir(parents=True, exist_ok=True)
    get_config_dir().mkdir(parents=True, exist_ok=True)
    get_cache_dir().mkdir(parents=True, exist_ok=True)

def get_embedding_model_dir() -> Path:
    return (
        get_models_dir()
        / "embeddings"
        / "paraphrase-multilingual-MiniLM-L12-v2"
    )
