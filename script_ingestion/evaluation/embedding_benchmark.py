
"""1. Imports"""

from pathlib import Path

import numpy as np
# #from FlagEmbedding import FlagModel
# from FlagEmbedding import BGEM3FlagModel
from script_ingestion.embeddings.factory import get_embedding_model
from script_ingestion.embeddings.config import (
    DEFAULT_EMBEDDING_MODEL,
    SUPPORTED_EMBEDDING_MODELS,
)

from sklearn.metrics.pairwise import cosine_similarity

from script_ingestion.knowledge.chunking import process_okf_directory
from script_ingestion.evaluation.retrieval_questions import retrieval_questions


"""2. Configuration"""

OKF_DIRECTORY = Path("knowledge_base/04_okf/processes")

#MODEL_NAME = "BAAI/bge-base-en-v1.5" (testing of this model done)
#MODEL_NAME = "BAAI/bge-small-en-v1.5" (testing of this model done)
#MODEL_NAME = "BAAI/bge-large-en-v1.5" #(testing of this model done)
#MODEL_NAME = "BAAI/bge-m3"

# Select the embedding model from config.py
MODEL_KEY = DEFAULT_EMBEDDING_MODEL

if MODEL_KEY not in SUPPORTED_EMBEDDING_MODELS:
    raise ValueError(f"Unsupported embedding model: {MODEL_KEY}")

MODEL_NAME = SUPPORTED_EMBEDDING_MODELS[MODEL_KEY]["model_name"]

SHOW_CHUNKS = False
SHOW_TOP_RESULTS = True

TOP_K = 5


"""3. Load Knowledge Chunks"""

all_chunks = process_okf_directory(OKF_DIRECTORY)

#Verify Chunk ID uniqueness
chunk_ids = [chunk.chunk_id for chunk in all_chunks]

unique_chunk_ids = set(chunk_ids)

print("\n========== CHUNK ID VALIDATION ==========")
print(f"Total chunks: {len(chunk_ids)}")
print(f"Unique IDs: {len(unique_chunk_ids)}")
print(f"Duplicate IDs: {len(chunk_ids) - len(unique_chunk_ids)}")

if len(chunk_ids) != len(unique_chunk_ids):
    raise ValueError("Duplicate chunk IDs detected!")

print("All chunk IDs are unique.")
print("=========================================")

if not all_chunks:
    raise ValueError("No chunks were generated. Check the OKF directory.")

if not retrieval_questions:
    raise ValueError("No retrieval questions were found.")

print(f"Total chunks: {len(all_chunks)}")
print(f"Total questions: {len(retrieval_questions)}")


"""4. Optional Chunk Inspection"""

if SHOW_CHUNKS:
    for chunk in all_chunks:
        if chunk.concept == "Spinning":
            print(f"\nChunk ID: {chunk.chunk_id}")
            print(f"Chunk Index: {chunk.chunk_index}")
            print(f"Text: {chunk.text}")
            print("-" * 60)


"""5. Load Embedding Model"""

#print(f"\nLoading model: {MODEL_NAME}")

# model = FlagModel(
#     MODEL_NAME,
#     query_instruction_for_retrieval=(
#         "Represent this sentence for searching relevant passages:"
#     )
# )

# model = BGEM3FlagModel(
#     MODEL_NAME,
#     use_fp16=False
# )

print(f"\nLoading model: {MODEL_NAME}")

model = get_embedding_model(MODEL_KEY)

model.load_model()


"""6. Generate Embeddings"""

# chunk_texts = [chunk.text for chunk in all_chunks]
# questions = [item["question"] for item in retrieval_questions]

# #chunk_embeddings = model.encode_corpus(chunk_texts)
# #question_embeddings = model.encode_queries(questions)

# chunk_embeddings = model.encode(
#     chunk_texts,
#     batch_size=12,
#     max_length=8192
# )["dense_vecs"]

# question_embeddings = model.encode(
#     questions,
#     batch_size=12,
#     max_length=8192    
# )["dense_vecs"]

# print(f"Chunk embeddings shape: {chunk_embeddings.shape}")
# print(f"Question embeddings shape: {question_embeddings.shape}")

chunk_texts = [chunk.text for chunk in all_chunks]
questions = [item["question"] for item in retrieval_questions]

chunk_embeddings = model.embed_documents(chunk_texts)

question_embeddings = model.embed_queries(questions)

print(f"Chunk embeddings shape: {chunk_embeddings.shape}")
print(f"Question embeddings shape: {question_embeddings.shape}")

"""7. Perform Retrieval"""

retrieval_ranks = []

for question_index, question in enumerate(questions):

    query_embedding = question_embeddings[question_index]

    scores = cosine_similarity(
        [query_embedding],
        chunk_embeddings
    )[0]

    ranked_indices = np.argsort(scores)[::-1]

    expected_concept = retrieval_questions[question_index][
        "expected_concept"
    ]

    matching_ranks = [
        rank
        for rank, index in enumerate(ranked_indices, start=1)
        if all_chunks[index].concept == expected_concept
    ]

    if matching_ranks:
        retrieval_ranks.append(matching_ranks[0])
    else:
        retrieval_ranks.append(None)

    print(f"\nQuestion: {question}")
    print(f"Expected Concept: {expected_concept}")

    if SHOW_TOP_RESULTS:
        for rank, index in enumerate(
            ranked_indices[:TOP_K], start=1
        ):
            chunk = all_chunks[index]
            score = scores[index]

            print(f"\nRank: {rank}")
            print(f"Concept: {chunk.concept}")
            print(f"Score: {score:.4f}")
            print(f"Text: {chunk.text}")


"""8. Calculate Retrieval Metrics"""

total_questions = len(retrieval_ranks)

recall_at_1 = sum(
    rank is not None and rank <= 1
    for rank in retrieval_ranks
) / total_questions

recall_at_3 = sum(
    rank is not None and rank <= 3
    for rank in retrieval_ranks
) / total_questions

recall_at_5 = sum(
    rank is not None and rank <= 5
    for rank in retrieval_ranks
) / total_questions

mrr = sum(
    1 / rank if rank is not None else 0
    for rank in retrieval_ranks
) / total_questions


"""9. Display Results"""

print("\n========== RETRIEVAL METRICS ==========")
print(f"Model:    {MODEL_NAME}")
print(f"Recall@1: {recall_at_1:.4f}")
print(f"Recall@3: {recall_at_3:.4f}")
print(f"Recall@5: {recall_at_5:.4f}")
print(f"MRR:      {mrr:.4f}")
print("======================================")
