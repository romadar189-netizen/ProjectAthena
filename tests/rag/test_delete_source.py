
from pathlib import Path

from rag.vector_store import VectorStore


def main():

    vector_store = VectorStore()

    source = str(Path("test_update.txt").resolve())

    # Delete document.
    deleted_count = vector_store.delete_source(source)

    print("Deleted documents:", deleted_count)

    # Check remaining documents.
    remaining_documents = [
        document
        for document in vector_store.documents
        if document["source"] == source
    ]

    print("Remaining documents:", len(remaining_documents))

    assert len(remaining_documents) == 0

    # Check document and embedding consistency.
    if vector_store.embeddings is not None:

        print("Embeddings shape:", vector_store.embeddings.shape)

        assert len(vector_store.documents) == (
            vector_store.embeddings.shape[0]
        )

    else:

        print("Embeddings: empty")

        assert len(vector_store.documents) == 0

    # Check persistence after deletion.
    reloaded_store = VectorStore()

    reloaded_documents = [
        document
        for document in reloaded_store.documents
        if document["source"] == source
    ]

    assert len(reloaded_documents) == 0

    assert len(reloaded_store.documents) == (
        reloaded_store.embeddings.shape[0]
    )

    print("Persistence after deletion: passed")
    print("Document deletion test passed!")


if __name__ == "__main__":
    main()
