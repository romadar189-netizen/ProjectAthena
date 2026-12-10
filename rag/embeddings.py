
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    MODEL_NAME = (
        "sentence-transformers/"
        "paraphrase-multilingual-MiniLM-L12-v2"
    )

    def __init__(
        self,
        device="cpu",
        model_path: Path | None = None,
    ):
        if model_path is None:
            source = self.MODEL_NAME
            local_files_only = False
        else:
            source = str(model_path)
            local_files_only = True

            if not model_path.is_dir():
                raise FileNotFoundError(
                    f"Embedding model directory not found: {model_path}"
                )

        self.model = SentenceTransformer(
            source,
            device=device,
            local_files_only=local_files_only,
        )

        self.max_seq_length = self.model.max_seq_length
        self.embedding_dimension = (
            self.model.get_embedding_dimension()
        )

    def encode_texts(self, texts: list[str]):

        if not isinstance(texts, list) or not texts:
            raise ValueError(
                "Texts must be a non-empty list"
            )

        if any(
            not isinstance(text, str) or not text.strip()
            for text in texts
        ):
            raise ValueError(
                "All texts must be non-empty strings"
            )

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32,
        )

        if embeddings.ndim != 2:
            raise RuntimeError(
                "Embeddings must be a 2D array"
            )

        if embeddings.shape != (
            len(texts),
            self.embedding_dimension,
        ):
            raise RuntimeError(
                "Unexpected embedding dimensions"
            )

        if not np.all(np.isfinite(embeddings)):
            raise RuntimeError(
                "Embeddings contain invalid values"
            )

        return embeddings
