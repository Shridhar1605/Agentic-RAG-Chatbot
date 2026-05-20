import os
import pickle
import faiss

def store(embeddings):
    dimension = embeddings.shape[1]

    if os.path.exists("storage/index.faiss"):
        index = faiss.read_index("storage/index.faiss")
    
    else:
        index = faiss.IndexHNSWFlat(dimension, 32)
    
    index.add(embeddings)
    faiss.write_index(index, "storage/index.faiss")