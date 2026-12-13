"""Imports"""
from script_ingestion.knowledge.chunking import process_okf_directory
from script_ingestion.evaluation.retrieval_questions import retrieval_questions
from pathlib import Path
from FlagEmbedding import FlagModel
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

"""Functions"""
okf_directory = Path("knowledge_base/04_okf/processes")
all_chunks = process_okf_directory(okf_directory)
for chunk in all_chunks:
    if chunk.concept == "Spinning":
        print(f"Chunk ID: {chunk.chunk_id}")
        print(f"Chunk Index: {chunk.chunk_index}")
        print(f"Text: {chunk.text}")
        print("-" * 60)
questions = [item["question"] for item in retrieval_questions]

model = FlagModel("BAAI/bge-base-en-v1.5")

chunk_texts = [chunk.text for chunk in all_chunks]
chunk_embeddings = model.encode(chunk_texts)
question_embeddings = model.encode(questions)

retrieval_ranks = []

for question_index, question in enumerate(questions):

    query_embedding = question_embeddings[question_index]
    
    scores = cosine_similarity(
        [query_embedding],
        chunk_embeddings
    )[0]
    
    ranked_indices = np.argsort(scores)[::-1]
    expected_concept = retrieval_questions[question_index]["expected_concept"]
    
    matching_ranks = [
        rank for rank, index in enumerate(ranked_indices, start=1) if all_chunks[index].concept == expected_concept
    ]
    
    if matching_ranks:
        retrieval_ranks.append(matching_ranks[0])
    else:
        retrieval_ranks.append(None)
    
    top_5_indices = ranked_indices[:5]
    
    
    
    print(f"\nQuestion: {question}")
    print(f"Expected Concept: {expected_concept}")
    
    for rank, index in enumerate(top_5_indices, start=1):
        chunk = all_chunks[index]
        score = scores[index]
        
        print(f"\nRank: {rank}")
        print(f"Concept: {chunk.concept}")
        print(f"Score: {score:.4f}")
        print(f"Text: {chunk.text}")
        

total_questions = len(retrieval_ranks)

recall_at_1 = sum(
    rank is not None and rank <= 1 for rank in retrieval_ranks
) / total_questions

recall_at_3 = sum(
    rank is not None and rank <= 3 for rank in retrieval_ranks
) / total_questions

recall_at_5 = sum(
    rank is not None and rank <= 5 for rank in retrieval_ranks
) / total_questions

mrr = sum(
    1 / rank if rank is not None else 0 for rank in retrieval_ranks
) / total_questions

print("\n========== RETRIEVAL METRICS ==========")
print(f"Recall@1: {recall_at_1:.4f}")
print(f"Recall@3: {recall_at_3:.4f}")
print(f"Recall@5: {recall_at_5:.4f}")
print(f"MRR:      {mrr:.4f}")
print("======================================")

