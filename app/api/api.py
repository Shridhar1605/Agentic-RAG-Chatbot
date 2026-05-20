import json
import os
import shutil

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

import app.src.ingest.ingest as ingest
from app.src.retrieval.agent import agentic_search_stream
from app.src.llm.llm import get_session_history, clear_session_memory

app = FastAPI(title="Agentic Hybrid RAG API")

# ---------------------------------------------------------------------------
# CORS — allow the Vite dev server
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FOLDER = "app/data"
os.makedirs(DATA_FOLDER, exist_ok=True)


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str
    session_id: str


class ClearRequest(BaseModel):
    session_id: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Accept a PDF, persist it, and run the ingest pipeline."""
    path = f"{DATA_FOLDER}/{file.filename}"
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    ingest.ingest(path)
    return {"status": "uploaded", "filename": file.filename}


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """
    Stream the agentic RAG answer token-by-token via Server-Sent Events.

    Each SSE data frame is a JSON object:
      - {"token": "<text>"}  — one chunk of the answer
      - {"done": true}       — stream finished
    """
    async def generator():
        try:
            async for token in agentic_search_stream(req.message, req.session_id):
                yield {"data": json.dumps({"token": token})}
        except Exception as exc:
            yield {"data": json.dumps({"error": str(exc)})}
        finally:
            yield {"data": json.dumps({"done": True})}

    return EventSourceResponse(generator())


@app.get("/chat/history")
async def chat_history(session_id: str):
    """Return the full message history for a session."""
    history = get_session_history(session_id)
    return {"history": history}


@app.post("/chat/clear")
async def chat_clear(req: ClearRequest):
    """Wipe the conversation memory for a session."""
    clear_session_memory(req.session_id)
    return {"status": "cleared"}


# ---------------------------------------------------------------------------
# Legacy blocking endpoint (kept for backward-compat / testing)
# ---------------------------------------------------------------------------
@app.post("/chat")
def chat_blocking(req: ChatRequest):
    """Non-streaming chat — kept for curl / Postman testing."""
    from app.src.retrieval.agent import agentic_search
    try:
        answer = agentic_search(req.message)
        return {"answer": answer}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))