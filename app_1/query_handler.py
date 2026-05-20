import pickle 
from .retrieval import retrieval
from .rerank import reranker
from .llm import llm
from .query_rewrite import rewrite_query

metadata = pickle.load(open("metadata.pkl", "rb"))  


def query_handler(query):
    query_mod = rewrite_query(query)
    scores, indices = retrieval(query_mod)
    reranked_indices = reranker(query_mod, indices, scores)
    llm(reranked_indices, scores, metadata, query_mod)