
import numpy as np
from FlagEmbedding import FlagModel

from script_ingestion.embeddings.base import BaseEmbeddingModel


class BGESmallEmbedding(BaseEmbeddingModel):
    """
    BGE-small embedding model implementation.

    Model: BAAI/bge-small-en-v1.5
    Embedding dimension: 384
    """

    def __init__(self):
        self.model = None
        self.model_name = "BAAI/bge-small-en-v1.5"

    def load_model(self):
        """Load the BGE-small model."""

        if self.model is None:
            self.model = FlagModel(
                self.model_name,
                query_instruction_for_retrieval="Represent this sentence for searching relevant passages:",
                use_fp16=False
            )

        return self.model

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        """Generate embeddings for knowledge chunks."""

        if self.model is None:
            self.load_model()

        embeddings = self.model.encode(texts)

        return np.asarray(embeddings, dtype=np.float32)

    def embed_queries(self, queries: list[str]) -> np.ndarray:
        """Generate embeddings for visitor questions."""

        if self.model is None:
            self.load_model()

        embeddings = self.model.encode_queries(queries)

        return np.asarray(embeddings, dtype=np.float32)
