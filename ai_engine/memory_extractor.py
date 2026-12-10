
import json
import httpx

from llm.config import LLM_API_URL


class MemoryExtractor:

    def __init__(self):
        self.system_prompt = """
You are a memory extraction component.

Extract useful long-term facts explicitly stated
by the user.

Examples:
- User is learning Python.
- User is building a project called Athena.
- User prefers concise explanations.

Do not extract:
- Questions
- Temporary requests
- General knowledge
- Guesses or assumptions
- Sensitive personal information

Return ONLY valid JSON:

{
    "memories": [
        "Fact 1",
        "Fact 2"
    ]
}

If there are no useful facts:

{
    "memories": []
}
"""

    async def extract(
        self,
        client: httpx.AsyncClient,
        user_message: str
    ) -> list[str]:

        if not isinstance(user_message, str):
            raise TypeError("user_message must be a string")

        if not user_message.strip():
            return []

        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "temperature": 0.1,
            "max_tokens": 256,
            "chat_template_kwargs": {
                "enable_thinking": False
            }
        }

        response = await client.post(
            LLM_API_URL,
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                "Invalid LLM memory response structure"
            ) from error

        if not isinstance(content, str):
            raise RuntimeError(
                "Memory extraction response must be a string"
            )

        try:
            data = json.loads(content)
        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"Memory extractor returned invalid JSON: {content[:300]}"
            ) from error

        if not isinstance(data, dict):
            raise RuntimeError(
                "Memory extraction result must be a JSON object"
            )

        memories = data.get("memories")

        if not isinstance(memories, list):
            raise RuntimeError(
                "Memory extraction result must contain a memories list"
            )

        return [
            memory.strip()
            for memory in memories
            if isinstance(memory, str) and memory.strip()
        ]
