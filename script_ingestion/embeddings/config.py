
"""
Embedding model configuration.
"""

DEFAULT_EMBEDDING_MODEL = "bge-small"

SUPPORTED_EMBEDDING_MODELS = {
    "bge-small": {
        "model_name": "BAAI/bge-small-en-v1.5",
        "dimension": 384,
    },
    "bge-m3": {
        "model_name": "BAAI/bge-m3",
        "dimension": 1024,
    },
}
