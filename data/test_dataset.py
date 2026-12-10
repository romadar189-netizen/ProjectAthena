
from tokenizer.tokenizer import Tokenizer
from data.dataset import TextDataset

texts = [
    "Привет! Как дела?",
    "Я изучаю искусственный интеллект.",
    "Hello! How are you?",
    "I am learning artificial intelligence."
]

tokenizer = Tokenizer()
tokenizer.build_vocab(texts)

dataset = TextDataset(
    texts=texts,
    tokenizer=tokenizer,
    max_length=16
)

print("Dataset size:", len(dataset))
print("First example:", dataset[0])
print("Tensor shape:", dataset[0].shape)
