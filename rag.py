import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from store import search, sample_chunks

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"

BROAD_WORDS = [
    "summar", "overview", "key topic", "main topic",
    "main concept", "what is this document", "about this document",
]

BUSY_MESSAGE = "The AI service is busy right now. Please try again in a minute."


def is_broad(question):
    q = question.lower()
    return any(w in q for w in BROAD_WORDS)


def generate(prompt, retries=4):
    """Gemini-yil ninnu answer edukkum; busy (503) allenkil limit (429) aanengil veendum try cheyyum."""
    for attempt in range(retries):
        try:
            return client.models.generate_content(model=MODEL, contents=prompt).text
        except (errors.ServerError, errors.ClientError) as e:
            code = getattr(e, "code", None)
            if code in (429, 500, 503) and attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            raise


def answer(question):
    if is_broad(question):
        results = sample_chunks(10)
        context = "\n\n".join(f"[Page {m['page']}]\n{t}" for t, m in results)
        prompt = f"""Below are excerpts taken from different parts of a document.
Using ONLY these excerpts, respond to the request. If it asks for a summary or key topics,
give a short summary or a short bullet list based on what the excerpts cover.

Excerpts:
{context}

Request: {question}"""
    else:
        results = search(question, n_results=4)
        context = "\n\n".join(f"[Page {m['page']}]\n{t}" for t, m in results)
        prompt = f"""You are a helpful assistant. Answer the question using ONLY the context below.
If the answer is not in the context, say: "I couldn't find that in the document."
Keep the answer clear and short.

Context:
{context}

Question: {question}"""

    try:
        text = generate(prompt)
    except (errors.ServerError, errors.ClientError):
        return BUSY_MESSAGE, []

    if "couldn't find that" in text:
        return text, []

    pages = sorted({m["page"] for _, m in results})
    return text, pages


if __name__ == "__main__":
    while True:
        q = input("\nAsk (or type 'exit'): ")
        if q.strip().lower() == "exit":
            break
        text, pages = answer(q)
        print("\n" + text)
        if pages:
            print(f"\nSources: pages {pages}")