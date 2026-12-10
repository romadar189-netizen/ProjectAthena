
from rag.document_loader import DocumentLoader


loader = DocumentLoader()

document = loader.load_document(
    "data/test.txt"
)

print("Source:", document["source"])
print("Text:", document["text"])
