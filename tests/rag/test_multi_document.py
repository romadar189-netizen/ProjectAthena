
from pathlib import Path

from rag.pipeline import RAGPipeline


def main():

    pipeline = RAGPipeline()

    documents = [
        "data/ai_basics.txt",
        "data/python_basics.txt",
        "data/rag_basics.txt"
    ]

    print("Starting multi-document indexing...\n")

    total_new_chunks = 0

    for document in documents:

        source = str(Path(document).resolve())

        indexed_chunks = pipeline.add_document(document)

        print(f"Document: {document}")
        print(f"Newly indexed chunks: {indexed_chunks}")

        # Check that the document exists in VectorStore.
        stored_chunks = [
            item
            for item in pipeline.vector_store.documents
            if item["source"] == source
        ]

        print(f"Stored chunks: {len(stored_chunks)}")

        assert len(stored_chunks) > 0, (
            f"Document has no stored chunks: {document}"
        )

        assert indexed_chunks >= 0, (
            f"Invalid indexing result for {document}"
        )

        total_new_chunks += indexed_chunks

        print("-" * 40)

    # Check that all expected documents are stored.
    stored_sources = {
        item["source"]
        for item in pipeline.vector_store.documents
    }

    for document in documents:

        source = str(Path(document).resolve())

        assert source in stored_sources, (
            f"Document was not stored: {document}"
        )

    # Check embedding consistency.
    embeddings = pipeline.vector_store.embeddings

    assert embeddings is not None, (
        "Embeddings were not loaded"
    )

    assert embeddings.ndim == 2

    assert len(pipeline.vector_store.documents) == embeddings.shape[0]

    print("\n" + "=" * 40)
    print("Total newly indexed chunks:", total_new_chunks)
    print("Total stored chunks:", len(pipeline.vector_store.documents))
    print("Embeddings shape:", embeddings.shape)
    print("Multi-document indexing test passed!")


if __name__ == "__main__":
    main()
