from sentence_transformers import CrossEncoder
import pickle

def reranker(query, indices, scores):
    reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    chunks = pickle.load(open("metadata.pkl","rb"))
    pairs = [(query, chunks[i]["text"]) for i in indices[0]]
    rerank_scores = reranker.predict(pairs)
    reranked = sorted(
        zip(indices[0], rerank_scores),
        key=lambda x: x[1],
        reverse=True
        )
    top_indices = [[i[0] for i in reranked[:5]]]
    return top_indices
