import tempfile
import streamlit as st
from rag import PDFChatEngine

st.set_page_config(page_title="Quill", page_icon="⚡", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

.stApp { background: #0a0a0f; }
.block-container {
    padding-top: 3rem !important;
    padding-bottom: 2rem !important;
    max-width: 680px !important;
}

#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

/* ── Header ── */
.app-header { text-align: center; margin-bottom: 2.5rem; }
.app-header h1 {
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    color: #fafafa;
    margin: 0 0 0.35rem;
}
.app-header h1 em {
    font-style: normal;
    background: linear-gradient(90deg, #818cf8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.app-header p { color: #3f3f5a; font-size: 0.82rem; margin: 0; }

/* ── Upload card ── */
.upload-card {
    background: #11111c;
    border: 1.5px dashed #1e1e30;
    border-radius: 14px;
    padding: 2.5rem 2rem;
    text-align: center;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.upload-card:hover { border-color: #6366f1; }
.upload-card h3 { font-size: 1rem; font-weight: 600; color: #e4e4e7; margin: 0 0 0.3rem; }
.upload-card p { font-size: 0.78rem; color: #3f3f5a; margin: 0; }

[data-testid="stFileUploader"] {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
}
[data-testid="stFileUploadDropzone"] {
    background: #18181f !important;
    border: 1px solid #1e1e30 !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploadDropzone"] p { color: #3f3f5a !important; font-size: 0.8rem !important; }
[data-testid="stFileUploadDropzone"] small { color: #27273a !important; }

/* ── Primary button ── */
.stButton > button {
    background: #6366f1 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.55rem 1.5rem !important;
    letter-spacing: -0.01em;
    box-shadow: 0 0 24px #6366f125;
    transition: background 0.15s, box-shadow 0.15s;
    width: 100%;
}
.stButton > button:hover {
    background: #4f46e5 !important;
    box-shadow: 0 0 32px #6366f140;
}

/* Secondary button */
.secondary-btn > button {
    background: #11111c !important;
    color: #52525b !important;
    border: 1px solid #1e1e30 !important;
    box-shadow: none !important;
    font-weight: 500 !important;
}
.secondary-btn > button:hover {
    color: #e4e4e7 !important;
    border-color: #6366f1 !important;
    box-shadow: none !important;
}

/* ── Status bar ── */
.status-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #11111c;
    border: 1px solid #1e1e30;
    border-radius: 10px;
    padding: 0.7rem 1rem;
    margin-bottom: 1.5rem;
}
.status-doc { font-size: 0.82rem; font-weight: 500; color: #e4e4e7; }
.status-meta { font-size: 0.72rem; color: #3f3f5a; margin-top: 2px; }
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: #0a2e1a;
    border: 1px solid #14532d40;
    border-radius: 20px;
    padding: 0.2rem 0.7rem;
    font-size: 0.68rem;
    font-weight: 600;
    color: #4ade80;
    letter-spacing: 0.03em;
}
.status-pill::before {
    content: '';
    width: 5px; height: 5px;
    background: #22c55e;
    border-radius: 50%;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 1px solid #11111c !important;
    padding: 1rem 0 !important;
    gap: 0.875rem !important;
}
[data-testid="stChatMessage"] p {
    color: #d4d4d8 !important;
    font-size: 0.875rem !important;
    line-height: 1.75 !important;
}

/* ── Sources ── */
.sources-wrap { margin-top: 0.75rem; }
.sources-header {
    font-size: 0.65rem;
    font-weight: 700;
    color: #27273a;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.45rem;
}
.source-item {
    display: flex;
    gap: 0.75rem;
    background: #0d0d14;
    border: 1px solid #1a1a2e;
    border-radius: 7px;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.3rem;
}
.source-pg {
    font-size: 0.63rem;
    font-weight: 700;
    color: #6366f1;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    white-space: nowrap;
    padding-top: 2px;
    min-width: 34px;
}
.source-text { font-size: 0.76rem; color: #3f3f5a; line-height: 1.5; }

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: #11111c !important;
    border: 1px solid #1e1e30 !important;
    border-radius: 10px !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px #6366f110 !important;
}
[data-testid="stChatInput"] textarea {
    color: #e4e4e7 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.875rem !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #27273a !important; }
[data-testid="stChatInput"] button { background: #6366f1 !important; border-radius: 7px !important; }

.stSpinner > div { border-top-color: #6366f1 !important; }

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #1e1e30; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_engine():
    return PDFChatEngine()


engine = get_engine()

if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Header ───────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1><em>Quill</em></h1>
    <p>Chat with any PDF · local LLMs · no data leaves your machine</p>
</div>
""", unsafe_allow_html=True)

# ── Upload flow ──────────────────────────────────────────
if not st.session_state.get("ingested"):
    uploaded = st.file_uploader("", type="pdf", label_visibility="collapsed")
    if uploaded:
        st.markdown("")
        if st.button("⚡ Ingest document"):
            with st.spinner("Chunking & embedding…"):
                with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                    tmp.write(uploaded.read())
                    tmp_path = tmp.name
                engine.reset()
                n_chunks = engine.ingest(tmp_path)
            st.session_state.ingested = True
            st.session_state.pdf_name = uploaded.name
            st.session_state.n_chunks = n_chunks
            st.session_state.messages = []
            st.rerun()
    st.stop()

# ── Status bar ───────────────────────────────────────────
turns = len(st.session_state.messages) // 2
col1, col2 = st.columns([5, 1])
with col1:
    st.markdown(f"""
    <div class="status-bar">
        <div>
            <div class="status-doc">📄 {st.session_state.pdf_name}</div>
            <div class="status-meta">{st.session_state.n_chunks} chunks · {turns} turn{'s' if turns != 1 else ''}</div>
        </div>
        <span class="status-pill">Ready</span>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
    if st.button("Change"):
        engine.reset()
        st.session_state.ingested = False
        st.session_state.messages = []
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ── Messages ─────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            chips = "".join(
                f'<div class="source-item"><span class="source-pg">Pg {s["page"]}</span>'
                f'<span class="source-text">{s["snippet"][:180]}…</span></div>'
                for s in msg["sources"]
            )
            st.markdown(f'<div class="sources-wrap"><div class="sources-header">📎 {len(msg["sources"])} sources</div>{chips}</div>',
                        unsafe_allow_html=True)

# ── Input ────────────────────────────────────────────────
if question := st.chat_input("Ask anything about your document…"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner(""):
            answer, sources = engine.ask(question)
        st.markdown(answer)
        if sources:
            chips = "".join(
                f'<div class="source-item"><span class="source-pg">Pg {s["page"]}</span>'
                f'<span class="source-text">{s["snippet"][:180]}…</span></div>'
                for s in sources
            )
            st.markdown(f'<div class="sources-wrap"><div class="sources-header">📎 {len(sources)} sources</div>{chips}</div>',
                        unsafe_allow_html=True)

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
