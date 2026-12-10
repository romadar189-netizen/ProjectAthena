
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


embedding_model = EmbeddingModel()

# Documents
texts = [
    "Athena is an AI assistant.",
    "It uses RAG to retrieve information from documents.",
    "The weather is sunny today."
]

# Generate embeddings
embeddings = embedding_model.encode_texts(texts)

# Create vector store
vector_store = VectorStore()

vector_store.add_documents(
    texts=texts,
    embeddings=embeddings,
    source="data/test.txt"
)

print("Stored documents:", len(vector_store.documents))
print("Embeddings shape:", vector_store.embeddings.shape)

# Search
query = "What is Athena?"

query_embedding = embedding_model.encode_texts(
    [query]
)[0]

results = vector_store.search(
    query_embedding,
    top_k=2
)

print("\nSearch results:")

for result in results:

    print("\nID:", result["id"])
    print("Text:", result["text"])
    print("Source:", result["source"])
    print("Similarity:", round(result["score"], 4))
