from sentence_transformers import CrossEncoder
import pickle

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2",
    device="cuda"
)

def rerank(query, indices):

    if indices and isinstance(indices[0], list):
        indices = indices[0]

    chunks = pickle.load(open("storage/metadata.pkl", "rb"))

    valid_indices = [

        i for i in indices

        if i < len(chunks)

    ]


    pairs = [

        (query, chunks[i]["text"])

        for i in valid_indices

    ]


    scores = reranker.predict(pairs)


    reranked = sorted(

        zip(valid_indices, scores),

        key=lambda x: x[1],

        reverse=True

    )


    top_indices = [[i[0] for i in reranked[:5]]]

    ranks = [[i[1] for i in reranked[:5]]]


    return top_indices, ranks