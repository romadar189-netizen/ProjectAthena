
import re


class TextChunker:

    def __init__(
        self,
        tokenizer,
        chunk_size: int = 100,
        overlap: int = 15,
        max_seq_length: int = 128
    ):

        if not callable(tokenizer):
            raise TypeError("Tokenizer must be callable")

        if not getattr(tokenizer, "is_fast", False):
            raise ValueError("A fast tokenizer is required")

        if (
            not isinstance(chunk_size, int)
            or isinstance(chunk_size, bool)
            or chunk_size <= 0
        ):
            raise ValueError(
                "chunk_size must be a positive integer"
            )

        if (
            not isinstance(overlap, int)
            or isinstance(overlap, bool)
            or overlap < 0
        ):
            raise ValueError(
                "overlap must be a non-negative integer"
            )

        if overlap >= chunk_size:
            raise ValueError(
                "overlap must be smaller than chunk_size"
            )

        if (
            not isinstance(max_seq_length, int)
            or isinstance(max_seq_length, bool)
            or max_seq_length <= 0
        ):
            raise ValueError(
                "max_seq_length must be a positive integer"
            )

        self.tokenizer = tokenizer
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.max_seq_length = max_seq_length

        self.special_tokens = (
            tokenizer.num_special_tokens_to_add(pair=False)
        )

        self.content_limit = (
            max_seq_length - self.special_tokens
        )

        if self.content_limit <= 0:
            raise ValueError(
                "max_seq_length is too small"
            )

        if chunk_size > self.content_limit:
            raise ValueError(
                f"chunk_size cannot exceed {self.content_limit}"
            )

    def _count_tokens(self, text: str) -> int:

        encoded = self.tokenizer.backend_tokenizer.encode(
            text,
            add_special_tokens=True
        )

        return len(encoded.ids)

    def split_text(self, text: str) -> list[str]:

        if not isinstance(text, str):
            raise TypeError("Text must be a string")

        if not text.strip():
            return []

        # Find complete words and their positions.
        word_spans = [
            (match.start(), match.end())
            for match in re.finditer(r"\S+", text)
        ]

        chunks = []
        start_word = 0
        total_words = len(word_spans)

        while start_word < total_words:

            start_char = word_spans[start_word][0]

            end_word = start_word
            best_end = None

            # Find the largest chunk that fits the token limit.
            while end_word < total_words:

                end_char = word_spans[end_word][1]

                candidate = text[start_char:end_char]

                token_count = self._count_tokens(candidate)

                if token_count > self.chunk_size:
                    break

                best_end = end_word + 1
                end_word += 1

            # A single word cannot fit into the chunk.
            if best_end is None:
                word_start, word_end = word_spans[start_word]
                word = text[word_start:word_end]

                raise ValueError(
                    "A single word exceeds the chunk token limit: "
                    f"{word[:30]}"
                )

            end_char = word_spans[best_end - 1][1]

            chunk = text[start_char:end_char].strip()

            # Final safety check, including special tokens.
            if self._count_tokens(chunk) > self.max_seq_length:
                raise RuntimeError(
                    "Generated chunk exceeds max_seq_length"
                )

            chunks.append(chunk)

            if best_end >= total_words:
                break

            # Calculate overlap using complete words.
            next_start = best_end

            if self.overlap > 0:

                candidate_start = best_end - 1

                while candidate_start > start_word:

                    overlap_start_char = (
                        word_spans[candidate_start][0]
                    )

                    overlap_text = text[
                        overlap_start_char:end_char
                    ]

                    if (
                        self._count_tokens(overlap_text)
                        >= self.overlap + self.special_tokens
                    ):
                        next_start = candidate_start
                        break

                    candidate_start -= 1

            # Guarantee forward progress.
            if next_start <= start_word:
                next_start = best_end

            start_word = next_start

        return chunks
