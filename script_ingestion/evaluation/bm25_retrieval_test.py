
from pathlib import Path

from script_ingestion.evaluation.retrieval_questions import retrieval_questions
from script_ingestion.knowledge.chunking import process_okf_directory
from script_ingestion.retrieval.bm25 import BM25Retriever


OKF_DIRECTORY = Path("knowledge_base/04_okf/processes")

TOP_K = 5


def main():

    # 1. Load knowledge chunks from the OKF directory
    chunks = process_okf_directory(OKF_DIRECTORY)

    if not chunks:
        raise ValueError("No knowledge chunks found.")

    print(f"Total knowledge chunks loaded: {len(chunks)}")

    # 2. Initialize BM25 retriever
    retriever = BM25Retriever(chunks)

    print("BM25 retriever initialized successfully.")

    # 3. Test BM25 retrieval
    query = "How is cotton fibre twisted to produce yarn?"

    results = retriever.retrieve(
        query=query,
        top_k=TOP_K
    )

    print(f"\nVisitor Query: {query}")
    print("\nTop BM25 Results:")

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print(f"Chunk ID: {result['chunk_id']}")
        print(f"Concept: {result['metadata']['concept']}")
        print(f"BM25 Score: {result['bm25_score']:.4f}")
        print(f"Text: {result['text'][:300]}")

    # 4. Evaluate BM25 using the retrieval question dataset
    print("\n\nBM25 Evaluation Results")
    print("=" * 50)

    if not retrieval_questions:
        raise ValueError("No evaluation questions provided.")

    correct_at_1 = 0
    correct_at_3 = 0
    correct_at_5 = 0
    reciprocal_rank_sum = 0

    for item in retrieval_questions:

        query = item["question"]
        expected_concept = item["expected_concept"]

        results = retriever.retrieve(
            query=query,
            top_k=TOP_K
        )

        retrieved_concepts = [
            result["metadata"]["concept"]
            for result in results
        ]

        if (
            retrieved_concepts
            and retrieved_concepts[0] == expected_concept
        ):
            correct_at_1 += 1

        if expected_concept in retrieved_concepts[:3]:
            correct_at_3 += 1

        if expected_concept in retrieved_concepts[:5]:
            correct_at_5 += 1

        for rank, concept in enumerate(retrieved_concepts, start=1):
            if concept == expected_concept:
                reciprocal_rank_sum += 1 / rank
                break

    total_questions = len(retrieval_questions)

    print(f"Total Questions: {total_questions}")
    print(f"Recall@1: {correct_at_1 / total_questions:.4f}")
    print(f"Recall@3: {correct_at_3 / total_questions:.4f}")
    print(f"Recall@5: {correct_at_5 / total_questions:.4f}")
    print(f"MRR: {reciprocal_rank_sum / total_questions:.4f}")

    # 5. Test metadata filtering
    print("\n\nBM25 Metadata Filtering Test")
    print("=" * 50)

    filter_query = (
        "How is cotton spun into thread using the traditional spinning method?"
    )

    filtered_results = retriever.retrieve(
        query=filter_query,
        top_k=TOP_K,
        where={"concept": "Spinning"}
    )

    print(f"Query: {filter_query}")
    print("Filter: concept = Spinning")

    for rank, result in enumerate(filtered_results, start=1):
        print(f"\nRank: {rank}")
        print(f"Concept: {result['metadata']['concept']}")
        print(f"BM25 Score: {result['bm25_score']:.4f}")
        print(f"Chunk ID: {result['chunk_id']}")

    if filtered_results and all(
        result["metadata"]["concept"] == "Spinning"
        for result in filtered_results
    ):
        print("\nMetadata filtering passed.")
    else:
        raise AssertionError(
            "Metadata filtering failed or returned no results."
        )

    # 6. Test invalid inputs
    print("\n\nBM25 Input Validation Tests")
    print("=" * 50)

    # Test 1: Empty query
    try:
        retriever.retrieve("")
    except ValueError:
        print("Empty query validation passed.")
    else:
        raise AssertionError("Empty query validation failed.")

    # Test 2: Query containing no searchable terms
    try:
        retriever.retrieve("!!! ???")
    except ValueError:
        print("Invalid token query validation passed.")
    else:
        raise AssertionError("Invalid token query validation failed.")

    # Test 3: Invalid top_k
    try:
        retriever.retrieve("cotton spinning", top_k=0)
    except ValueError:
        print("Invalid top_k validation passed.")
    else:
        raise AssertionError("Invalid top_k validation failed.")

    # Test 4: Invalid metadata field
    try:
        retriever.retrieve(
            "cotton spinning",
            where={"invalid_field": "value"}
        )
    except ValueError:
        print("Invalid metadata filter validation passed.")
    else:
        raise AssertionError("Invalid metadata filter validation failed.")

    # Test 5: Invalid metadata filter type
    try:
        retriever.retrieve(
            "cotton spinning",
            where="Spinning"
        )
    except TypeError:
        print("Invalid metadata filter type validation passed.")
    else:
        raise AssertionError("Invalid metadata filter type validation failed.")

    print("\nAll BM25 input validation tests passed.")


if __name__ == "__main__":
    main()



# from pathlib import Path
# from script_ingestion.evaluation.retrieval_questions import retrieval_questions
# from script_ingestion.knowledge.chunking import process_okf_directory
# from script_ingestion.retrieval.bm25 import BM25Retriever

# OKF_DIRECTORY = Path("knowledge_base/04_okf/processes")

# TOP_K = 5

# def main():

#     # 1. Load knowledge chunks from the OKF directory
#     chunks = process_okf_directory(OKF_DIRECTORY)

#     if not chunks:
#         raise ValueError("No knowledge chunks found.")

#     print(f"Total knowledge chunks loaded: {len(chunks)}")

#     # 2. Initialize BM25 retriever
#     retriever = BM25Retriever(chunks)

#     print("BM25 retriever initialized successfully.")
    
#         # 3. Test BM25 retrieval
#     query = "How is cotton fibre twisted to produce yarn?"

#     results = retriever.retrieve(
#         query=query,
#         top_k=TOP_K
#     )

#     print(f"\nVisitor Query: {query}")
#     print("\nTop BM25 Results:")

#     for rank, result in enumerate(results, start=1):
#         print(f"\nRank: {rank}")
#         print(f"Chunk ID: {result['chunk_id']}")
#         print(f"Concept: {result['metadata']['concept']}")
#         print(f"BM25 Score: {result['bm25_score']:.4f}")
#         print(f"Text: {result['text'][:300]}")
        
#         # 4. Evaluate BM25 using the retrieval question dataset

#     print("\n\nBM25 Evaluation Results")
#     print("=" * 50)

#     correct_at_1 = 0
#     correct_at_3 = 0
#     correct_at_5 = 0
#     reciprocal_rank_sum = 0

#     for item in retrieval_questions:

#         query = item["question"]
#         expected_concept = item["expected_concept"]

#         results = retriever.retrieve(
#             query=query,
#             top_k=TOP_K
#         )

#         retrieved_concepts = [
#             result["metadata"]["concept"]
#             for result in results
#         ]

#         if retrieved_concepts and retrieved_concepts[0] == expected_concept:
#             correct_at_1 += 1

#         if expected_concept in retrieved_concepts[:3]:
#             correct_at_3 += 1

#         if expected_concept in retrieved_concepts[:5]:
#             correct_at_5 += 1

#         for rank, concept in enumerate(retrieved_concepts, start=1):
#             if concept == expected_concept:
#                 reciprocal_rank_sum += 1 / rank
#                 break

#     total_questions = len(retrieval_questions)

#     print(f"Total Questions: {total_questions}")
#     print(f"Recall@1: {correct_at_1 / total_questions:.4f}")
#     print(f"Recall@3: {correct_at_3 / total_questions:.4f}")
#     print(f"Recall@5: {correct_at_5 / total_questions:.4f}")
#     print(f"MRR: {reciprocal_rank_sum / total_questions:.4f}")
    
#         # 5. Test metadata filtering

#     print("\n\nBM25 Metadata Filtering Test")
#     print("=" * 50)

#     filter_query = (
#         "How is cotton spun into thread using the traditional spinning method?"
#     )

#     filtered_results = retriever.retrieve(
#         query=filter_query,
#         top_k=TOP_K,
#         where={"concept": "Spinning"}
#     )

#     print(f"Query: {filter_query}")
#     print("Filter: concept = Spinning")

#     for rank, result in enumerate(filtered_results, start=1):
#         print(f"\nRank: {rank}")
#         print(f"Concept: {result['metadata']['concept']}")
#         print(f"BM25 Score: {result['bm25_score']:.4f}")
#         print(f"Chunk ID: {result['chunk_id']}")

#     if all(
#         result["metadata"]["concept"] == "Spinning"
#         for result in filtered_results
#     ):
#         print("\nMetadata filtering passed.")
#     else:
#         raise AssertionError("Metadata filtering failed.")
    
#         # 6. Test invalid inputs

#     print("\n\nBM25 Input Validation Tests")
#     print("=" * 50)

#     # Test 1: Empty query
#     try:
#         retriever.retrieve("")
#     except ValueError:
#         print("Empty query validation passed.")
#     else:
#         raise AssertionError("Empty query validation failed.")

#     # Test 2: Query containing no searchable terms
#     try:
#         retriever.retrieve("!!! ???")
#     except ValueError:
#         print("Invalid token query validation passed.")
#     else:
#         raise AssertionError("Invalid token query validation failed.")

#     # Test 3: Invalid top_k
#     try:
#         retriever.retrieve("cotton spinning", top_k=0)
#     except ValueError:
#         print("Invalid top_k validation passed.")
#     else:
#         raise AssertionError("Invalid top_k validation failed.")

#     # Test 4: Invalid metadata field
#     try:
#         retriever.retrieve(
#             "cotton spinning",
#             where={"invalid_field": "value"}
#         )
#     except ValueError:
#         print("Invalid metadata filter validation passed.")
#     else:
#         raise AssertionError("Invalid metadata filter validation failed.")

#     # Test 5: Invalid metadata filter type
#     try:
#         retriever.retrieve(
#             "cotton spinning",
#             where="Spinning"
#         )
#     except TypeError:
#         print("Invalid metadata filter type validation passed.")
#     else:
#         raise AssertionError("Invalid metadata filter type validation failed.")

#     print("\nAll BM25 input validation tests passed.")


# if __name__ == "__main__":
#     main()