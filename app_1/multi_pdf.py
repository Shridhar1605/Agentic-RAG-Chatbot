from .extract import extract
from .chunk import chunk_text
from .embed import embed
from .store import store

files = []

def multi_pdf():
    for file in files:
        pages = extract(file)
        chunk_text(pages, file)
    embeddings = embed()
    store(embeddings)
