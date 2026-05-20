import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-large-en")

def save_feedback(query, good_indices):
    query_embedding = model.encode(
        ["Represent this sentence for searching relevant passages: " + query]
    )[0]

    if os.path.exists("feedback.pkl"):
        feedback = pickle.load(open("feedback.pkl", "rb"))
    else:
        feedback = []

    feedback.append({
        "embdding": query_embedding,
        "indices": good_indices
    })

    pickle.dump("feedback.pkl", "wb")