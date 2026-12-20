import chromadb
from ingest import build_chunks

client = chromadb.PersistentClient(path="chroma_db")


def build_index(pdf_path="docs/sample.pdf"):
    try:
        client.delete_collection("docs")
    except Exception:
        pass
    collection = client.create_collection("docs")
    chunks = build_chunks(pdf_path)
    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=[c["text"] for c in chunks],
        metadatas=[{"page": c["page"]} for c in chunks],
    )
    print(f"Stored {len(chunks)} chunks")
    return collection


def search(question, n_results=3):
    collection = client.get_collection("docs")
    res = collection.query(query_texts=[question], n_results=n_results)
    return list(zip(res["documents"][0], res["metadatas"][0]))


if __name__ == "__main__":
    build_index()
    q = input("Ask a question about your PDF: ")
    for text, meta in search(q):
        print(f"\n--- Page {meta['page']} ---\n{text[:300]}")