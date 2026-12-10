
from tokenizer import Tokenizer

# Create tokenizer
tokenizer = Tokenizer()

# Training texts
texts = [
    "Привет! Как дела?",
    "Я изучаю искусственный интеллект.",
    "Hello! How are you?",
    "I am learning artificial intelligence."
]

# Build vocabulary
tokenizer.build_vocab(texts)

# Test sentence
sentence = "Привет! Я изучаю Python."

# Tokenization
tokens = tokenizer.tokenize(sentence)

# Encoding
encoded = tokenizer.encode(sentence)

# Decoding
decoded = tokenizer.decode(encoded)

print("Original text:", sentence)
print("Tokens:", tokens)
print("Encoded:", encoded)
print("Decoded:", decoded)
print("Vocabulary size:", tokenizer.vocab_size)
