
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore
from rag.retriever import Retriever


embedding_model = EmbeddingModel()
vector_store = VectorStore()

retriever = Retriever(
    embedding_model=embedding_model,
    vector_store=vector_store,
    min_score=0.3
)

results = retriever.retrieve(
    query="What is Athena?",
    top_k=3
)

print("Retrieved documents:", len(results))

for result in results:
    print("\nText:", result["text"])
    print("Similarity:", round(result["score"], 4))

    assert result["score"] >= 0.3

print("\nRetriever test passed!")
