
from abc import ABC, abstractmethod
import numpy as np


class BaseEmbeddingModel(ABC):
    """
    Common interface for all embedding models.
    """

    @abstractmethod
    def load_model(self):
        """Load the embedding model."""
        pass

    @abstractmethod
    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Generate embeddings for knowledge chunks."""
        pass

    @abstractmethod
    def embed_queries(self, queries: list[str]) -> np.ndarray:
        """Generate embeddings for visitor questions."""
        pass
