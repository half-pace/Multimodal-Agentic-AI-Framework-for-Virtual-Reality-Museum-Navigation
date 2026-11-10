"""Imports"""
from FlagEmbedding import FlagModel
from sklearn.metrics.pairwise import cosine_similarity

"""Functions"""

model = FlagModel("BAAI/bge-base-en-v1.5")

sentences = [
    "Cotton seeds are removed during ginning.",
    "Ginning is used to clean cotton before weaving.",
    "The loom is prepared for weaving."
]

embeddings = model.encode(sentences)

similarities = cosine_similarity(embeddings)

# print(type(embeddings))
# print(embeddings.shape)
print(similarities)
