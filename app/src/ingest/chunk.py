import pickle
import os

def chunk(pages, file_name, chunk_size = 600, overlap = 200):
    os.makedirs("storage", exist_ok=True)
    chunks = []
    steps = chunk_size - overlap

    for page in pages:
        text = page['text']
        page_num = page['page']

        for i in range(0, len(text), steps):
            chunk = text[i: i+chunk_size]

            chunks.append({
                'text': chunk,
                'page': page_num, 
                'source': file_name
            })

    if os.path.exists("storage/metadata.pkl"):
        metadata  = pickle.load(open("storage/metadata.pkl", "rb"))
    else: 
        metadata = []

    metadata.extend(chunks)
    pickle.dump(metadata, open("storage/metadata.pkl", "wb"))

    return chunks