from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "BAAI/bge-large-en",
    device="cuda"
)