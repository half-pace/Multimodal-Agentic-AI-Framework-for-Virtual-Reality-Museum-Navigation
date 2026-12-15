from pathlib import Path

from script_ingestion.knowledge.chunking import process_okf_directory
from script_ingestion.embeddings.factory import get_embedding_model
from script_ingestion.vector_store.factory import get_vector_store


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

OKF_DIRECTORY = Path("knowledge_base/04_okf/processes")

TOP_K = 5

QUERY = "How is cotton fibre twisted to produce yarn?"


# --------------------------------------------------
# 2. Load knowledge chunks
# --------------------------------------------------

print("\nLoading knowledge chunks...")

chunks = process_okf_directory(OKF_DIRECTORY)

if not chunks:
    raise ValueError("No knowledge chunks were generated.")

print(f"Total chunks loaded: {len(chunks)}")


# --------------------------------------------------
# 3. Load embedding model
# --------------------------------------------------

print("\nLoading embedding model...")

model = get_embedding_model("bge-small")
model.load_model()

print("Embedding model loaded successfully.")


# --------------------------------------------------
# 4. Generate chunk embeddings
# --------------------------------------------------

print("\nGenerating chunk embeddings...")

chunk_texts = [chunk.text for chunk in chunks]

chunk_embeddings = model.embed_documents(chunk_texts)

print(f"Embedding shape: {chunk_embeddings.shape}")

assert len(chunk_embeddings) == len(chunks)


# --------------------------------------------------
# 5. Store chunks in ChromaDB
# --------------------------------------------------

print("\nInitializing vector store...")

vector_store = get_vector_store()

print("Adding chunks to ChromaDB...")

vector_store.add_chunks(
    chunks=chunks,
    embeddings=chunk_embeddings
)

stored_count = vector_store.count()

print(f"Chunks stored: {stored_count}")

assert stored_count >= len(chunks)

print("Chunk storage test passed.")


# --------------------------------------------------
# 6. Test similarity search
# --------------------------------------------------

print("\nTesting similarity search...")

query_embedding = model.embed_queries([QUERY])

results = vector_store.search(
    query_embedding=query_embedding,
    top_k=TOP_K
)

if not results:
    raise AssertionError("Similarity search returned no results.")

print(f"\nQuery: {QUERY}")

for rank, result in enumerate(results, start=1):
    print(f"\nRank: {rank}")
    print(f"Chunk ID: {result['chunk_id']}")
    print(f"Concept: {result['metadata']['concept']}")
    print(f"Distance: {result['distance']:.4f}")
    print(f"Text: {result['text'][:200]}")

print("\nSimilarity search test passed.")


# --------------------------------------------------
# 7. Test metadata filtering
# --------------------------------------------------

print("\nTesting metadata filtering...")

filtered_results = vector_store.search(
    query_embedding=query_embedding,
    top_k=TOP_K,
    where={"concept": "Spinning"}
)

if not filtered_results:
    raise AssertionError("Metadata filtering returned no results.")

for result in filtered_results:
    assert result["metadata"]["concept"] == "Spinning"

print(f"Filtered results: {len(filtered_results)}")
print("Metadata filtering test passed.")


# --------------------------------------------------
# 8. Test persistence
# --------------------------------------------------

print("\nTesting database persistence...")

reopened_store = get_vector_store()

reopened_count = reopened_store.count()

print(f"Original collection count: {stored_count}")
print(f"Reopened collection count: {reopened_count}")

assert reopened_count == stored_count

print("Persistence test passed.")


# --------------------------------------------------
# 9. Final result
# --------------------------------------------------

print("\n" + "=" * 45)
print("ALL VECTOR STORE TESTS PASSED")
print("=" * 45)