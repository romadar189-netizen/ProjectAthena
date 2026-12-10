
from rag.vector_store import VectorStore


def main():

    print("Starting persistence test...\n")

    # Create a new VectorStore instance.
    vector_store = VectorStore()

    documents = vector_store.documents
    embeddings = vector_store.embeddings

    # Check documents.
    assert len(documents) > 0, (
        "No documents were loaded"
    )

    print("Loaded documents:", len(documents))

    # Check embeddings.
    assert embeddings is not None, (
        "Embeddings were not loaded"
    )

    print("Loaded embeddings:", embeddings.shape)

    # Check number of embeddings.
    assert len(documents) == embeddings.shape[0], (
        "Document and embedding counts do not match"
    )

    # Check embedding dimensions.
    assert embeddings.ndim == 2, (
        "Embeddings must be a 2D array"
    )

    assert embeddings.shape[1] > 0, (
        "Embedding dimension is invalid"
    )

    # Check numerical values.
    assert embeddings.dtype.name == "float32", (
        "Embeddings must use float32"
    )

    assert __import__("numpy").isfinite(embeddings).all(), (
        "Embeddings contain invalid values"
    )

    print("\nPersistence test passed!")


if __name__ == "__main__":
    main()
