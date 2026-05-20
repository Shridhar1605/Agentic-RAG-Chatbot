from sentence_transformers import SentenceTransformer
import faiss
from rank_bm25 import BM25Okapi
import pickle
import os
import numpy as np

from app.src.models.embedding_model import model

def keyword_search(query, k = 10):
    metadata = pickle.load(open("storage/metadata.pkl", "rb"))
    corpus = [chunk['text'].split() for chunk in metadata]
    bm25 = BM25Okapi(corpus)
    tokens = query.split()
    scores = bm25.get_scores(tokens)
    ranked = sorted(range(len(scores)), key = lambda i: scores[i], reverse = True)
    return ranked[:k]

def boost_with_feedback(query_embedding, indices):
    if not os.path.exists("storage/feedback.pkl"):
        return indices
    if os.path.getsize("storage/feedback.pkl") == 0:
        return indices
    feedback = pickle.load(open("storage/feedback.pkl", "rb"))

    for entry in feedback:
        past_embedding = entry["embedding"]
        similarity = np.dot(query_embedding, past_embedding)
        if similarity > 0.8:
            indices = entry['indices'] + indices
    
    return indices

def retrieve(query):
    
    query_embedding = model.encode(
        ["Represent this sentence for searching relevant passage: " + query]
    )
    faiss.normalize_L2(query_embedding)

    index = faiss.read_index("storage/index.faiss")
    faiss_scores, semantic_indices = index.search(query_embedding, k = 20)

    keyword_indices = keyword_search(query)

    fusion_scores = {}
    k = 60
    for rank, idx in enumerate(semantic_indices[0]):
        sim_score = faiss_scores[0][rank]
        fusion_scores[idx] = fusion_scores.get(idx, 0) + sim_score + 1/(k + rank)
    for rank, idx in enumerate(keyword_indices):
        fusion_scores[idx] = fusion_scores.get(idx, 0) + 1/(k + rank)
    
    fused = sorted(
        fusion_scores, 
        key = fusion_scores.get,
        reverse = True
    )[:20]
    
    fused = boost_with_feedback(query_embedding[0], fused)

    return fused