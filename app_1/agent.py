from .query_rewrite import rewrite_query
from .retrieval import retrieval
from .rerank import reranker
from .llm import llm
from .feedback import save_feedback
import pickle

metadata = pickle.load(open("metadata.pkl", "rb"))

def agentic_search(query):
    for attempt in range(3):
        rewritten = rewrite_query(query)
        scores, indices = retrieval(rewritten)
        reranked = reranker(rewritten, indices, scores)
        answer = llm(reranked,scores, metadata, query)
        if good_answer(answer, indices, metadata, scores):
            return answer
            save_feedback(query, reranked)
    return answer

def good_answer(answer, indices, metadata, scores):
    confidence = sum(i for i in scores) /5
    if confidence < 0.65:
        return False
    
    context = ""
    for i in indices[0]:
        context += metadata[i]["text"]
    
    overlap = sum(
        word.lower() in context.lower() for word in answer.split()
    )

    ratio = overlap/len(answer.split())

    if ratio < 0.3:
        return False
    
    return True