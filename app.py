import os
import tempfile
import streamlit as st
from store import build_index
from rag import answer

st.set_page_config(page_title="DocChat AI", page_icon="📄", layout="wide")

CSS = """
<style>
#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.stApp {
  background:
    radial-gradient(900px 500px at 8% -5%, rgba(124,92,255,.35), transparent 60%),
    radial-gradient(800px 450px at 100% 0%, rgba(14,165,233,.25), transparent 55%),
    #0b1020;
}
.block-container {padding-top: 2rem; max-width: 980px;}
.hero {text-align: center; padding: 1.2rem 0 1.4rem;}
.hero h1 {
  font-size: 3.2rem; font-weight: 800; margin: 0; letter-spacing: -1px;
  background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p {color: #aab3d6; font-size: 1.1rem; margin: .6rem 0 1rem;}
.badge {
  display: inline-block; margin: 0 4px; padding: 4px 12px; font-size: .78rem;
  color: #c7d2fe; border: 1px solid rgba(167,139,250,.45);
  border-radius: 999px; background: rgba(124,92,255,.12);
}
.cards {display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 1.5rem;}
.card {
  background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
  border-radius: 18px; padding: 22px; backdrop-filter: blur(8px);
  transition: transform .2s, border-color .2s;
}
.card:hover {transform: translateY(-4px); border-color: rgba(167,139,250,.6);}
.card .icon {font-size: 2rem;}
.card h4 {margin: .6rem 0 .3rem; color: #fff;}
.card p {color: #aab3d6; font-size: .92rem; margin: 0;}
[data-testid="stSidebar"] {
  background: #0e1428; border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stChatMessage"] {
  background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.08);
  border-radius: 16px; padding: 14px 18px; margin-bottom: 10px;
}
.stButton > button {
  border-radius: 12px; border: 1px solid rgba(167,139,250,.45);
  background: rgba(124,92,255,.12); color: #e8ecff; transition: all .2s;
}
.stButton > button:hover {
  background: linear-gradient(90deg, #7c5cff, #3b82f6);
  border-color: transparent; color: #fff; transform: translateY(-2px);
}
.chips {margin-top: 8px; color: #aab3d6; font-size: .85rem;}
.chip {
  display: inline-block; margin: 0 4px; padding: 2px 10px; font-size: .78rem;
  color: #a7f3d0; border: 1px solid rgba(52,211,153,.45);
  border-radius: 999px; background: rgba(52,211,153,.1);
}
.stat {
  background: rgba(255,255,255,.05); border-radius: 12px;
  padding: 10px 14px; margin-bottom: 8px; color: #c7d2fe; font-size: .9rem;
}
.built {color: #7c86b3; font-size: .8rem; margin-top: 1.5rem;}
@media (max-width: 700px) {.cards {grid-template-columns: 1fr;} .hero h1 {font-size: 2.2rem;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

st.session_state.setdefault("loaded", None)
st.session_state.setdefault("history", [])
st.session_state.setdefault("chunks", 0)
st.session_state.setdefault("pending", None)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("## 📄 DocChat AI")
    uploaded = st.file_uploader("Upload a PDF", type="pdf")

    if uploaded and st.session_state["loaded"] != uploaded.name:
        with st.spinner("Reading and indexing your PDF..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
                f.write(uploaded.read())
                path = f.name
            collection = build_index(path)
            os.remove(path)
        st.session_state["loaded"] = uploaded.name
        st.session_state["history"] = []
        st.session_state["chunks"] = collection.count()
        st.rerun()

    if st.session_state["loaded"]:
        st.markdown(
            f'<div class="stat">📘 {st.session_state["loaded"]}</div>'
            f'<div class="stat">🧩 {st.session_state["chunks"]} chunks indexed</div>',
            unsafe_allow_html=True,
        )
        if st.button("🗑️ Clear chat", use_container_width=True):
            st.session_state["history"] = []
            st.rerun()

    st.markdown("---")
    st.markdown(
        "**How it works**\n\n"
        "1. PDF is split into chunks\n"
        "2. Chunks are embedded and stored in ChromaDB\n"
        "3. Your question finds the closest chunks\n"
        "4. Gemini answers using only those chunks"
    )
    st.markdown('<div class="built">Built by Muhammed Adil S</div>', unsafe_allow_html=True)

# ---------------- Hero ----------------
st.markdown(
    """
    <div class="hero">
      <h1>DocChat AI</h1>
      <p>Chat with your PDFs. Every answer comes with its source pages.</p>
      <div class="badges">
        <span class="badge">RAG</span>
        <span class="badge">ChromaDB</span>
        <span class="badge">Gemini</span>
        <span class="badge">Streamlit</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- Main ----------------
if not st.session_state["loaded"]:
    st.markdown(
        """
        <div class="cards">
          <div class="card"><div class="icon">📤</div><h4>1. Upload</h4>
            <p>Add any text-based PDF from the sidebar.</p></div>
          <div class="card"><div class="icon">💬</div><h4>2. Ask</h4>
            <p>Ask questions in plain English.</p></div>
          <div class="card"><div class="icon">📌</div><h4>3. Verify</h4>
            <p>Get answers with the exact source pages.</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    question = st.chat_input("Ask a question about your document")
    if st.session_state["pending"]:
        question = st.session_state["pending"]
        st.session_state["pending"] = None

    if not st.session_state["history"] and not question:
        st.markdown("##### Try one of these")
        examples = [
            "Summarize this document",
            "What are the key topics?",
            "Explain the main concept",
        ]
        cols = st.columns(len(examples))
        for col, ex in zip(cols, examples):
            if col.button(ex, use_container_width=True):
                st.session_state["pending"] = ex
                st.rerun()

    if question:
        st.session_state["history"].append({"role": "user", "content": question})
        with st.spinner("Thinking..."):
            text, pages = answer(question)
        st.session_state["history"].append(
            {"role": "assistant", "content": text, "pages": pages}
        )

    for m in st.session_state["history"]:
        avatar = "🧑‍💻" if m["role"] == "user" else "🤖"
        with st.chat_message(m["role"], avatar=avatar):
            st.markdown(m["content"])
            if m.get("pages"):
                chips = "".join(f'<span class="chip">Page {p}</span>' for p in m["pages"])
                st.markdown(
                    f'<div class="chips">📌 Sources {chips}</div>',
                    unsafe_allow_html=True,
                )