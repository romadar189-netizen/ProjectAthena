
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
            "query": "What is Athena?",
            "expected_source": "test.txt"
        },
        {
            "query": "How does Athena retrieve information?",
            "expected_source": "test.txt"
        },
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
        },
        {
            "query": "What is the capital of France?",
            "expected_source": None
        }
    ]

    passed = 0
    failed = 0

    for test in test_cases:

        query = test["query"]
        expected_source = test["expected_source"]

        print("\n" + "=" * 50)
        print("Query:", query)

        results = retriever.retrieve(
            query=query,
            top_k=3
        )

        if expected_source is None:

            if not results:
                print("PASS: No relevant documents found.")
                passed += 1
            else:
                print("FAIL: Unexpected documents found.")

                for result in results:
                    print(
                        result["source"],
                        round(result["score"], 4)
                    )

                failed += 1

            continue

        matching_results = [
            result
            for result in results
            if result["source"].endswith(expected_source)
        ]

        if matching_results:

            print("PASS: Expected document found.")

            for result in results:
                print("\nSource:", result["source"])
                print("Text:", result["text"])
                print(
                    "Similarity:",
                    round(result["score"], 4)
                )

            passed += 1

        else:

            print("FAIL: Expected document was not found.")
            failed += 1

    print("\n" + "=" * 50)
    print("Retrieval quality test completed!")
    print("Passed:", passed)
    print("Failed:", failed)

    assert failed == 0, "Some retrieval tests failed."


if __name__ == "__main__":
    main()
