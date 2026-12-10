
import numpy as np


class MemorySearch:

    def __init__(self, embedding_model):
        self.embedding_model = embedding_model

    def search(
        self,
        query: str,
        memories: list[dict],
        limit: int = 5,
        min_similarity: float = 0.35
    ):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        if not memories:
            return []

        contents = [
            memory["content"]
            for memory in memories
            if isinstance(memory.get("content"), str)
            and memory["content"].strip()
        ]

        if not contents:
            return []

        query_embedding = self.embedding_model.encode(
            query,
            normalize_embeddings=True
        )

        memory_embeddings = self.embedding_model.encode(
            contents,
            normalize_embeddings=True
        )

        similarities = np.dot(
            memory_embeddings,
            query_embedding
        )

        results = []

        valid_memories = [
            memory for memory in memories
            if isinstance(memory.get("content"), str)
            and memory["content"].strip()
        ]

        for memory, similarity in zip(
            valid_memories,
            similarities
        ):

            score = float(similarity)

            if score >= min_similarity:

                results.append({
                    **memory,
                    "similarity": round(score, 4)
                })

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:limit]
