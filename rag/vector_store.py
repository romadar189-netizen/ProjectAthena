
import sqlite3
import numpy as np

from pathlib import Path


class VectorStore:

    def __init__(self):

        self.embeddings = None
        self.documents = []

        self.storage_path = Path(__file__).parent / "storage"
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.database_path = self.storage_path / "documents.db"
        self.embeddings_path = self.storage_path / "embeddings.npy"

        self._initialize_database()
        self.load()

    # SOURCE NORMALIZATION


    @staticmethod
    def _normalize_source(source: str) -> str:

        if not isinstance(source, str) or not source.strip():
            raise ValueError("Source cannot be empty")

        return str(
            Path(source.strip()).expanduser().resolve()
        )

    def _get_matching_sources(self, source: str) -> set[str]:

        normalized_source = self._normalize_source(source)

        return {
            document["source"]
            for document in self.documents
            if self._normalize_source(document["source"])
            == normalized_source
        }

    # DATABASE


    def _initialize_database(self):

        with sqlite3.connect(self.database_path) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    source TEXT NOT NULL
                )
            """)


    # EMBEDDINGS STORAGE


    def _write_embeddings(self, embeddings: np.ndarray):

        temporary_path = self.embeddings_path.with_name(
            self.embeddings_path.name + ".tmp"
        )

        try:

            with temporary_path.open("wb") as file:

                np.save(
                    file,
                    embeddings,
                    allow_pickle=False
                )

                file.flush()

            temporary_path.replace(self.embeddings_path)

        finally:

            if temporary_path.exists():
                temporary_path.unlink()


    # VALIDATION


    @staticmethod
    def _validate_embeddings(embeddings: np.ndarray):

        vectors = np.asarray(
            embeddings,
            dtype=np.float32
        )

        if vectors.ndim != 2 or vectors.shape[1] == 0:
            raise ValueError(
                "Embeddings must be a non-empty 2D array"
            )

        if not np.all(np.isfinite(vectors)):
            raise ValueError(
                "Embeddings contain invalid values"
            )

        norms = np.linalg.norm(
            vectors,
            axis=1,
            keepdims=True
        )

        if np.any(norms == 0):
            raise ValueError(
                "Embeddings cannot have zero length"
            )

        return vectors / norms


    # ADD DOCUMENTS


    def add_documents(
        self,
        texts: list[str],
        embeddings: np.ndarray,
        source: str
    ) -> int:

        if not isinstance(texts, list) or not texts:
            raise ValueError(
                "Text list cannot be empty"
            )

        if any(
            not isinstance(text, str) or not text.strip()
            for text in texts
        ):
            raise ValueError(
                "Documents must contain non-empty text"
            )

        normalized_source = self._normalize_source(source)

        vectors = self._validate_embeddings(embeddings)

        if len(texts) != vectors.shape[0]:
            raise ValueError(
                "Number of texts and embeddings must match"
            )

        if self.embeddings is None:

            if self.documents:
                raise RuntimeError(
                    "Documents exist without embeddings"
                )

            old_embeddings = None

        else:

            if (
                self.embeddings.ndim != 2
                or len(self.documents) != self.embeddings.shape[0]
            ):
                raise RuntimeError(
                    "Documents and embeddings are inconsistent"
                )

            if vectors.shape[1] != self.embeddings.shape[1]:
                raise ValueError(
                    "Embedding dimensions do not match"
                )

            old_embeddings = self.embeddings.copy()

        existing_sources = self._get_matching_sources(
            normalized_source
        )

        existing_indices = [
            index
            for index, document in enumerate(self.documents)
            if document["source"] in existing_sources
        ]

        existing_texts = [
            self.documents[index]["text"]
            for index in existing_indices
        ]

        if existing_indices:

            existing_vectors = self.embeddings[existing_indices]

            if (
                existing_texts == texts
                and np.allclose(
                    existing_vectors,
                    vectors,
                    rtol=1e-5,
                    atol=1e-6
                )
            ):
                return 0

        keep_indices = [
            index
            for index, document in enumerate(self.documents)
            if document["source"] not in existing_sources
        ]

        retained_documents = [
            self.documents[index]
            for index in keep_indices
        ]

        if old_embeddings is None:

            updated_embeddings = vectors.copy()

        else:

            retained_embeddings = old_embeddings[keep_indices]

            if len(retained_embeddings) == 0:

                updated_embeddings = vectors.copy()

            else:

                updated_embeddings = np.vstack((
                    retained_embeddings,
                    vectors
                ))

        inserted_documents = []

        try:

            with sqlite3.connect(self.database_path) as connection:

                for old_source in existing_sources:

                    connection.execute(
                        "DELETE FROM documents WHERE source = ?",
                        (old_source,)
                    )

                for text in texts:

                    cursor = connection.execute(
                        """
                        INSERT INTO documents (text, source)
                        VALUES (?, ?)
                        """,
                        (text, normalized_source)
                    )

                    inserted_documents.append({
                        "id": cursor.lastrowid,
                        "text": text,
                        "source": normalized_source
                    })

                self._write_embeddings(updated_embeddings)

        except Exception:

            if old_embeddings is not None:

                self._write_embeddings(old_embeddings)

            elif self.embeddings_path.exists():

                self.embeddings_path.unlink()

            raise

        self.documents = (
            retained_documents + inserted_documents
        )

        self.embeddings = updated_embeddings

        return len(texts)


    # DELETE SOURCE


    def delete_source(self, source: str) -> int:

        normalized_source = self._normalize_source(source)

        if self.embeddings is None:

            if self.documents:
                raise RuntimeError(
                    "Documents exist without embeddings"
                )

            return 0

        if len(self.documents) != self.embeddings.shape[0]:

            raise RuntimeError(
                "Documents and embeddings are inconsistent"
            )

        existing_sources = self._get_matching_sources(
            normalized_source
        )

        if not existing_sources:
            return 0

        delete_indices = [
            index
            for index, document in enumerate(self.documents)
            if document["source"] in existing_sources
        ]

        keep_indices = [
            index
            for index, document in enumerate(self.documents)
            if document["source"] not in existing_sources
        ]

        updated_documents = [
            self.documents[index]
            for index in keep_indices
        ]

        updated_embeddings = self.embeddings[keep_indices]

        old_embeddings = self.embeddings.copy()

        try:

            with sqlite3.connect(self.database_path) as connection:

                for old_source in existing_sources:

                    connection.execute(
                        "DELETE FROM documents WHERE source = ?",
                        (old_source,)
                    )

                if len(updated_embeddings) > 0:

                    self._write_embeddings(
                        updated_embeddings
                    )

                elif self.embeddings_path.exists():

                    self.embeddings_path.unlink()

        except Exception:

            self._write_embeddings(old_embeddings)

            raise

        self.documents = updated_documents

        if len(updated_embeddings) > 0:

            self.embeddings = updated_embeddings

        else:

            self.embeddings = None

        return len(delete_indices)


    # SAVE


    def save(self):

        if self.embeddings is None:

            if self.embeddings_path.exists():
                self.embeddings_path.unlink()

            return

        self._write_embeddings(self.embeddings)


    # LOAD


    def load(self):

        with sqlite3.connect(self.database_path) as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT id, text, source
                FROM documents
                ORDER BY id ASC
            """).fetchall()

        documents = [
            dict(row)
            for row in rows
        ]

        if self.embeddings_path.exists():

            embeddings = np.load(
                self.embeddings_path,
                allow_pickle=False
            )

            if embeddings.ndim != 2 or embeddings.shape[1] == 0:

                raise ValueError(
                    "Stored embeddings must be a non-empty 2D array"
                )

            if len(documents) != embeddings.shape[0]:

                raise ValueError(
                    "Stored documents and embeddings are inconsistent"
                )

            if not np.issubdtype(embeddings.dtype, np.number):

                raise ValueError(
                    "Stored embeddings must contain numeric values"
                )

            embeddings = embeddings.astype(
                np.float32,
                copy=False
            )

            if not np.all(np.isfinite(embeddings)):

                raise ValueError(
                    "Stored embeddings contain invalid values"
                )

            norms = np.linalg.norm(
                embeddings,
                axis=1
            )

            if np.any(norms == 0):

                raise ValueError(
                    "Stored embeddings contain zero-length vectors"
                )

            if not np.allclose(
                norms,
                1.0,
                rtol=1e-4,
                atol=1e-4
            ):

                raise ValueError(
                    "Stored embeddings are not normalized"
                )

            self.documents = documents
            self.embeddings = embeddings

        elif documents:

            raise FileNotFoundError(
                "Embeddings file is missing"
            )

        else:

            self.documents = []
            self.embeddings = None


    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 3
    ):

        if self.embeddings is None:

            raise RuntimeError(
                "Vector store is empty"
            )

        if (
            not isinstance(top_k, int)
            or isinstance(top_k, bool)
            or top_k <= 0
        ):

            raise ValueError(
                "top_k must be a positive integer"
            )

        query = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        if query.ndim == 2 and query.shape[0] == 1:
            query = query[0]

        if query.ndim != 1:

            raise ValueError(
                "Query embedding must be a 1D vector"
            )

        if query.shape[0] != self.embeddings.shape[1]:

            raise ValueError(
                "Query embedding dimension does not match"
            )

        if not np.all(np.isfinite(query)):

            raise ValueError(
                "Query embedding contains invalid values"
            )

        norm = np.linalg.norm(query)

        if norm == 0:

            raise ValueError(
                "Query embedding cannot have zero length"
            )

        query = query / norm

        similarities = self.embeddings @ query

        indices = np.argsort(similarities)[::-1][:top_k]

        results = []

        for index in indices:

            document = self.documents[int(index)].copy()

            document["score"] = float(
                similarities[index]
            )

            results.append(document)

        return results
