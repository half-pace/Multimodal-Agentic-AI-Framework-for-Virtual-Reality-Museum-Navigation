from script_ingestion.embeddings.base import BaseEmbeddingModel
from script_ingestion.vector_store.base import BaseVectorStore


class DenseRetriever:
    """
    Performs dense vector retrieval using an embedding model
    and a vector database.
    """

    def __init__(
        self,
        embedding_model: BaseEmbeddingModel,
        vector_store: BaseVectorStore
    ):
        self.embedding_model = embedding_model
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        where: dict | None = None
    ) -> list[dict]:
        """
        Convert a visitor query into an embedding and retrieve
        the most relevant knowledge chunks.
        """

        # 1. Validate query
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        # 2. Generate query embedding
        query_embedding = self.embedding_model.embed_queries(
            [query.strip()]
        )

        # 3. Search vector database
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            where=where
        )

        # 4. Convert cosine distance into similarity
        for result in results:
            distance = result["distance"]
            result["similarity"] = 1.0 - distance

        return results