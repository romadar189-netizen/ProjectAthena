
import httpx

from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    Depends,
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from auth.routes import router as auth_router
from auth.dependencies import get_current_user

from ai_engine.engine import AIEngine
from ai_engine.memory_manager import MemoryManager

from database.database import (
    create_tables,
    get_conversations,
    get_conversation_history,
    delete_conversation,
)

from llm.manager import llm_manager


ai_engine = AIEngine()
memory_manager = MemoryManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    memory_manager.initialize()

    llm_manager.start()

    yield

    llm_manager.stop()


app = FastAPI(
    title="Project Athena",
    description="AI Assistant API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=10000,
    )

    conversation_id: str = Field(
        default="default",
        min_length=1,
        max_length=100,
    )


@app.get("/")
async def home():
    return {
        "message": "Athena API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "llm_ready": llm_manager.is_server_ready(),
    }


# Chat — JWT protected

@app.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    user_message = request.message.strip()
    user_id = current_user["username"]
    conversation_id = request.conversation_id.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty",
        )

    if not conversation_id:
        raise HTTPException(
            status_code=400,
            detail="Conversation ID cannot be empty",
        )

    try:
        result = await ai_engine.generate_response(
            user_message,
            conversation_id,
            user_id,
        )

        return {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "user_message": user_message,
            "response": result["answer"],
            "sources": result["sources"],
        }

    except PermissionError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="LLM server connection error",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="LLM server returned an error",
        )

    except (KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Invalid response from LLM",
        )


# Get authenticated user's conversations

@app.get("/conversations")
async def list_conversations(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["username"]

    try:
        conversations = get_conversations(
            user_id,
            limit,
        )

        return {
            "user_id": user_id,
            "conversations": conversations,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# Get authenticated user's conversation history

@app.get("/conversations/{conversation_id}")
async def conversation_history(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["username"]
    conversation_id = conversation_id.strip()

    if not conversation_id:
        raise HTTPException(
            status_code=400,
            detail="Conversation ID cannot be empty",
        )

    try:
        history = get_conversation_history(
            conversation_id,
            user_id,
        )

        return {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "messages": history,
        }

    except PermissionError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# Delete authenticated user's conversation

@app.delete("/conversations/{conversation_id}")
async def remove_conversation(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    user_id = current_user["username"]
    conversation_id = conversation_id.strip()

    if not conversation_id:
        raise HTTPException(
            status_code=400,
            detail="Conversation ID cannot be empty",
        )

    try:
        delete_conversation(
            conversation_id,
            user_id,
        )

        return {
            "success": True,
            "conversation_id": conversation_id,
            "message": "Conversation deleted",
        }

    except PermissionError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )
