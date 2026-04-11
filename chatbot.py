import os
import streamlit as st
import anthropic
from supabase import create_client

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

university = st.query_params.get("university", "University of Macedonia")

st.set_page_config(
    page_title=f"{university} — Student Assistant",
    page_icon="🎓",
    layout="centered"
)

def search_documents(query):
    response = (
        supabase.table("documents")
        .select("content")
        .eq("university", university)
        .limit(5)
        .execute()
    )
    return [row["content"] for row in response.data]

def ask_claude(question, context_chunks):
    context = "\n\n".join(context_chunks)
    message = claude.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": (
                    f"You are a helpful assistant for {university}. "
                    f"Use the following information to answer the question. "
                    f"Be concise and friendly.\n\n"
                    f"Context:\n{context}\n\n"
                    f"Question: {question}"
                ),
            }
        ],
    )
    return message.content[0].text

st.markdown("""
<style>
    /* Hide Streamlit chrome */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }

    /* Page background */
    .stApp {
        background-color: #f5f7fa;
    }

    /* Remove default block padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 0rem;
        max-width: 760px;
    }

    /* University header */
    .uni-header {
        background: linear-gradient(135deg, #1a3a6b 0%, #2563eb 100%);
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
        color: white;
    }
    .uni-header h1 {
        margin: 0 0 4px 0;
        font-size: 1.5rem;
        font-weight: 700;
        letter-spacing: -0.3px;
        color: white;
    }
    .uni-header p {
        margin: 0;
        font-size: 0.9rem;
        opacity: 0.85;
        color: white;
    }

    /* Chat container */
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 12px;
        margin-bottom: 16px;
    }

    /* Message bubbles */
    .msg-row {
        display: flex;
        align-items: flex-end;
        gap: 8px;
    }
    .msg-row.user {
        flex-direction: row-reverse;
    }
    .bubble {
        max-width: 75%;
        padding: 12px 16px;
        border-radius: 18px;
        font-size: 0.92rem;
        line-height: 1.5;
    }
    .bubble.user {
        background: #2563eb;
        color: white;
        border-bottom-right-radius: 4px;
    }
    .bubble.bot {
        background: #ffffff;
        color: #1e293b;
        border-bottom-left-radius: 4px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    .avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        flex-shrink: 0;
    }
    .avatar.bot {
        background: #dbeafe;
    }
    .avatar.user {
        background: #1d4ed8;
        color: white;
    }

    /* Welcome message */
    .welcome-bubble {
        background: #ffffff;
        border-radius: 18px;
        border-bottom-left-radius: 4px;
        padding: 12px 16px;
        font-size: 0.92rem;
        line-height: 1.5;
        color: #1e293b;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        max-width: 75%;
    }

    /* Disclaimer */
    .disclaimer {
        text-align: center;
        font-size: 0.75rem;
        color: #94a3b8;
        padding: 12px 0 8px 0;
        border-top: 1px solid #e2e8f0;
        margin-top: 8px;
    }

    /* Chat input styling */
    .stChatInput > div {
        border-radius: 12px;
        border: 1.5px solid #e2e8f0;
        background: white;
    }
    .stChatInput > div:focus-within {
        border-color: #2563eb;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.1);
    }
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="uni-header">
    <h1>🎓 {university}</h1>
    <p>Student Information Assistant</p>
</div>
""", unsafe_allow_html=True)

if "university" not in st.session_state or st.session_state.university != university:
    st.session_state.university = university
    st.session_state.messages = []

st.markdown('<div class="chat-container">', unsafe_allow_html=True)

st.markdown(f"""
<div class="msg-row bot">
    <div class="avatar bot">🎓</div>
    <div class="welcome-bubble">
        Hi! I'm your {university} assistant. Ask me anything about programmes, admissions, fees, or campus life.
    </div>
</div>
""", unsafe_allow_html=True)

for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"""
<div class="msg-row user">
    <div class="avatar user">You</div>
    <div class="bubble user">{msg["content"]}</div>
</div>
""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
<div class="msg-row bot">
    <div class="avatar bot">🎓</div>
    <div class="bubble bot">{msg["content"]}</div>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

if prompt := st.chat_input("Ask about programmes, admissions, fees, campus life…"):
    st.session_state.messages.append({"role": "user", "content": prompt})

    st.markdown(f"""
<div class="msg-row user">
    <div class="avatar user">You</div>
    <div class="bubble user">{prompt}</div>
</div>
""", unsafe_allow_html=True)

    with st.spinner(""):
        chunks = search_documents(prompt)
        if not chunks:
            answer = "I couldn't find relevant information to answer your question. Please try rephrasing or contact the university directly."
        else:
            answer = ask_claude(prompt, chunks)

    st.session_state.messages.append({"role": "assistant", "content": answer})

    st.markdown(f"""
<div class="msg-row bot">
    <div class="avatar bot">🎓</div>
    <div class="bubble bot">{answer}</div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="disclaimer">
    This assistant is powered by AI. Always verify important information with the university directly.
</div>
""", unsafe_allow_html=True)
