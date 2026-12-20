import os
from dotenv import load_dotenv
from google import genai
from store import search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"


def answer(question):
    results = search(question, n_results=4)
    context = "\n\n".join(f"[Page {m['page']}]\n{t}" for t, m in results)

    prompt = f"""You are a helpful assistant. Answer the question using ONLY the context below.
If the answer is not in the context, say: "I couldn't find that in the document."
Keep the answer clear and short.

Context:
{context}

Question: {question}"""

    response = client.models.generate_content(model=MODEL, contents=prompt)

    if "couldn't find that" in response.text:
        return response.text, []

    pages = sorted({m["page"] for _, m in results})
    return response.text, pages


if __name__ == "__main__":
    while True:
        q = input("\nAsk (or type 'exit'): ")
        if q.strip().lower() == "exit":
            break
        text, pages = answer(q)
        print("\n" + text)
        if pages:
            print(f"\nSources: pages {pages}")