from rag.pipeline import RAGPipeline


pipeline = RAGPipeline()

# Add document to the vector store
chunks_count = pipeline.add_document(
    "data/test.txt"
)

print("Indexed chunks:", chunks_count)

# Search for relevant information
results = pipeline.search(
    query="What is Athena?",
    top_k=2
)

print("\nSearch results:")

for result in results:
    print("\nText:", result["text"])
    print("Source:", result["source"])
    print("Similarity:", round(result["score"], 4))