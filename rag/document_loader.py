
from pathlib import Path
from pypdf import PdfReader


class DocumentLoader:

    def load_document(self, file_path: str):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

        extension = path.suffix.lower()

        if extension == ".txt":
            text = path.read_text(encoding="utf-8")

        elif extension == ".pdf":
            reader = PdfReader(path)

            pages = []

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    pages.append(page_text)

            text = "\n".join(pages)

        else:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        return {
            "source": str(path.resolve()),
            "text": text
        }
