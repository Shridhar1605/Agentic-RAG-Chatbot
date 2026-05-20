from google import genai
import os
import pickle

API_KEY = "AIzaSyAo_uW6YYflY0_7t6JoVut9SyMZOgOvutU"

def llm(indices, scores, chunks, query):
    memory_text = ""
    if os.path.exists("memory.pkl"):
        memory = pickle.load(open("memory.pkl", "rb"))
    else:
        memory = []
    
    for m in memory[-10:]:
        memory_text += f"User: {m['query']}\nAssistant: {m['answer']}\n"

    context = memory_text
    sources = []

    client = genai.Client(api_key = API_KEY)
    for i in indices[0]:
        context += f"[Page {chunks[i]['page']}]\n"
        context += chunks[i]["text"] + "\n\n"
        sources.append(chunks[i]["page"])

    prompt = f"""
    Answer using only the context.

    Context:
    {context}

    Question:
    {query}

    Also provide citation page numbers
    """

    response = client.models.generate_content(
        model = "gemini-3-flash-preview", 
        contents = prompt
    )

    answer = response.text
    print("\nAnswer:\n")
    print(answer)

    print("\nSources:")
    print(sorted(set(sources)))

    memory.append({
        'query': query,
        'answer': answer
    })

    memory = memory[-10:]
    pickle.dump(memory, open("memory.pkl", "wb"))

    confidence = sum(1/(60+rank) for rank in range(5)) * 100
    print(f"Confidence: {confidence:.2f}%")
    
    return answer