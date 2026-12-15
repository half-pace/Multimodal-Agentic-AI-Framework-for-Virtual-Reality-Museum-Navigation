from script_ingestion.vector_store.base import BaseVectorStore
from script_ingestion.vector_store.chroma_store import ChromaVectorStore

from script_ingestion.vector_store.config import (
    DEFAULT_VECTOR_STORE,
    VECTOR_STORE_CONFIG,
)


def get_vector_store(
    store_name: str = DEFAULT_VECTOR_STORE
) -> BaseVectorStore:

    store_name = store_name.lower().strip()

    if store_name not in VECTOR_STORE_CONFIG:
        raise ValueError(
            f"Unsupported vector store: {store_name}"
        )

    config = VECTOR_STORE_CONFIG[store_name]

    if store_name == "chroma":
        return ChromaVectorStore(
            persist_directory=config["persist_directory"],
            collection_name=config["collection_name"],
        )

    raise ValueError(
        f"Vector store implementation not available: {store_name}"
    )