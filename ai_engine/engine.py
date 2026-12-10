
import asyncio
import httpx

from pathlib import Path
from collections import defaultdict

from ai_engine.prompt_manager import PromptManager
from ai_engine.context_manager import ContextManager
from ai_engine.token_budget_manager import TokenBudgetManager
from ai_engine.memory_manager import MemoryManager
from ai_engine.memory_extractor import MemoryExtractor
from ai_engine.memory_processor import MemoryProcessor

from database.database import (
    create_conversation,
    save_message,
    get_conversation_history
)

from llm.config import LLM_API_URL, CONTEXT_SIZE
from llm.manager import llm_manager

from rag.pipeline import RAGPipeline


class AIEngine:

    def __init__(self):

        self.prompt_manager = PromptManager()

        self.context_manager = ContextManager(
            max_messages=20
        )

        self.token_budget_manager = TokenBudgetManager(
            context_limit=CONTEXT_SIZE,
            reserved_output_tokens=512
        )

        self.memory_manager = MemoryManager()
        self.memory_extractor = MemoryExtractor()
        self.memory_processor = MemoryProcessor()

        self.rag_pipeline = RAGPipeline()

    async def generate_response(
        self,
        user_message: str,
        conversation_id: str,
        user_id: str
    ):

        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")

        user_id = user_id.strip()

        create_conversation(conversation_id, user_id)

        history = get_conversation_history(conversation_id, user_id)

        context = self.context_manager.get_context(history)

        memories = self.memory_manager.get_relevant_memories(
            user_id,
            limit=10
        )

        retrieved_documents = await asyncio.to_thread(
            self.rag_pipeline.search,
            user_message,
            3
        )

        if not llm_manager.is_server_ready():
            raise RuntimeError("LLM server is unavailable")

        chat_template_kwargs = {
            "enable_thinking": False
        }

        async with httpx.AsyncClient(timeout=120.0) as client:

            while True:

                messages = self.prompt_manager.build_messages(
                    context,
                    user_message,
                    retrieved_documents,
                    memories
                )

                prompt_tokens = await self.token_budget_manager.count_messages(
                    client,
                    messages,
                    chat_template_kwargs
                )

                if prompt_tokens <= self.token_budget_manager.available_tokens:
                    break

                if context:
                    context = context[2:] if len(context) >= 2 else []
                    continue

                if retrieved_documents:
                    retrieved_documents.pop()
                    continue

                if memories:
                    memories.pop(0)
                    continue

                raise RuntimeError(
                    "Prompt exceeds the available token budget"
                )

            payload = {
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 512,
                "chat_template_kwargs": chat_template_kwargs
            }

            response = await client.post(
                LLM_API_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            try:
                answer = result["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as error:
                raise RuntimeError(
                    "Invalid response from LLM"
                ) from error

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("LLM returned an empty response")

            save_message(
                conversation_id,
                "user",
                user_message,
                user_id
            )

            save_message(
                conversation_id,
                "assistant",
                answer,
                user_id
            )

            # Memory extraction and processing

            try:

                extracted_memories = await self.memory_extractor.extract(
                    client,
                    user_message
                )

                if extracted_memories:

                    existing_memories = self.memory_manager.get_memories(
                        user_id,
                        limit=20
                    )

                    actions = await self.memory_processor.process(
                        client,
                        existing_memories,
                        extracted_memories
                    )

                    for item in actions:

                        action = item["action"]
                        content = item["content"]
                        memory_id = item["memory_id"]

                        if action == "ADD":

                            self.memory_manager.save_memory(
                                user_id,
                                conversation_id,
                                content
                            )

                        elif action == "UPDATE":

                            updated = self.memory_manager.update_memory(
                                memory_id,
                                user_id,
                                content
                            )

                            if not updated:
                                print(
                                    f"[MemoryProcessor] "
                                    f"Memory {memory_id} was not updated"
                                )

                        elif action == "DUPLICATE":
                            continue

            except (httpx.HTTPError, ValueError, RuntimeError) as error:

                print(
                    f"[MemoryProcessor] Error: {error}"
                )

        # Collect RAG sources

        source_groups = defaultdict(list)

        for document in retrieved_documents:

            source_groups[document["source"]].append(
                round(float(document["score"]), 4)
            )

        sources = [
            {
                "source": Path(source).name,
                "similarity": max(scores),
                "matched_chunks": len(scores)
            }
            for source, scores in source_groups.items()
        ]

        return {
            "answer": answer,
            "sources": sources
        }
