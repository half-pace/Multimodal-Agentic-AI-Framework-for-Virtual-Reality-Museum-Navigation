"""Imports"""
from FlagEmbedding import FlagModel

"""Functions"""

model = FlagModel("BAAI/bge-base-en-v1.5")

sentences = [
    "Cotton seeds are removed during ginning.",
    "Ginning is used to clean cotton before weaving.",
    "The loom is prepared for weaving."
]

embeddings = model.encode(sentences)

print(type(embeddings))
print(embeddings.shape)