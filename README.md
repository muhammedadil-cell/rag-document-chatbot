# 📄 DocChat AI: Chat with your PDFs

A Retrieval-Augmented Generation (RAG) app. Upload a PDF, ask questions in plain English, and get answers grounded in the document, with source page numbers.

**Live demo:** YOUR-APP-LINK

![DocChat AI screenshot](assets/screenshot.png)

## How it works

1. **Ingest:** the PDF is read page by page and split into overlapping chunks (800 characters, 150 overlap).
2. **Embed and store:** each chunk is converted to an embedding and stored in ChromaDB.
3. **Retrieve:** the question is embedded and the 4 most similar chunks are fetched.
4. **Generate:** the chunks are sent to Gemini with an instruction to answer only from the context, or say "I couldn't find that in the document."
5. **Cite:** the app shows the pages the answer came from.

## Tech stack

Python, ChromaDB, Google Gemini API, pypdf, Streamlit

## Run locally

```bash
git clone https://github.com/muhammedadil-cell/rag-document-chatbot.git
cd rag-document-chatbot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file with your Gemini API key:

```
GEMINI_API_KEY=your_key_here
```

Then run:

```bash
streamlit run app.py
```

## Limitations

- Works with text-based PDFs only (scanned image PDFs are not supported).
- Slide-deck PDFs have little text per page, so retrieval can be weaker.
- The demo shares one index between visitors, so please upload only non-sensitive documents.
- The model can occasionally misstate details, so verify important answers against the source pages.

## Evaluation

Tested with `eval.py` on a 5-page sample document (`samples/ml_basics_sample.pdf`) using 20 questions:

- 15 answerable questions: 15/15 answered correctly (keyword check)
- 5 out-of-scope questions: 5/5 correctly refused ("I couldn't find that in the document")

This is a small test set, so the score is indicative only. Run it with `python eval.py`.

## Author

Muhammed Adil S