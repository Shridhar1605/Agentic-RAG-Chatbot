import faiss
import os
import numpy as np
def store(embeddings):
    dimension = embeddings.shape[1]
    
    if os.path.exists("index.faiss"):
        index = faiss.read_index("index.faiss")
        index.add(embeddings)
    else:
        index = faiss.IndexHNSWFlat(dimension, 32)
        index.add(embeddings)

    faiss.write_index(index, "index.faiss")