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
questions = [item["question"] for item in retrieval_questions]

model = FlagModel("BAAI/bge-base-en-v1.5")

chunk_texts = [chunk.text for chunk in all_chunks]
chunk_embeddings = model.encode(chunk_texts)
question_embeddings = model.encode(questions)

for question_index, question in enumerate(questions):

    query_embedding = question_embeddings[question_index]
    
    scores = cosine_similarity(
        [query_embedding],
        chunk_embeddings
    )[0]
    
    ranked_indices = np.argsort(scores)[::-1]
    top_5_indices = ranked_indices[:5]
    
    expected_concept = retrieval_questions[question_index]["expected_concept"]
    
    print(f"\nQuestion: {question}")
    print(f"Expected Concept: {expected_concept}")
    
    for rank, index in enumerate(top_5_indices, start=1):
        chunk = all_chunks[index]
        score = scores[index]
        
        print(f"\nRank: {rank}")
        print(f"Concept: {chunk.concept}")
        print(f"Score: {score:.4f}")
        print(f"Text: {chunk.text}")
       

