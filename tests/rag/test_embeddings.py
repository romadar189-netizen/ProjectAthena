
from rag.embeddings import EmbeddingModel

embedding_model = EmbeddingModel()

texts = [
    "Athena is an AI assistant.",
    "Athena — это искусственный интеллект.",
    "The weather is sunny today."
]

embeddings = embedding_model.encode_texts(texts)

print("Embeddings shape:", embeddings.shape)

for index, embedding in enumerate(embeddings):
    print(f"\nText {index + 1}: {texts[index]}")
    print("Vector size:", len(embedding))
    print("First 5 values:", embedding[:5])
