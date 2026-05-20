import pickle
import os

def chunk_text(pages, file_name, chunk_size=600, overlap = 100):
    chunks = [] 
    step = chunk_size - overlap
    for page in pages:

        text = page["text"]
        page_number = page["page"]

        for i in range(0,len(text), step):
            chunk = text[i: i+chunk_size]
            
            chunks.append({
                "text": chunk,
                "page": page_number,
                "source": file_name
            })

    if os.path.exists("metadata.pkl"):
        existing = pickle.load(open("metadata.pkl", "rb"))
        chunks = existing + chunks
    
    pickle.dump(chunks, open("metadata.pkl", "wb"))
    
