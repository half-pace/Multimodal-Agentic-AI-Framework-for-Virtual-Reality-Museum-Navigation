from script_ingestion.embeddings.base import BaseEmbeddingModel
from script_ingestion.embeddings.bge_small import BGESmallEmbedding
from script_ingestion.embeddings.bge_m3 import BGEM3Embedding


def get_embedding_model(model_name: str) -> BaseEmbeddingModel:
    """
    Return the requested embedding model.

    Supported models:
    - bge-small
    - bge-m3
    """

    model_name = model_name.lower().strip()

    if model_name == "bge-small":
        return BGESmallEmbedding()

    elif model_name == "bge-m3":
        return BGEM3Embedding()

    else:
        raise ValueError(
            f"Unsupported embedding model: {model_name}"
        )