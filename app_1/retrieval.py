import faiss
import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
from .hybrid_search import keyword_search
def retrieval(query):
    model = SentenceTransformer("BAAI/bge-large-en")
    index = faiss.read_index("index.faiss")
    query_embedding = model.encode(
        "Represent this sentence for searching relevant passages: " + query
    )
    faiss.normalize_L2(query_embedding)
    faiss_scores, semantic_indices = index.search(query_embedding, k = 20)
    semantic_indices = semantic_indices[0]

    keyword_indices = keyword_search(query)
    
    fusion_scores = {}
    k = 60
    for rank, idx in enumerate(semantic_indices):
        fusion_scores[idx] = fusion_scores.get(idx, 0) + 1/(k + rank)
    for rank, idx in enumerate(keyword_indices):
        fusion_scores[idx] = fusion_scores.get(idx, 0) + 1/(k + rank)
    
    fused = sorted(
        fusion_scores, 
        key=fusion_scores.get, 
        reverse=True
    )[:20]

    fused = boost_with_feedback(query_embedding[0], fused)

    return faiss_scores, [fused]

def boost_with_feedback(query_embedding, indices):
    if not os.path.exists("feedback.pkl"):
        return indices
    feedback = pickle.load(open("feedback.pkl", "rb"))

    for entry in feedback:
        past_embedding = entry["embedding"]
        similarity = np.dot(query_embedding, past_embedding)
        if similarity > 0.8:
            indices = entry["indices"] + indices

    return indices