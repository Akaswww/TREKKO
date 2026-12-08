
class TextChunker:

    def __init__(
        self,
        chunk_size=120,
        overlap=25
    ):

        if not 0 <= overlap < chunk_size:
            raise ValueError("Invalid overlap")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, documents):

        chunks = []

        step = self.chunk_size - self.overlap

        for document in documents:

            words = document["text"].split()

            for start in range(0, len(words), step):

                end = min(
                    start + self.chunk_size,
                    len(words)
                )

                text = " ".join(
                    words[start:end]
                )

                chunks.append({
                    "chunk_id": len(chunks),
                    "source": document["source"],
                    "text": text
                })

                if end == len(words):
                    break

        return chunks
