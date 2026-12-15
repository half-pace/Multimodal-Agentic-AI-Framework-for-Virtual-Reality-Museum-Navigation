from pathlib import Path

import chromadb
import numpy as np

from script_ingestion.knowledge.chunking import Chunk
from script_ingestion.vector_store.base import BaseVectorStore


class ChromaVectorStore(BaseVectorStore):
    """
    Persistent ChromaDB implementation of the vector-store interface.
    """

    def __init__(
        self,
        persist_directory: Path,
        collection_name: str = "museum_knowledge"
    ):
        self.persist_directory = Path(persist_directory)

        self.persist_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(
        self,
        chunks: list[Chunk],
        embeddings: np.ndarray
    ) -> None:

        if len(chunks) == 0:
            raise ValueError("No chunks provided.")

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        if embeddings.ndim != 2:
            raise ValueError("Embeddings must be a 2D array.")

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match."
            )

        if not np.isfinite(embeddings).all():
            raise ValueError("Embeddings contain invalid values.")

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            if not chunk.chunk_id:
                raise ValueError("Chunk ID cannot be empty.")

            ids.append(chunk.chunk_id)
            documents.append(chunk.text)

            metadatas.append({
                "source": chunk.source,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "concept": chunk.concept,
                "modality": chunk.modality
            })

        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate chunk IDs found.")

        # Use upsert so repeated ingestion updates existing chunks.
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=documents,
            metadatas=metadatas
        )

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        where: dict | None = None
    ) -> list[dict]:

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        if query_embedding.ndim != 2 or query_embedding.shape[0] != 1:
            raise ValueError(
                "Query embedding must contain exactly one vector."
            )

        if not np.isfinite(query_embedding).all():
            raise ValueError("Query embedding contains invalid values.")

        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=top_k,
            where=where,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        retrieved_chunks = []

        for i in range(len(results["ids"][0])):
            retrieved_chunks.append({
                "chunk_id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]
            })

        return retrieved_chunks

    def delete(self, chunk_ids: list[str]) -> None:

        if not chunk_ids:
            return

        self.collection.delete(ids=chunk_ids)

    def count(self) -> int:
        return self.collection.count()