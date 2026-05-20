from google import genai
import re
API_KEY = "AIzaSyAo_uW6YYflY0_7t6JoVut9SyMZOgOvutU"

client = genai.Client(api_key=API_KEY)

def rewrite_query(query):
    prompt = f"""
        Rewrite this query to make it clear for for document search:
        {query}
        Return only rewritten query.
        """
    response = client.models.generate_content(
        model = "gemini-3-flash-preview",
        contents=prompt
    )
    return response.text.strip()