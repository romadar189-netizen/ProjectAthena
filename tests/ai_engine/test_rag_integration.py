
import asyncio

from ai_engine.engine import AIEngine
from database.database import (
    create_conversation,
    get_conversation_history
)
from llm.manager import llm_manager


async def main():

    conversation_id = "rag_integration_test"

    engine = AIEngine()

    try:
        if not llm_manager.is_server_ready():
            llm_manager.start()

        create_conversation(conversation_id)

        questions = [
            "What is Athena?",
            "What does Athena use to retrieve information?"
        ]

        for question in questions:

            print("\nUser:", question)

            answer = await engine.generate_response(
                user_message=question,
                conversation_id=conversation_id
            )

            print("Athena:", answer)

        history = get_conversation_history(
            conversation_id
        )

        print("\nStored messages:", len(history))

        assert len(history) == 4

        print("\nRAG integration test passed!")

    finally:
        llm_manager.stop()


if __name__ == "__main__":
    asyncio.run(main())
