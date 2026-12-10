
from pathlib import Path

from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore
from rag.retriever import Retriever


def main():

    embedding_model = EmbeddingModel()
    vector_store = VectorStore()

    retriever = Retriever(
        embedding_model=embedding_model,
        vector_store=vector_store,
        min_score=0.3
    )

    test_cases = [
        {
            "query": "What is Machine Learning?",
            "expected_source": "ai_basics.txt"
        },
        {
            "query": "What is PyTorch?",
            "expected_source": "python_basics.txt"
        },
        {
            "query": "What does RAG stand for?",
            "expected_source": "rag_basics.txt"
        }
    ]

    passed = 0
    failed = 0

    print("Starting multi-document search test...")

    for test in test_cases:

        query = test["query"]
        expected_source = test["expected_source"]

        print("\n" + "=" * 50)
        print("Query:", query)

        results = retriever.retrieve(
            query=query,
            top_k=3
        )

        if not results:

            print("FAIL: No relevant documents found.")
            failed += 1
            continue

        matching_results = [
            result
            for result in results
            if Path(result["source"]).name == expected_source
        ]

        if matching_results:

            print("PASS: Expected document found.")

            passed += 1

        else:

            print("FAIL: Expected document was not found.")

            failed += 1

        for result in results:

            print("\nSource:", Path(result["source"]).name)
            print("Text:", result["text"])
            print("Similarity:", round(result["score"], 4))

    print("\n" + "=" * 50)
    print("Multi-document search test completed!")
    print("Passed:", passed)
    print("Failed:", failed)

    assert failed == 0, (
        "Some multi-document search tests failed."
    )

    print("Multi-document search test passed!")


if __name__ == "__main__":
    main()
