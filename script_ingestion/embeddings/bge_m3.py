
import numpy as np
from FlagEmbedding import BGEM3FlagModel

from script_ingestion.embeddings.base import BaseEmbeddingModel


class BGEM3Embedding(BaseEmbeddingModel):
    """
    BGE-M3 embedding model implementation.

    Model: BAAI/bge-m3
    Dense embedding dimension: 1024
    """

    def __init__(self):
        self.model = None
        self.model_name = "BAAI/bge-m3"

    def load_model(self):
        """Load the BGE-M3 model."""

        if self.model is None:
            self.model = BGEM3FlagModel(
                self.model_name,
                use_fp16=False
            )

        return self.model

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Generate dense embeddings for knowledge chunks."""

        if self.model is None:
            self.load_model()

        embeddings = self.model.encode(
            texts,
            batch_size=12,
            max_length=8192
        )["dense_vecs"]

        return np.asarray(embeddings, dtype=np.float32)

    def embed_queries(self, queries: list[str]) -> np.ndarray:
        """Generate dense embeddings for visitor questions."""

        if self.model is None:
            self.load_model()

        embeddings = self.model.encode(
            queries,
            batch_size=12,
            max_length=8192
        )["dense_vecs"]

        return np.asarray(embeddings, dtype=np.float32)
