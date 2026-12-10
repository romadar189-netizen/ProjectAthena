
import re
from collections import Counter


class Tokenizer:
    def __init__(self):
        # Special tokens
        self.special_tokens = [
            "<PAD>",
            "<UNK>",
            "<BOS>",
            "<EOS>"
        ]

        # Vocabulary
        self.vocab = {}
        self.inverse_vocab = {}


    # TEXT TOKENIZATION

    def tokenize(self, text):
        """
        Split text into words and punctuation.
        Supports Russian and English.
        """

        tokens = re.findall(r"\w+|[^\w\s]", text, re.UNICODE)

        return tokens

    # BUILD VOCABULARY


    def build_vocab(self, texts, max_vocab_size=None):
        """
        Build vocabulary from a list of texts.
        """

        counter = Counter()

        for text in texts:
            tokens = self.tokenize(text)
            counter.update(tokens)

        # Reserve IDs for special tokens
        self.vocab = {
            token: index
            for index, token in enumerate(self.special_tokens)
        }

        # Sort tokens by frequency
        sorted_tokens = sorted(
            counter.items(),
            key=lambda item: (-item[1], item[0])
        )

        if max_vocab_size is not None:
            available = max(
                0, max_vocab_size - len(self.special_tokens)
            )
            sorted_tokens = sorted_tokens[:available]

        # Add regular tokens
        for token, frequency in sorted_tokens:
            if token not in self.vocab:
                self.vocab[token] = len(self.vocab)

        # Create reverse vocabulary
        self.inverse_vocab = {
            index: token
            for token, index in self.vocab.items()
        }





    def encode(self, text, add_special_tokens=False):
        """
        Convert text into numerical token IDs.
        """

        tokens = self.tokenize(text)

        token_ids = [
            self.vocab.get(token, self.vocab["<UNK>"])
            for token in tokens
        ]

        if add_special_tokens:
            token_ids = (
                [self.vocab["<BOS>"]]
                + token_ids
                + [self.vocab["<EOS>"]]
            )

        return token_ids

    # TOKEN IDs TO TEXT


    def decode(self, token_ids, skip_special_tokens=True):
        """
        Convert numerical token IDs back into text.
        """

        tokens = []

        for token_id in token_ids:
            token = self.inverse_vocab.get(
                token_id, "<UNK>"
            )

            if skip_special_tokens and token in {"<PAD>", "<BOS>", "<EOS>"}:
                continue

            tokens.append(token)

        text = " ".join(tokens)

        # Remove spaces before punctuation
        text = re.sub(r"\s+([.,!?;:%)\]}])", r"\1", text)

        # Remove spaces after opening brackets
        text = re.sub(r"([( \[{])\s+", r"\1", text)

        return text


    # VOCABULARY SIZE


    @property
    def vocab_size(self):
        return len(self.vocab)
