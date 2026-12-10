
from rag.document_loader import DocumentLoader
from rag.chunker import TextChunker
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore
from rag.retriever import Retriever


class RAGPipeline:

    def __init__(self):
        self.document_loader = DocumentLoader()

        self.embedding_model = EmbeddingModel()

        self.chunker = TextChunker(
            tokenizer=self.embedding_model.model.tokenizer,
            chunk_size=100,
            overlap=15,
            max_seq_length=self.embedding_model.max_seq_length
        )

        self.vector_store = VectorStore()

        self.retriever = Retriever(
            embedding_model=self.embedding_model,
            vector_store=self.vector_store
        )

    def search(
        self,
        query: str,
        top_k: int = 3
    ):
        return self.retriever.retrieve(
            query=query,
            top_k=top_k
        )
