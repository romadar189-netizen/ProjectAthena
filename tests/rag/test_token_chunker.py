
from rag.embeddings import EmbeddingModel
from rag.chunker import TextChunker


def main():

    embedding_model = EmbeddingModel()

    chunker = TextChunker(
        tokenizer=embedding_model.model.tokenizer,
        chunk_size=100,
        overlap=15,
        max_seq_length=embedding_model.max_seq_length
    )

    print("Maximum sequence length:", embedding_model.max_seq_length)

    # Test 1: Normal text
    text = (
        "Artificial Intelligence is an important field of computer science. "
        "Machine Learning is a subset of Artificial Intelligence. "
        "Neural networks are used in many modern AI applications. "
    ) * 5

    chunks = chunker.split_text(text)

    assert len(chunks) > 0

    for chunk in chunks:
        token_count = chunker._count_tokens(chunk)
        assert token_count <= embedding_model.max_seq_length

    print("Normal text test passed.")
    print("Chunks:", len(chunks))

    # Test 2: Empty text
    assert chunker.split_text("") == []
    assert chunker.split_text("   ") == []

    print("Empty text test passed.")

    # Test 3: Non-string input
    try:
        chunker.split_text(123)
        raise AssertionError("Expected TypeError")
    except TypeError:
        print("Invalid input test passed.")

    # Test 4: Very long word
    long_word = "A" * 1000

    try:
        chunker.split_text(long_word)
        raise AssertionError("Expected ValueError")
    except ValueError:
        print("Long word test passed.")

    print("\nAll token chunker tests passed!")


if __name__ == "__main__":
    main()
