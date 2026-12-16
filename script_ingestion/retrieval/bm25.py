
import re

from rank_bm25 import BM25Okapi

from script_ingestion.knowledge.chunking import Chunk


class BM25Retriever:
    """
    Performs keyword-based retrieval using the BM25 algorithm.
    """

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks

        # 1. Validate input chunks
        if not self.chunks:
            raise ValueError("No knowledge chunks provided.")

        if not all(isinstance(chunk, Chunk) for chunk in self.chunks):
            raise TypeError("All items must be Chunk objects.")

        if any(
            not isinstance(chunk.text, str) or not chunk.text.strip()
            for chunk in self.chunks
        ):
            raise ValueError("All chunks must contain valid text.")

        # 2. Validate unique chunk IDs
        chunk_ids = [chunk.chunk_id for chunk in self.chunks]

        if len(chunk_ids) != len(set(chunk_ids)):
            raise ValueError("Chunk IDs must be unique.")

        # 3. Tokenize the knowledge corpus
        self.tokenized_corpus = [
            self._tokenize(chunk.text)
            for chunk in self.chunks
        ]

        if any(not tokens for tokens in self.tokenized_corpus):
            raise ValueError(
                "Every chunk must contain at least one searchable token."
            )

        # 4. Build the BM25 index
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """
        Convert text into normalized tokens for BM25 indexing.
        """

        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        text = text.lower()

        tokens = re.findall(r"\b[a-z0-9]+\b", text)

        return tokens

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        where: dict | None = None
    ) -> list[dict]:
        """
        Retrieve the most relevant knowledge chunks using BM25.
        """

        # 1. Validate the query
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if (
            isinstance(top_k, bool)
            or not isinstance(top_k, int)
            or top_k <= 0
        ):
            raise ValueError("top_k must be a positive integer.")

        # 2. Tokenize the visitor's query
        query_tokens = self._tokenize(query.strip())

        if not query_tokens:
            raise ValueError("Query contains no searchable terms.")

        # 3. Calculate BM25 scores for all chunks
        scores = self.bm25.get_scores(query_tokens)

        # 4. Validate metadata filters
        if where is not None:
            if not isinstance(where, dict):
                raise TypeError("where must be a dictionary.")

            if not all(isinstance(key, str) for key in where):
                raise ValueError("Metadata filter keys must be strings.")

            allowed_fields = {
                "source",
                "document_id",
                "chunk_index",
                "concept",
                "modality"
            }

            invalid_fields = set(where.keys()) - allowed_fields

            if invalid_fields:
                raise ValueError(
                    f"Unsupported metadata filters: {invalid_fields}"
                )

        # 5. Rank chunks by their BM25 scores
        ranked_indices = sorted(
            range(len(self.chunks)),
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        for index in ranked_indices:

            chunk = self.chunks[index]

            # 6. Apply metadata filtering
            if where is not None:
                if any(
                    getattr(chunk, key) != value
                    for key, value in where.items()
                ):
                    continue

            score = float(scores[index])

            # 7. Ignore chunks with no positive keyword relevance
            if score <= 0:
                continue

            results.append({
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "metadata": {
                    "source": chunk.source,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "concept": chunk.concept,
                    "modality": chunk.modality
                },
                "bm25_score": score
            })

            if len(results) >= top_k:
                break

        return results



# import re

# from rank_bm25 import BM25Okapi

# from script_ingestion.knowledge.chunking import Chunk


# class BM25Retriever:
#     """
#     Performs keyword-based retrieval using the BM25 algorithm.
#     """

#     def __init__(self, chunks: list[Chunk]):
#         self.chunks = chunks

#         if not self.chunks:
#             raise ValueError("No knowledge chunks provided.")
        
#         if any(
#             not isinstance(chunk.text, str) or not chunk.text.strip()
#             for chunk in self.chunks
#         ):
#             raise ValueError("All chunks must contain valid text.")

#         chunk_ids = [chunk.chunk_id for chunk in self.chunks]

#         if len(chunk_ids) != len(set(chunk_ids)):
#             raise ValueError("Chunk IDs must be unique.")

#         self.tokenized_corpus = [
#             self._tokenize(chunk.text)
#             for chunk in self.chunks
#         ]
#         if any(not tokens for tokens in self.tokenized_corpus):
#             raise ValueError(
#                 "Every chunk must contain at least one searchable token."
#             )

#         self.bm25 = BM25Okapi(self.tokenized_corpus)
    
#     @staticmethod
#     def _tokenize(text: str) -> list[str]:
#         """
#         Convert text into normalized tokens for BM25 indexing.
#         """

#         if not isinstance(text, str):
#             raise TypeError("Text must be a string.")

#         text = text.lower()

#         tokens = re.findall(r"\b[a-z0-9]+\b", text)

#         return tokens

#     def retrieve(
#         self,
#         query: str,
#         top_k: int = 5,
#         where: dict | None = None
#     ) -> list[dict]:
#         """
#         Retrieve the most relevant knowledge chunks using BM25.
#         """

#         # 1. Validate the query
#         if not isinstance(query, str) or not query.strip():
#             raise ValueError("Query cannot be empty.")

#         if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
#             raise ValueError("top_k must be a positive integer.")

#         # 2. Tokenize the visitor's query
#         query_tokens = self._tokenize(query.strip())

#         if not query_tokens:
#             raise ValueError("Query contains no searchable terms.")

#         # 3. Calculate BM25 scores for all chunks
#         scores = self.bm25.get_scores(query_tokens)

#         # 4. Apply metadata filters, if provided
#         if where is not None:
#             if not isinstance(where, dict):
#                 raise TypeError("where must be a dictionary.")
#             if not all(isinstance(key, str) for key in where):
#                 raise ValueError("Metadata filter keys must be strings.")

#             allowed_fields = {
#                 "source",
#                 "document_id",
#                 "chunk_index",
#                 "concept",
#                 "modality"
#             }

#             invalid_fields = set(where.keys()) - allowed_fields

#             if invalid_fields:
#                 raise ValueError(
#                     f"Unsupported metadata filters: {invalid_fields}"
#                 )

#         # 5. Rank chunks by their BM25 scores
#         ranked_indices = sorted(
#             range(len(self.chunks)),
#             key=lambda index: scores[index],
#             reverse=True
#         )

#         results = []

#         for index in ranked_indices:

#             chunk = self.chunks[index]

#             # Apply metadata filtering
#             if where is not None:
#                 if any(
#                     getattr(chunk, key) != value
#                     for key, value in where.items()
#                 ):
#                     continue

#             score = float(scores[index])

#             # Ignore chunks with no keyword relevance
#             if score <= 0:
#                 continue

#             results.append({
#                 "chunk_id": chunk.chunk_id,
#                 "text": chunk.text,
#                 "metadata": {
#                     "source": chunk.source,
#                     "document_id": chunk.document_id,
#                     "chunk_index": chunk.chunk_index,
#                     "concept": chunk.concept,
#                     "modality": chunk.modality
#                 },
#                 "bm25_score": score
#             })

#             if len(results) >= top_k:
#                 break

#         return results

