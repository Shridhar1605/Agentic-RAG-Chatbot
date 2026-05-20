from sentence_transformers import SentenceTransformer
import pickle
import faiss

def embed():
    metadata = pickle.load(open("metadata.pkl", "rb"))    
    model = SentenceTransformer("BAAI/bge-large-en")
    texts = [chunk["text"] for chunk in metadata]
    embeddings = model.encode(texts)
    faiss.normalize_L2(embeddings)
    return embeddings