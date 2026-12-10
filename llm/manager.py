
import os
import platform
import subprocess
import time

import httpx

from llm.config import (
    LLAMA_SERVER_PATH,
    MODEL_PATH,
    LLM_HOST,
    LLM_PORT,
    LLM_HEALTH_URL,
    CONTEXT_SIZE,
    GPU_LAYERS,
)


class LLMManager:

    def __init__(self):
        self.process = None

    def is_server_ready(self):
        try:
            response = httpx.get(
                LLM_HEALTH_URL,
                timeout=2.0
            )
            return response.status_code == 200

        except httpx.RequestError:
            return False

    def _prepare_environment(self):
        """Configure shared library paths for the current OS."""

        env = os.environ.copy()
        library_path = str(LLAMA_SERVER_PATH.parent)

        system = platform.system()

        if system == "Linux":
            variable = "LD_LIBRARY_PATH"
        elif system == "Windows":
            variable = "PATH"
        elif system == "Darwin":
            variable = "DYLD_LIBRARY_PATH"
        else:
            raise RuntimeError(
                f"Unsupported operating system: {system}"
            )

        existing_path = env.get(variable, "")

        if existing_path:
            library_path += os.pathsep + existing_path

        env[variable] = library_path

        return env

    def start(self):

        if self.is_server_ready():
            print("LLM server is already ready.")
            return

        if not LLAMA_SERVER_PATH.is_file():
            raise FileNotFoundError(
                f"LLM server executable not found: "
                f"{LLAMA_SERVER_PATH}"
            )

        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"LLM model not found: {MODEL_PATH}"
            )

        command = [
            str(LLAMA_SERVER_PATH),
            "-m", str(MODEL_PATH),
            "--host", LLM_HOST,
            "--port", str(LLM_PORT),
            "-c", str(CONTEXT_SIZE),
            "-ngl", str(GPU_LAYERS),
        ]

        env = self._prepare_environment()

        print("Starting LLM server...")
        print(f"Executable: {LLAMA_SERVER_PATH}")
        print(f"Model: {MODEL_PATH}")

        try:
            self.process = subprocess.Popen(
                command,
                env=env,
                cwd=str(LLAMA_SERVER_PATH.parent),
            )

        except OSError as error:
            self.process = None

            raise RuntimeError(
                f"Failed to start LLM server: {error}"
            ) from error

        print(f"LLM PID: {self.process.pid}")
        print(f"LLM command: {command}")

        timeout = 120
        start_time = time.monotonic()

        while time.monotonic() - start_time < timeout:

            return_code = self.process.poll()

            if return_code is not None:
                print(
                    f"LLM process exited with code: {return_code}"
                )

                self.process = None

                raise RuntimeError(
                    "LLM server process stopped unexpectedly. "
                    f"Exit code: {return_code}"
                )

            if self.is_server_ready():
                print("LLM server is ready.")
                return

            time.sleep(1)

        print("LLM server startup timed out.")

        self.stop()

        raise TimeoutError(
            "LLM server did not become ready in time."
        )

    def stop(self):

        if self.process is None:
            print("No managed LLM process.")
            return

        if self.process.poll() is not None:
            print("LLM server is already stopped.")
            self.process = None
            return

        print("Stopping LLM server...")

        self.process.terminate()

        try:
            self.process.wait(timeout=10)

        except subprocess.TimeoutExpired:
            print(
                "Graceful shutdown timed out. "
                "Killing process..."
            )

            self.process.kill()
            self.process.wait()

        self.process = None

        print("LLM server stopped.")


llm_manager = LLMManager()
