from pypdf import PdfReader


def load_pdf(path):
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages):
        raw = page.extract_text() or ""
        # footer line remove cheyyunnu
        text = "\n".join(
            line for line in raw.split("\n") if "Curvelogics" not in line
        )
        pages.append({"page": i + 1, "text": text})
    return pages


def chunk_text(text, chunk_size=800, overlap=150):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def build_chunks(path):
    all_chunks = []
    for p in load_pdf(path):
        for c in chunk_text(p["text"]):
            if len(c.strip()) > 100:
                all_chunks.append({"page": p["page"], "text": c})
    return all_chunks


if __name__ == "__main__":
    chunks = build_chunks("docs/sample.pdf")