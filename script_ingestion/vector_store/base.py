from abc import ABC, abstractmethod
import numpy as np

from script_ingestion.knowledge.chunking import Chunk


class BaseVectorStore(ABC):
    """
    Common interface for all vector database implementations.
    """

    @abstractmethod
    def add_chunks(
        self,
        chunks: list[Chunk],
        embeddings: np.ndarray
    ) -> None:
        """
        Store knowledge chunks and their corresponding embeddings.
        """
        pass

    @abstractmethod
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        where: dict | None = None
    ) -> list[dict]:
        """
        Retrieve the most relevant chunks using vector similarity.
        """
        pass

    @abstractmethod
    def delete(self, chunk_ids: list[str]) -> None:
        """
        Delete chunks using their unique IDs.
        """
        pass

    @abstractmethod
    def count(self) -> int:
        """
        Return the total number of stored chunks.
        """
        pass