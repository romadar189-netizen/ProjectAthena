
import pytest

from fastapi.testclient import TestClient
import httpx
import main


async def fake_generate_response(
    user_message: str,
    conversation_id: str
):
    return {
        "answer": f"Test response to: {user_message}",
        "sources": [
            {
                "source": "test.txt",
                "similarity": 0.75,
                "matched_chunks": 1
            }
        ]
    }


@pytest.fixture
def client(monkeypatch):

    # Prevent access to the real SQLite database.
    monkeypatch.setattr(
        main,
        "create_tables",
        lambda: None
    )

    # Prevent starting and stopping the real Qwen server.
    monkeypatch.setattr(
        main.llm_manager,
        "start",
        lambda: None
    )

    monkeypatch.setattr(
        main.llm_manager,
        "stop",
        lambda: None
    )

    monkeypatch.setattr(
        main.llm_manager,
        "is_server_ready",
        lambda: True
    )

    # Replace the real AI engine with an asynchronous fake.
    monkeypatch.setattr(
        main.ai_engine,
        "generate_response",
        fake_generate_response
    )

    with TestClient(main.app) as test_client:
        yield test_client


def test_home(client):

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["project"] == "Project Athena"
    assert data["status"] == "online"


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["llm"] == "online"


def test_chat_success(client):

    response = client.post(
        "/chat",
        json={
            "message": "Hello Athena",
            "conversation_id": "api_test"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"] == "api_test"
    assert data["user_message"] == "Hello Athena"

    assert data["response"] == (
        "Test response to: Hello Athena"
    )

    assert isinstance(data["sources"], list)
    assert len(data["sources"]) == 1

    source = data["sources"][0]

    assert source["source"] == "test.txt"
    assert source["similarity"] == 0.75
    assert source["matched_chunks"] == 1


def test_chat_empty_message(client):

    response = client.post(
        "/chat",
        json={
            "message": "   ",
            "conversation_id": "api_test"
        }
    )

    assert response.status_code == 400


def test_chat_empty_conversation_id(client):

    response = client.post(
        "/chat",
        json={
            "message": "Hello",
            "conversation_id": "   "
        }
    )

    assert response.status_code == 400


def test_chat_message_too_long(client):

    response = client.post(
        "/chat",
        json={
            "message": "A" * 10001,
            "conversation_id": "api_test"
        }
    )

    assert response.status_code == 422


def test_chat_invalid_request(client):

    response = client.post(
        "/chat",
        json={
            "conversation_id": "api_test"
        }
    )

    assert response.status_code == 422

def test_chat_runtime_error(client, monkeypatch):

    async def failing_generate_response(
        user_message,
        conversation_id
    ):
        raise RuntimeError("LLM server is unavailable")

    monkeypatch.setattr(
        main.ai_engine,
        "generate_response",
        failing_generate_response
    )

    response = client.post(
        "/chat",
        json={"message": "Hello Athena"}
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "LLM server is unavailable"


def test_chat_connection_error(client, monkeypatch):

    async def failing_generate_response(
        user_message,
        conversation_id
    ):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(
        main.ai_engine,
        "generate_response",
        failing_generate_response
    )

    response = client.post(
        "/chat",
        json={"message": "Hello Athena"}
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Cannot connect to local Qwen server"
    )


def test_chat_http_status_error(client, monkeypatch):

    request = httpx.Request(
        "POST",
        "http://localhost:8080/v1/chat/completions"
    )

    error_response = httpx.Response(
        500,
        request=request
    )

    async def failing_generate_response(
        user_message,
        conversation_id
    ):
        raise httpx.HTTPStatusError(
            "Server error",
            request=request,
            response=error_response
        )

    monkeypatch.setattr(
        main.ai_engine,
        "generate_response",
        failing_generate_response
    )

    response = client.post(
        "/chat",
        json={"message": "Hello Athena"}
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Local Qwen server returned an error"
    )


def test_chat_invalid_llm_response(client, monkeypatch):

    async def failing_generate_response(
        user_message,
        conversation_id
    ):
        raise ValueError("Invalid response")

    monkeypatch.setattr(
        main.ai_engine,
        "generate_response",
        failing_generate_response
    )

    response = client.post(
        "/chat",
        json={"message": "Hello Athena"}
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Invalid response from local Qwen server"
    )
