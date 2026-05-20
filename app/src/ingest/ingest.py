from app.src.ingest.extract import extract
from app.src.ingest.chunk import chunk
from app.src.ingest.embed import embed
from app.src.ingest.store import store

def ingest(file_path):
    pages = extract(file_path)
    new_chunks = chunk(pages, file_path)
    new_embeddings = embed(new_chunks)
    store(new_embeddings)