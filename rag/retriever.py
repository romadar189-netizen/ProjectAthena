
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


class Retriever:

    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
        min_score: float = 0.3
    ):

        if (
            not isinstance(min_score, (int, float))
            or isinstance(min_score, bool)
            or not -1.0 <= min_score <= 1.0
        ):
            raise ValueError(
                "min_score must be a number between -1 and 1"
            )

        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.min_score = float(min_score)

    def retrieve(
        self,
        query: str,
        top_k: int = 3
    ):

        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Query cannot be empty"
            )

        query_embedding = self.embedding_model.encode_texts(
            [query.strip()]
        )[0]

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )

        relevant_results = [
            result
            for result in results
            if result["score"] >= self.min_score
        ]

        return relevant_results
