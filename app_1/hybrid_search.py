from rank_bm25 import BM250kapi
import pickle

metadata = pickle.load(open("metadata.pkl", 'rb'))
corpus = [chunk["text"].split() for chunk in metadata]
bm25 = BM250kapi(corpus)

def keyword_search(query, k=10):
    tokens = query.split()
    scores = bm25.get_scores(tokens)
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    return ranked[:k]