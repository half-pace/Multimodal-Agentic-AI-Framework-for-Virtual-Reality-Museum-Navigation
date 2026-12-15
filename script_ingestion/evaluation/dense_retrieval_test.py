from script_ingestion.embeddings.factory import get_embedding_model
from script_ingestion.vector_store.factory import get_vector_store
from script_ingestion.retrieval.dense import DenseRetriever


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

QUERY = "How is cotton fibre twisted to produce yarn?"

TOP_K = 5


# --------------------------------------------------
# 2. Load embedding model
# --------------------------------------------------

print("\nLoading embedding model...")

embedding_model = get_embedding_model("bge-small")
embedding_model.load_model()

print("Embedding model loaded successfully.")


# --------------------------------------------------
# 3. Load persistent vector database
# --------------------------------------------------

print("\nConnecting to ChromaDB...")

vector_store = get_vector_store()

print(f"Stored chunks: {vector_store.count()}")


# --------------------------------------------------
# 4. Initialize Dense Retriever
# --------------------------------------------------

print("\nInitializing Dense Retriever...")

retriever = DenseRetriever(
    embedding_model=embedding_model,
    vector_store=vector_store
)

print("Dense Retriever initialized successfully.")


# --------------------------------------------------
# 5. Perform retrieval
# --------------------------------------------------

print("\nPerforming dense retrieval...")

results = retriever.retrieve(
    query=QUERY,
    top_k=TOP_K
)

if not results:
    raise AssertionError("No retrieval results returned.")

print(f"\nQuery: {QUERY}")
print(f"Retrieved chunks: {len(results)}")


# --------------------------------------------------
# 6. Display ranked results
# --------------------------------------------------

for rank, result in enumerate(results, start=1):

    print(f"\nRank: {rank}")
    print(f"Chunk ID: {result['chunk_id']}")
    print(f"Concept: {result['metadata']['concept']}")
    print(f"Cosine Distance: {result['distance']:.4f}")
    print(f"Cosine Similarity: {result['similarity']:.4f}")
    print(f"Text: {result['text'][:200]}")


# --------------------------------------------------
# 7. Verify similarity scores
# --------------------------------------------------

for result in results:

    expected_similarity = 1.0 - result["distance"]

    assert abs(
        result["similarity"] - expected_similarity
    ) < 1e-6

print("\nSimilarity score validation passed.")


# --------------------------------------------------
# 8. Test metadata filtering
# --------------------------------------------------

print("\nTesting concept filtering...")

filtered_results = retriever.retrieve(
    query=QUERY,
    top_k=TOP_K,
    where={"concept": "Spinning"}
)

if not filtered_results:
    raise AssertionError("No filtered results returned.")

for result in filtered_results:
    assert result["metadata"]["concept"] == "Spinning"

print(f"Filtered results: {len(filtered_results)}")
print("Metadata filtering passed.")


# --------------------------------------------------
# 9. Test invalid queries
# --------------------------------------------------

print("\nTesting invalid query handling...")

try:
    retriever.retrieve("")
except ValueError:
    print("Empty query rejection passed.")
else:
    raise AssertionError("Empty query was not rejected.")


# --------------------------------------------------
# 10. Final result
# --------------------------------------------------

print("\n" + "=" * 45)
print("ALL DENSE RETRIEVAL TESTS PASSED")
print("=" * 45)