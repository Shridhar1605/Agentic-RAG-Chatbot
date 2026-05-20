import pickle
import faiss

metadata = pickle.load(open("storage/metadata.pkl","rb"))
index = faiss.read_index("storage/index.faiss")

print("metadata:", len(metadata))
print("index:", index.ntotal)