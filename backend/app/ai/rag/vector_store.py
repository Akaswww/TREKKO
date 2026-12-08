
import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:

    def __init__(self, dimension=384):

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.chunks = []

    def add(self, embeddings, chunks):

        if len(embeddings) != len(chunks):
            raise ValueError(
                "Embedding and chunk count mismatch"
            )

        self.index.add(
            np.ascontiguousarray(
                embeddings,
                dtype=np.float32
            )
        )

        self.chunks.extend(chunks)

    def search(self, query_embedding, top_k=3):

        if self.index.ntotal == 0:
            return []

        top_k = min(
            top_k, self.index.ntotal
        )

        scores, indices = self.index.search(
            np.ascontiguousarray(
                query_embedding,
                dtype=np.float32
            ),
            top_k
        )

        results = []

        for score, index in zip(
            scores[0], indices[0]
        ):

            if index < 0:
                continue

            results.append({
                **self.chunks[index],
                "similarity": float(score)
            })

        return results

    def save(self, directory):

        directory = Path(directory)

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(directory / "trekko.index")
        )

        with open(
            directory / "chunks.json",
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.chunks,
                file,
                indent=2,
                ensure_ascii=False
            )

    def load(self, directory):

        directory = Path(directory)

        self.index = faiss.read_index(
            str(directory / "trekko.index")
        )

        with open(
            directory / "chunks.json",
            encoding="utf-8"
        ) as file:

            self.chunks = json.load(file)

        if self.index.ntotal != len(self.chunks):
            raise ValueError(
                "Index metadata mismatch"
            )
