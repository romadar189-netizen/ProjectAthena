import httpx

from llm.config import LLM_URL


class TokenBudgetManager:

    def __init__(
        self,
        context_limit: int = 2048,
        reserved_output_tokens: int = 512,
        llm_url: str = LLM_URL
    ):
        if context_limit <= 0:
            raise ValueError("context_limit must be positive")

        if reserved_output_tokens < 0:
            raise ValueError(
                "reserved_output_tokens cannot be negative"
            )

        if reserved_output_tokens >= context_limit:
            raise ValueError(
                "reserved_output_tokens must be smaller "
                "than context_limit"
            )

        self.context_limit = context_limit
        self.reserved_output_tokens = reserved_output_tokens
        self.available_tokens = (
            context_limit - reserved_output_tokens
        )
        self.llm_url = llm_url.rstrip("/")

    async def count_messages(
        self,
        client: httpx.AsyncClient,
        messages: list[dict],
        chat_template_kwargs: dict | None = None
    ) -> int:

        template_response = await client.post(
            f"{self.llm_url}/apply-template",
            json={
                "messages": messages,
                "chat_template_kwargs": (
                    chat_template_kwargs or {}
                )
            }
        )

        template_response.raise_for_status()

        template_data = template_response.json()
        prompt = template_data.get("prompt")

        if not isinstance(prompt, str):
            raise RuntimeError(
                "Invalid response from /apply-template"
            )

        tokenize_response = await client.post(
            f"{self.llm_url}/tokenize",
            json={
                "content": prompt,
                "add_special": False,
                "parse_special": True
            }
        )

        tokenize_response.raise_for_status()

        tokenize_data = tokenize_response.json()
        tokens = tokenize_data.get("tokens")

        if not isinstance(tokens, list):
            raise RuntimeError(
                "Invalid response from /tokenize"
            )

        return len(tokens)

    async def fits(
        self,
        client: httpx.AsyncClient,
        messages: list[dict],
        chat_template_kwargs: dict | None = None
    ) -> bool:

        total_tokens = await self.count_messages(
            client,
            messages,
            chat_template_kwargs
        )

        return total_tokens <= self.available_tokens