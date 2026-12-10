
import asyncio

from ai_engine.engine import AIEngine
from llm.manager import llm_manager
from database.database import get_conversation_history


async def main():

    conversation_id = "engine_integration_test"

    print("Starting AI Engine integration test...\n")

    llm_manager.start()

    try:

        engine = AIEngine()

        # 1. Generate response.
        result = await engine.generate_response(
            user_message="Привет! Как тебя зовут?",
            conversation_id=conversation_id
        )

        # 2. Validate response structure.
        assert isinstance(result, dict), (
            "AIEngine must return a dictionary"
        )

        assert "answer" in result, (
            "Response does not contain answer"
        )

        assert "sources" in result, (
            "Response does not contain sources"
        )

        answer = result["answer"]
        sources = result["sources"]

        assert isinstance(answer, str) and answer.strip(), (
            "AIEngine returned an empty answer"
        )

        assert isinstance(sources, list), (
            "Sources must be a list"
        )

        print("Athena:", answer)
        print("\nSources:", sources)

        # 3. Verify conversation history.
        history = get_conversation_history(conversation_id)

        assert len(history) == 2, (
            f"Expected 2 messages, got {len(history)}"
        )

        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Привет! Как тебя зовут?"

        assert history[1]["role"] == "assistant"
        assert history[1]["content"] == answer

        print("\nConversation history: passed")

        # 4. Test second message in the same conversation.
        second_result = await engine.generate_response(
            user_message="Как тебя зовут?",
            conversation_id=conversation_id
        )

        assert isinstance(second_result["answer"], str)
        assert second_result["answer"].strip()

        updated_history = get_conversation_history(
            conversation_id
        )

        assert len(updated_history) == 4, (
            "Conversation history was not updated correctly"
        )

        print("Second response:", second_result["answer"])
        print("Conversation messages:", len(updated_history))

        print("\nAI Engine integration test passed!")

    finally:

        llm_manager.stop()


if __name__ == "__main__":
    asyncio.run(main())
