
from pathlib import Path

from rag.pipeline import RAGPipeline


def main():

    pipeline = RAGPipeline()

    document_path = "data/test.txt"
    expected_source = str(Path(document_path).resolve())

    print("Starting RAG pipeline test...\n")

    # 1. Add document.
    chunks_count = pipeline.add_document(document_path)

    print("Newly indexed chunks:", chunks_count)

    assert chunks_count >= 0, (
        "Invalid number of indexed chunks"
    )

    # 2. Verify that document exists in VectorStore.
    stored_chunks = [
        document
        for document in pipeline.vector_store.documents
        if document["source"] == expected_source
    ]

    assert len(stored_chunks) > 0, (
        "Document was not found in VectorStore"
    )

    print("Stored chunks:", len(stored_chunks))

    # 3. Verify embedding consistency.
    embeddings = pipeline.vector_store.embeddings

    assert embeddings is not None, (
        "Embeddings were not loaded"
    )

    assert len(pipeline.vector_store.documents) == embeddings.shape[0]

    print("Embeddings shape:", embeddings.shape)

    # 4. Search for relevant information.
    query = "What is Athena?"

    results = pipeline.search(
        query=query,
        top_k=2
    )

    print("\nSearch results:")

    assert len(results) > 0, (
        "No search results found"
    )

    # 5. Verify expected source.
    matching_results = [
        result
        for result in results
        if result["source"] == expected_source
    ]

    assert matching_results, (
        "Expected document was not found in search results"
    )

    for result in results:

        print("\nText:", result["text"])
        print("Source:", result["source"])
        print("Similarity:", round(result["score"], 4))

    print("\nRAG pipeline test passed!")


if __name__ == "__main__":
    main()
