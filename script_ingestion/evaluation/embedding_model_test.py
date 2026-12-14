
from embeddings.factory import get_embedding_model
from embeddings.config import (
    DEFAULT_EMBEDDING_MODEL,
    SUPPORTED_EMBEDDING_MODELS,
)


def test_model_factory():
    print("Testing embedding model factory...")

    small_model = get_embedding_model("bge-small")
    assert small_model.__class__.__name__ == "BGESmallEmbedding"

    m3_model = get_embedding_model("bge-m3")
    assert m3_model.__class__.__name__ == "BGEM3Embedding"

    print("Model selection tests passed.")

    assert DEFAULT_EMBEDDING_MODEL == "bge-small"

    for model_name, config in SUPPORTED_EMBEDDING_MODELS.items():
        print(
            f"{model_name}: "
            f"{config['model_name']} | "
            f"Dimension: {config['dimension']}"
        )

    try:
        get_embedding_model("unknown-model")
    except ValueError:
        print("Invalid model rejection test passed.")
    else:
        raise AssertionError("Unsupported model was not rejected.")


if __name__ == "__main__":
    test_model_factory()
