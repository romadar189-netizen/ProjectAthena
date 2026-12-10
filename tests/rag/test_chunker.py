
from rag.chunker import TextChunker

chunker = TextChunker(
    chunk_size=10,
    overlap=2
)

text = """
Athena is an AI assistant.
It uses RAG to retrieve information from documents.
Documents are divided into smaller chunks.
These chunks are used for semantic search.
"""

chunks = chunker.split_text(text)

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index + 1}:")
    print(chunk)
