
from pathlib import Path


class DocumentLoader:

    def load(self, directory):

        directory = Path(directory)

        if not directory.exists():
            raise FileNotFoundError(directory)

        documents = []

        for path in sorted(directory.rglob("*")):

            if path.suffix.lower() not in {
                ".txt", ".md"
            }:
                continue

            if not path.is_file():
                continue

            text = path.read_text(
                encoding="utf-8"
            ).strip()

            if not text:
                continue

            documents.append({
                "source": str(
                    path.relative_to(directory)
                ),
                "text": text
            })

        return documents
