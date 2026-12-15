"""
Vector database configuration.
"""

DEFAULT_VECTOR_STORE = "chroma"

VECTOR_STORE_CONFIG = {
    "chroma": {
        "persist_directory": "knowledge_base/05_vector_store",
        "collection_name": "museum_knowledge",
    }
}