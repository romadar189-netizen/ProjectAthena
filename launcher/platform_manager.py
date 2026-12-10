
import platform
import sys


def get_platform() -> str:
    """Return the current operating system."""

    system = platform.system().lower()

    if system == "windows":
        return "windows"

    if system == "linux":
        return "linux"

    if system == "darwin":
        return "macos"

    return "unknown"


def is_frozen() -> bool:
    """Check whether the application is packaged."""

    return getattr(sys, "frozen", False)


def get_platform_info() -> dict:
    """Return platform information."""

    return {
        "system": get_platform(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "frozen": is_frozen(),
    }
