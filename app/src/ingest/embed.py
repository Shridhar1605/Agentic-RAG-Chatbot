from sentence_transformers import SentenceTransformer
from app.src.models.embedding_model import model
import faiss
import pickle
def embed(chunks):
    text = [chunk["text"] for chunk in chunks]
    embeddings = model.encode(text)
    faiss.normalize_L2(embeddings)
    return embeddings