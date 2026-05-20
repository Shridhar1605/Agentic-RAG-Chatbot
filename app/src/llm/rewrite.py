import time
from google import genai
from google.genai.errors import APIError, ServerError

API_KEY = "AIzaSyD1Tw0Kq3LwgXfBr5Z6IoifH0xu6McXRXM"

def rewrite(query):
    client = genai.Client(api_key = API_KEY)
    prompt = f"""
    Rewrite the query to search the relevant passage:
    {query}
    Return only rewritten query
    """

    models = [
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-2-flash-lite"
    ]

    retry_limit = 3
    for model_name in models:
        for attempt in range(1, retry_limit + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                return response.text.strip()
            except ServerError as exc:
                if getattr(exc, "status_code", None) == 503:
                    print(f"GenAI rewrite 503 for {model_name}, attempt {attempt}/{retry_limit}: {exc}")
                    if attempt < retry_limit:
                        time.sleep(1)
                        continue
                    break
                print(f"GenAI rewrite server error for {model_name}: {exc}")
                raise
            except APIError as exc:
                print(f"GenAI rewrite API error for {model_name}: {exc}")
                time.sleep(1)
                break
            except Exception as exc:
                print(f"GenAI rewrite failed for {model_name}: {exc}")
                time.sleep(1)
                break
        print(f"Rewrite model {model_name} unavailable after {retry_limit} attempts, trying next model.")

    print("Rewrite service unavailable; using original query.")
    return query