import asyncio
import math
import os
import pickle
import threading
import time

from google import genai
from google.genai.errors import APIError, ServerError

API_KEY = "AIzaSyD1Tw0Kq3LwgXfBr5Z6IoifH0xu6McXRXM"

STORAGE_DIR = "storage"
os.makedirs(STORAGE_DIR, exist_ok=True)

# In-process cache so repeated requests in the same process don't re-read disk
_memory_cache: dict[str, list] = {}


# ---------------------------------------------------------------------------
# Session memory helpers
# ---------------------------------------------------------------------------

def _session_path(session_id: str) -> str:
    safe = session_id.replace("-", "_")[:64]
    return os.path.join(STORAGE_DIR, f"memory_{safe}.pkl")


def load_session_memory(session_id: str) -> list:
    if session_id in _memory_cache:
        return _memory_cache[session_id]
    path = _session_path(session_id)
    if os.path.exists(path):
        with open(path, "rb") as f:
            memory = pickle.load(f)
    else:
        memory = []
    _memory_cache[session_id] = memory
    return memory


def save_session_memory(session_id: str, memory: list) -> None:
    _memory_cache[session_id] = memory
    with open(_session_path(session_id), "wb") as f:
        pickle.dump(memory, f)


def get_session_history(session_id: str) -> list:
    """Return chat history in a serialisable format for the /chat/history endpoint."""
    return load_session_memory(session_id)


def clear_session_memory(session_id: str) -> None:
    _memory_cache.pop(session_id, None)
    path = _session_path(session_id)
    if os.path.exists(path):
        os.remove(path)


# ---------------------------------------------------------------------------
# Confidence scoring
# ---------------------------------------------------------------------------

def compute_confidence(scores):
    def _to_flat_list(x):
        try:
            import numpy as _np
        except Exception:
            _np = None
        if _np is not None and isinstance(x, _np.ndarray):
            return _to_flat_list(x.tolist())
        if isinstance(x, (str, bytes, bytearray)):
            return []
        try:
            if isinstance(x, (list, tuple, set)):
                out = []
                for item in x:
                    out.extend(_to_flat_list(item))
                return out
        except Exception:
            pass
        try:
            return [float(x)]
        except Exception:
            return []

    raw = _to_flat_list(scores)
    if not raw:
        return 0.0

    max_score = max(raw)

    # Use an overflow-safe sigmoid on the maximum score to map unbounded reranker logits to (0,1).
    # We base confidence on the maximum score because a single highly relevant chunk
    # is sufficient for the LLM to construct a high-quality answer.
    # Logits for cross-encoder/ms-marco-MiniLM-L-6-v2 typically range from -12 to +6.
    # A threshold of 0.65 corresponds to a logit score of ~0.62.
    if max_score >= 0:
        normalized = 1.0 / (1.0 + math.exp(-max_score))
    else:
        z = math.exp(max_score)
        normalized = z / (1.0 + z)

    return max(0.0, min(1.0, normalized))



# ---------------------------------------------------------------------------
# Blocking LLM (kept for backward-compat / agentic retry loop)
# ---------------------------------------------------------------------------

def _generate_with_fallback(client, prompt):
    models = [
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-2-flash-lite",
    ]
    last_error = None
    retry_limit = 3
    for model_name in models:
        for attempt in range(1, retry_limit + 1):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
            except ServerError as exc:
                last_error = exc
                if getattr(exc, "status_code", None) == 503:
                    print(f"GenAI server 503 for {model_name}, attempt {attempt}/{retry_limit}: {exc}")
                    if attempt < retry_limit:
                        time.sleep(1)
                        continue
                    break
                print(f"GenAI server error for {model_name}: {exc}")
                raise
            except APIError as exc:
                last_error = exc
                print(f"GenAI API error for {model_name}: {exc}")
                time.sleep(1)
                break
            except Exception as exc:
                last_error = exc
                print(f"GenAI request failed for {model_name}: {exc}")
                time.sleep(1)
                break
        print(f"Model {model_name} unavailable after {retry_limit} attempts, trying next model.")
    raise RuntimeError(
        "LLM service unavailable." + (f" Last error: {last_error}" if last_error else "")
    )


def _build_prompt(indices, query, chunks, memory_text: str) -> str:
    context = memory_text
    for i in indices[0]:
        context += f"[Page: {chunks[i]['page']}]\n"
        context += chunks[i]["text"] + "\n\n"
    return (
        "Answer using only the context\n\n"
        f"Context:\n{context}\n\n"
        f"Question:\n{query}\n\n"
        "Also provide citation page numbers"
    )


def llm(indices, scores, query, chunks, session_id: str = "global"):
    memory = load_session_memory(session_id)
    memory_text = "".join(
        f"User: {m['query']}\nAssistant: {m['answer']}\n" for m in memory[-10:]
    )
    prompt = _build_prompt(indices, query, chunks, memory_text)
    client = genai.Client(api_key=API_KEY)
    response = _generate_with_fallback(client, prompt)
    answer = response.text
    print(answer)
    memory.append({"query": query, "answer": answer})
    save_session_memory(session_id, memory[-10:])
    confidence = compute_confidence(scores) * 100
    print(f"Confidence: {confidence:.2f}%")
    return answer


# ---------------------------------------------------------------------------
# Streaming LLM  (async generator — yields text tokens)
# ---------------------------------------------------------------------------

async def llm_stream(indices, scores, query, chunks, session_id: str):
    """
    Async generator that streams LLM tokens while the synchronous
    `generate_content_stream` runs on a background thread.
    """
    memory = load_session_memory(session_id)
    memory_text = "".join(
        f"User: {m['query']}\nAssistant: {m['answer']}\n" for m in memory[-10:]
    )
    prompt = _build_prompt(indices, query, chunks, memory_text)

    models = [
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-2-flash-lite",
    ]

    loop = asyncio.get_event_loop()
    queue: asyncio.Queue = asyncio.Queue()
    _SENTINEL = object()

    def stream_sync():
        client = genai.Client(api_key=API_KEY)
        for model_name in models:
            try:
                for chunk in client.models.generate_content_stream(
                    model=model_name, contents=prompt
                ):
                    if chunk.text:
                        loop.call_soon_threadsafe(queue.put_nowait, chunk.text)
                # Success — signal done
                loop.call_soon_threadsafe(queue.put_nowait, _SENTINEL)
                return
            except Exception as exc:
                print(f"Streaming failed for {model_name}: {exc}")
                time.sleep(0.5)
        # All models failed
        loop.call_soon_threadsafe(
            queue.put_nowait, "Sorry, the LLM service is currently unavailable."
        )
        loop.call_soon_threadsafe(queue.put_nowait, _SENTINEL)

    thread = threading.Thread(target=stream_sync, daemon=True)
    thread.start()

    full_answer: list[str] = []
    while True:
        token = await queue.get()
        if token is _SENTINEL:
            break
        full_answer.append(token)
        yield token

    # Persist completed answer to session memory
    answer_text = "".join(full_answer)
    memory.append({"query": query, "answer": answer_text})
    save_session_memory(session_id, memory[-10:])
    confidence = compute_confidence(scores) * 100
    print(f"Confidence: {confidence:.2f}%")