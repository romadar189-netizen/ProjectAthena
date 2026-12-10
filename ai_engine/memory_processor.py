
import json

import httpx

from llm.config import LLM_API_URL


class MemoryProcessor:

    ALLOWED_ACTIONS = {
        "ADD",
        "DUPLICATE",
        "UPDATE"
    }

    def __init__(self):

        self.system_prompt = """
You are a memory management component.

Compare new facts with existing memories.

Choose one action for every new fact:

ADD:
The fact contains genuinely new information.

DUPLICATE:
The fact already exists with the same meaning.

UPDATE:
The new fact explicitly corrects or changes an existing fact
about the same attribute.

Rules:
- Never merge unrelated facts.
- Similar topics do not automatically mean duplicates.
- Never invent information.
- Never guess whether a fact has changed.
- If uncertain, choose ADD.
- Use only existing memory IDs.
- Return one action per new fact.

Return ONLY valid JSON:

{
    "actions": [
        {
            "action": "ADD",
            "memory_id": null,
            "content": "New fact"
        }
    ]
}
"""

    async def process(
        self,
        client: httpx.AsyncClient,
        existing_memories: list[dict],
        new_memories: list[str]
    ) -> list[dict]:

        if not new_memories:
            return []

        if not isinstance(existing_memories, list):
            raise TypeError("existing_memories must be a list")

        if not isinstance(new_memories, list):
            raise TypeError("new_memories must be a list")

        if len(new_memories) > 10:
            raise ValueError("Too many new memories")

        valid_ids = set()

        for memory in existing_memories:

            if not isinstance(memory, dict):
                raise ValueError("Invalid existing memory")

            memory_id = memory.get("id")

            if not isinstance(memory_id, int) or memory_id <= 0:
                raise ValueError("Invalid existing memory ID")

            valid_ids.add(memory_id)

        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "existing_memories": existing_memories,
                            "new_memories": new_memories
                        },
                        ensure_ascii=False
                    )
                }
            ],
            "temperature": 0.1,
            "max_tokens": 512,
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
                "Invalid memory processor response structure"
            ) from error

        if not isinstance(content, str):
            raise RuntimeError(
                "Memory processor response must be a string"
            )

        try:
            data = json.loads(content)
        except json.JSONDecodeError as error:
            raise RuntimeError(
                "Memory processor returned invalid JSON"
            ) from error

        if not isinstance(data, dict):
            raise RuntimeError(
                "Memory processor result must be a JSON object"
            )

        actions = data.get("actions")

        if not isinstance(actions, list):
            raise RuntimeError(
                "Memory processor result must contain an actions list"
            )

        if len(actions) != len(new_memories):
            raise RuntimeError(
                "Memory processor returned an incorrect number of actions"
            )

        used_update_ids = set()
        validated_actions = []

        for item in actions:

            if not isinstance(item, dict):
                raise RuntimeError("Invalid memory action")

            action = item.get("action")
            memory_id = item.get("memory_id")
            content = item.get("content")

            if action not in self.ALLOWED_ACTIONS:
                raise RuntimeError("Unknown memory action")

            if not isinstance(content, str) or not content.strip():
                raise RuntimeError("Invalid memory content")

            if len(content) > 1000:
                raise RuntimeError("Memory content is too long")

            if action == "ADD":

                if memory_id is not None:
                    raise RuntimeError(
                        "ADD action must not contain memory_id"
                    )

            elif action == "DUPLICATE":

                if not isinstance(memory_id, int):
                    raise RuntimeError(
                        "DUPLICATE action requires a memory ID"
                    )

                if memory_id not in valid_ids:
                    raise RuntimeError(
                        "DUPLICATE references an unknown memory"
                    )

            elif action == "UPDATE":

                if not isinstance(memory_id, int):
                    raise RuntimeError(
                        "UPDATE action requires a memory ID"
                    )

                if memory_id not in valid_ids:
                    raise RuntimeError(
                        "UPDATE references an unknown memory"
                    )

                if memory_id in used_update_ids:
                    raise RuntimeError(
                        "Memory cannot be updated more than once"
                    )

                used_update_ids.add(memory_id)

            validated_actions.append({
                "action": action,
                "memory_id": memory_id,
                "content": content.strip()
            })

        return validated_actions
