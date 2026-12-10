
from pathlib import Path

from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


def main():

    embedding_model = EmbeddingModel()
    vector_store = VectorStore()

    source = str(Path("test_update.txt").resolve())

    old_text = "Athena is an AI assistant."
    new_text = "Athena is an advanced AI assistant."

    # Clean up previous test data.
    vector_store.delete_source(source)

    # First indexing.
    first_texts = [old_text]

    first_embeddings = embedding_model.encode_texts(
        first_texts
    )

    first_count = vector_store.add_documents(
        texts=first_texts,
        embeddings=first_embeddings,
        source=source
    )

    print("First indexing:", first_count)

    assert first_count == 1

    # Update document.
    updated_texts = [new_text]

    updated_embeddings = embedding_model.encode_texts(
        updated_texts
    )

    updated_count = vector_store.add_documents(
        texts=updated_texts,
        embeddings=updated_embeddings,
        source=source
    )

    print("Updated indexing:", updated_count)

    assert updated_count == 1

    # Check stored documents.
    stored_documents = [
        document
        for document in vector_store.documents
        if document["source"] == source
    ]

    print("Stored chunks:", len(stored_documents))

    assert len(stored_documents) == 1

    assert stored_documents[0]["text"] == new_text

    assert all(
        document["text"] != old_text
        for document in stored_documents
    )

    # Check embedding consistency.
    assert vector_store.embeddings is not None

    assert len(vector_store.documents) == (
        vector_store.embeddings.shape[0]
    )

    print("Total embeddings:", vector_store.embeddings.shape)

    # Check persistence using a new instance.
    reloaded_store = VectorStore()

    reloaded_documents = [
        document
        for document in reloaded_store.documents
        if document["source"] == source
    ]

    assert len(reloaded_documents) == 1

    assert reloaded_documents[0]["text"] == new_text

    assert len(reloaded_store.documents) == (
        reloaded_store.embeddings.shape[0]
    )

    print("Persistence after update: passed")
    print("Document update test passed!")


if __name__ == "__main__":
    main()
