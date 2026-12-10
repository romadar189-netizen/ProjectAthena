
import numpy as np

from rag.embeddings import EmbeddingModel


embedding_model = EmbeddingModel()

texts = [
    "Athena is an AI assistant.",
    "Athena — это искусственный интеллект.",
    "The weather is sunny today."
]

embeddings = embedding_model.encode_texts(texts)

# Compare the first sentence with the others
similarities = np.dot(
    embeddings[0],
    embeddings.T
)

for index, similarity in enumerate(similarities):

    print(
        f"Similarity with text {index + 1}: "
        f"{similarity:.4f}"
    )
