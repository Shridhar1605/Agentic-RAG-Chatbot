# Agentic RAG Chatbot

![Agentic RAG UI Mockup](docs/screenshot.png)

A modern, full-stack application demonstrating an **Agentic Retrieval-Augmented Generation (RAG)** pipeline. It features a sleek glassmorphism UI built with React + Vite and a robust FastAPI backend powered by Google's Gemini LLMs. The application allows you to upload PDF documents, intelligently chunk and embed the content, and then chat with an AI that retrieves and synthesises answers based on your documents.

## 🚀 Features

*   **Sleek Glassmorphism UI**: A highly responsive, professional dark-mode interface built with React, TypeScript, and raw CSS.
*   **Real-time Streaming**: Instantaneous, token-by-token text streaming using Server-Sent Events (SSE).
*   **Robust State Management**: Chat sessions are persisted across page reloads using `localStorage` and backend session histories.
*   **Intelligent PDF Processing**: Automatically parses and chunks uploaded PDFs using `pymupdf`.
*   **Smart Query Rewriting**: Queries are dynamically rewritten using `gemini-3-flash-preview` to optimise vector search retrieval.
*   **Contextual RAG Retrieval**: Computes relevance confidence scores with a monotonic sigmoid scaling function, dropping low-confidence matches to prevent hallucination.
*   **Agentic Search**: The backend runs LLM inferences in asynchronous background threads to keep the web server highly responsive.

## 🛠️ Technology Stack

**Frontend:**
*   React 19
*   Vite
*   TypeScript
*   Vanilla CSS (Variables, Glassmorphism, Animations)
*   Fetch API + Streams (Custom SSE parsing handling multi-line and chunked events)

**Backend:**
*   Python 3.10+
*   FastAPI (Web framework)
*   `sse-starlette` (For server-sent events)
*   Google GenAI SDK (`google-genai`)
*   PyMuPDF (PDF extraction)
*   Pickle (Local vector/metadata storage)

## 📦 Project Structure

```text
.
├── app/
│   ├── api/                # FastAPI router definitions and main server config
│   ├── data/               # Uploaded raw files
│   ├── frontend-react/     # The Vite + React + TS frontend application
│   └── src/                # Core Python logic
│       ├── ingest/         # PDF extraction, text chunking, and embedding
│       ├── llm/            # GenAI models, query rewriting, agentic RAG streaming
│       └── storage/        # Local persistent storage for embeddings and session history
└── docs/                   # Screenshots and documentation assets
```

## ⚙️ Getting Started

### Prerequisites
*   Node.js (v18+)
*   Python (3.10+)
*   A Google Gemini API key

### 1. Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd app
   ```
2. Create and activate a Python virtual environment (optional but recommended).
3. Install the required Python dependencies. Ensure you have FastAPI, Uvicorn, Google GenAI, PyMuPDF, etc.:
   ```bash
   pip install fastapi uvicorn sse-starlette google-genai pymupdf
   ```
4. Update the `API_KEY` inside `app/src/llm/llm.py` and `app/src/llm/rewrite.py` with your actual Google Gemini API key.
5. Start the FastAPI server:
   ```bash
   uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
   ```

### 2. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd app/frontend-react
   ```
2. Install the Node modules:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to `http://localhost:5173`. The Vite proxy is configured to automatically route `/chat` and `/upload` traffic to the FastAPI backend running on port 8000.

## 🧠 How it Works

1.  **Ingestion**: When a user drops a PDF into the UI, it's sent to `/upload`. The backend saves it, extracts text page-by-page using PyMuPDF, chunks the text with specified overlaps, and stores it in a pickle vector store.
2.  **Querying**: A user types a message. The React frontend assigns a unique session ID and sends it via POST to `/chat/stream`.
3.  **Rewriting & Retrieval**: The backend takes the query, rewrites it into an optimised search term using an LLM, and scans the local vector store for matching passages.
4.  **Confidence Scoring**: The search passages are scored. If the confidence falls below a set threshold, the RAG agent rejects the context.
5.  **Streaming Response**: The selected model (`gemini-2.5-pro` or similar) streams the response. The FastAPI backend pushes this back to the frontend as Server-Sent Events, which are seamlessly rendered token-by-token in the UI.
