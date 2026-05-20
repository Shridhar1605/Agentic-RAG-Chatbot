import asyncio
import os
import pickle

from app.src.llm.rewrite import rewrite
from app.src.retrieval.retrieval import retrieve
from app.src.retrieval.rerank import rerank
from app.src.llm.llm import llm, llm_stream, compute_confidence, load_session_memory
from app.src.models.embedding_model import model


# ---------------------------------------------------------------------------
# Blocking agent (original — kept for /chat legacy endpoint)
# ---------------------------------------------------------------------------

def agentic_search(query: str, session_id: str = "global") -> str:
    if not os.path.exists("storage/metadata.pkl"):
        return "No documents uploaded yet. Please upload a PDF first."
    metadata = pickle.load(open("storage/metadata.pkl", "rb"))

    for attempt in range(3):
        query_mod = rewrite(query)
        indices = retrieve(query_mod)
        rerank_indices, rank = rerank(query, indices)
        answer = llm(rerank_indices, rank, query, metadata, session_id)
        if good_answer(answer, rerank_indices, metadata, rank):
            save_feedback(query, rerank_indices)
            return answer
    return answer


# ---------------------------------------------------------------------------
# Streaming agent — async generator, yields LLM tokens
# ---------------------------------------------------------------------------

async def agentic_search_stream(query: str, session_id: str):
    """
    Async generator that:
      1. Runs the synchronous pipeline steps (rewrite → retrieve → rerank)
         in a thread pool so the event loop stays responsive.
      2. Streams LLM tokens via llm_stream().
      3. On a good answer: saves feedback and returns.
         On a bad answer: retries up to 3 times.
    """
    if not os.path.exists("storage/metadata.pkl"):
        yield "No documents uploaded yet. Please upload a PDF first."
        return

    metadata = await asyncio.to_thread(
        pickle.load, open("storage/metadata.pkl", "rb")
    )

    answer_tokens: list[str] = []

    for attempt in range(3):
        answer_tokens = []

        # --- Synchronous pipeline steps run off the event loop ---
        query_mod = await asyncio.to_thread(rewrite, query)
        indices = await asyncio.to_thread(retrieve, query_mod)
        rerank_indices, rank = await asyncio.to_thread(rerank, query, indices)

        # --- Stream tokens from the LLM ---
        async for token in llm_stream(rerank_indices, rank, query, metadata, session_id):
            answer_tokens.append(token)
            yield token

        full_answer = "".join(answer_tokens)

        if good_answer(full_answer, rerank_indices, metadata, rank):
            await asyncio.to_thread(save_feedback, query, rerank_indices)
            return

        # Bad answer — clear tokens and retry (next iteration streams fresh)
        if attempt < 2:
            # Signal the frontend we're retrying
            yield "\n\n*Refining answer…*\n\n"

    # Return whatever the last attempt produced (already streamed above)


# ---------------------------------------------------------------------------
# Quality gate (unchanged logic)
# ---------------------------------------------------------------------------

def good_answer(answer: str, indices, metadata: list, scores) -> bool:
    confidence = compute_confidence(scores)
    if confidence < 0.65:
        return False

    context = "".join(metadata[i]["text"] for i in indices[0] if i < len(metadata))
    words = answer.split()
    if not words:
        return False
    overlap = sum(word.lower() in context.lower() for word in words)
    return (overlap / len(words)) >= 0.3


# ---------------------------------------------------------------------------
# Feedback store (unchanged logic)
# ---------------------------------------------------------------------------

def save_feedback(query: str, indices) -> None:
    query_embedding = model.encode(
        ["Represent this sentence for searching relevant passages: " + query]
    )[0]

    if os.path.exists("storage/feedback.pkl"):
        feedback = pickle.load(open("storage/feedback.pkl", "rb"))
    else:
        feedback = []

    feedback.append({"embedding": query_embedding, "indices": indices})
    pickle.dump(feedback, open("storage/feedback.pkl", "wb"))