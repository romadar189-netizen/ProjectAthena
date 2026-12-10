
import torch
from torch.utils.data import Dataset


class TextDataset(Dataset):
    def __init__(self, texts, tokenizer, max_length=128):
        self.tokenizer = tokenizer
        self.max_length = max_length

        self.data = []

        for text in texts:
            token_ids = tokenizer.encode(
                text,
                add_special_tokens=True
            )

            token_ids = token_ids[:max_length]

            if len(token_ids) < max_length:
                token_ids += [
                    tokenizer.vocab["<PAD>"]
                ] * (max_length - len(token_ids))

            self.data.append(token_ids)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return torch.tensor(
            self.data[index],
            dtype=torch.long
        )
