import streamlit as st
import requests
import json
import os
import re
import html as html_lib
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
AGENT_URL = os.getenv("AGENT_URL", "http://agent-service:9000")
LOG_PATH  = os.path.join(os.path.dirname(__file__), "..", "logs", "chat_history.json")

st.set_page_config(
    page_title="Permata Bank — Contact Center AI",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: #e8eaf0 !important;
}
p, span, label { color: #e8eaf0 !important; }

.stApp {
    background: linear-gradient(135deg, #0a0f1e 0%, #0d1b2e 50%, #091525 100%);
    color: #e8eaf0 !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2e 0%, #091525 100%);
    border-right: 1px solid rgba(196,160,80,0.2);
}
[data-testid="stSidebar"] * { color: #c8ccd8 !important; }

/* ── Chat bubbles ── */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(196,160,80,0.12) !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: rgba(196,160,80,0.08) !important;
    border-color: rgba(196,160,80,0.25) !important;
}

/* Message text */
[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] span,
[data-testid="stChatMessageContent"] div,
[data-testid="stChatMessageContent"] { color: #dde0ea !important; font-size: 0.92rem !important; line-height: 1.65 !important; }
.stChatMessage p, .stChatMessage span, .stChatMessage div, .stChatMessage { color: #dde0ea !important; }
.stMarkdown p, .stMarkdown span { color: #dde0ea !important; }

/* Avatars */
[data-testid="stChatMessageAvatarUser"] {
    background: linear-gradient(135deg, #c4a050, #a07830) !important;
    color: #0a0f1e !important;
}
[data-testid="stChatMessageAvatarAssistant"] {
    background: rgba(196,160,80,0.15) !important;
    border: 1px solid rgba(196,160,80,0.3) !important;
    color: #c4a050 !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background: #1c2a3a !important;
    border: 1px solid rgba(196,160,80,0.5) !important;
    border-radius: 12px !important;
}
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInput"] textarea:active {
    background: #1c2a3a !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 400 !important;
    caret-color: #c4a050 !important;
    border: none !important;
    box-shadow: none !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #6a7489 !important;
    -webkit-text-fill-color: #6a7489 !important;
    opacity: 1 !important;
}
[data-testid="stChatInputSubmitButton"] svg { fill: #c4a050 !important; }
[data-testid="stChatInputSubmitButton"] { background: transparent !important; }

/* ── Header ── */
.header-block {
    background: linear-gradient(90deg, rgba(196,160,80,0.08), transparent);
    border-left: 3px solid #c4a050;
    padding: 18px 24px;
    margin-bottom: 20px;
    border-radius: 0 8px 8px 0;
}
.header-block h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 1.9rem;
    color: #c4a050;
    margin: 0 0 4px 0;
    letter-spacing: -0.5px;
}
.header-block p {
    font-size: 0.82rem;
    color: #7a8499;
    margin: 0;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* ── Status badge ── */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.3);
    color: #4ade80;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    margin-bottom: 20px;
}
.status-dot {
    width: 7px; height: 7px;
    background: #4ade80;
    border-radius: 50%;
    animation: pulse 2s infinite;
}
@keyframes pulse { 0%,100%{opacity:1;} 50%{opacity:0.3;} }

/* ── Sidebar buttons ── */
.stButton > button {
    background: rgba(196,160,80,0.1) !important;
    color: #c4a050 !important;
    border: 1px solid rgba(196,160,80,0.25) !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.8rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: rgba(196,160,80,0.2) !important;
    border-color: #c4a050 !important;
}

hr { border-color: rgba(196,160,80,0.12) !important; }

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(196,160,80,0.12);
    border-radius: 10px;
    padding: 12px 16px;
}
[data-testid="stMetricValue"] { color: #c4a050 !important; font-family: 'DM Serif Display', serif !important; }
[data-testid="stMetricLabel"] { color: #7a8499 !important; font-size: 0.75rem !important; }

/* ── Timestamp ── */
.msg-time { font-size: 0.68rem; color: #3a4459; margin-top: 4px; }

/* ── Citation tooltip ── */
.citation {
    display: inline-block;
    background: rgba(196,160,80,0.18);
    color: #c4a050;
    border: 1px solid rgba(196,160,80,0.4);
    border-radius: 4px;
    padding: 0px 5px;
    font-size: 0.75rem;
    font-weight: 700;
    cursor: pointer;
    position: relative;
    margin: 0 1px;
    transition: background 0.2s;
}
.citation:hover { background: rgba(196,160,80,0.35); }
.citation .tooltip-text {
    visibility: hidden;
    opacity: 0;
    width: 280px;
    background: #0d1b2e;
    border: 1px solid rgba(196,160,80,0.35);
    color: #c8ccd8;
    font-size: 0.75rem;
    font-weight: 400;
    line-height: 1.5;
    border-radius: 8px;
    padding: 10px 14px;
    position: absolute;
    z-index: 9999;
    bottom: 140%;
    left: 50%;
    transform: translateX(-50%);
    box-shadow: 0 8px 24px rgba(0,0,0,0.5);
    transition: opacity 0.2s;
    pointer-events: none;
    white-space: normal;
    text-align: left;
}
.citation .tooltip-text::after {
    content: "";
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border: 6px solid transparent;
    border-top-color: rgba(196,160,80,0.35);
}
.citation:hover .tooltip-text { visibility: visible; opacity: 1; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def render_with_citations(text: str, sources: dict) -> str:
    """Replace [1], [2] etc with hoverable gold badges showing source snippet + filename."""

    def replace_citation(match):
        num = match.group(1)
        src = sources.get(num, {})

        if isinstance(src, dict):
            snippet  = src.get("snippet", "Source not available")
            filename = src.get("filename", "")
        else:
            snippet  = str(src)
            filename = ""

        snippet_safe  = html_lib.escape(snippet)
        filename_safe = html_lib.escape(filename)
        # file_line = (
        #     f'<div style="font-size:0.65rem;color:#7a8499;margin-top:5px;">📄 {filename_safe}</div>'
        #     if filename_safe and filename_safe not in ("unknown", "")
        #     else ""
        # )
        #additional code
        file_line = ""

        if filename_safe and filename_safe not in ("unknown", ""):
            download_url = f"{AGENT_URL}/download?filename={filename_safe}"

            file_line = f"""
            <div style="margin-top:6px;">
                <a href="{download_url}" target="_blank" style="
                    font-size:0.70rem;
                    color:#c4a050;
                    text-decoration:none;
                    border:1px solid rgba(196,160,80,0.4);
                    padding:3px 8px;
                    border-radius:6px;
                    display:inline-block;
                ">
                📄 Download {filename_safe}
                </a>
            </div>
            """
            #additional code
        return (
            f'<span class="citation">[{num}]'
            f'<span class="tooltip-text">'
            f'<strong style="color:#c4a050;font-size:0.78rem;">Source [{num}]</strong>'
            f'<div style="margin-top:5px;color:#c8ccd8;line-height:1.5;">{snippet_safe}...</div>'
            f'{file_line}'
            f'</span></span>'
        )

    safe_text = html_lib.escape(text)
    safe_text = re.sub(r'\[(\d+)\]', replace_citation, safe_text)
    safe_text = re.sub(r'&#91;(\d+)&#93;', replace_citation, safe_text)
    return safe_text


def call_agent(query: str) -> tuple:
    """Returns (answer: str, sources: dict)."""
    try:
        # res = requests.post(
        #     f"{AGENT_URL}/chat",
        #     params={"query": query},
        #     timeout=60,
        # )
        #additinal code
        print(f"[CHAT] Query received: {query}")
        res = requests.post(
            f"{AGENT_URL}/chat",
            json={"query": query},   # ✅ IMPORTANT
            timeout=60,
        )
        #additinal code
        res.raise_for_status()
        data = res.json()
        return data.get("answer", "No answer returned."), data.get("sources", {})
    except requests.exceptions.ConnectionError:
        return "⚠️ Cannot connect to the agent service. Make sure Docker is running.", {}
    except requests.exceptions.Timeout:
        return "⚠️ Request timed out. The agent took too long to respond.", {}
    except Exception as e:
        return f"⚠️ Error: {str(e)}", {}


def save_log(history: list):
    """Overwrite chat_history.json with current session."""
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def archive_log(history: list):
    """Save session to logs/history/ with timestamp + first-message title."""
    if not history:
        return
    try:
        history_dir = os.path.join(os.path.dirname(LOG_PATH), "history")
        os.makedirs(history_dir, exist_ok=True)
        first_msg  = next((m["content"] for m in history if m["role"] == "user"), "session")
        title      = first_msg[:30].strip().replace(" ", "_").replace("/", "-")
        timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath   = os.path.join(history_dir, f"{timestamp}_{title}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({
                "session_date":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_messages":  len(history),
                "messages":        history,
            }, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_log() -> list:
    try:
        if os.path.exists(LOG_PATH):
            with open(LOG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []


def load_history_sessions() -> list:
    """Return archived session filenames sorted newest first."""
    try:
        history_dir = os.path.join(os.path.dirname(LOG_PATH), "history")
        if not os.path.exists(history_dir):
            return []
        return sorted(
            [f for f in os.listdir(history_dir) if f.endswith(".json")],
            reverse=True,
        )
    except Exception:
        return []


def rename_session(old_filename: str, new_name: str):
    """Rename session file keeping the timestamp prefix."""
    try:
        history_dir = os.path.join(os.path.dirname(LOG_PATH), "history")
        parts       = old_filename.replace(".json", "").split("_", 2)
        safe_name   = new_name.strip().replace(" ", "_").replace("/", "-")[:40]
        new_filename = f"{parts[0]}_{parts[1]}_{safe_name}.json" if len(parts) >= 2 else f"{safe_name}.json"
        os.rename(
            os.path.join(history_dir, old_filename),
            os.path.join(history_dir, new_filename),
        )
    except Exception:
        pass


def delete_session(filename: str):
    """Permanently delete an archived session."""
    try:
        history_dir = os.path.join(os.path.dirname(LOG_PATH), "history")
        os.remove(os.path.join(history_dir, filename))
    except Exception:
        pass


def check_health() -> bool:
    try:
        res = requests.get(f"{AGENT_URL}/", timeout=5)
        return res.status_code == 200
    except Exception:
        return False


# ── Session state ─────────────────────────────────────────────────────────────
if "messages"       not in st.session_state: st.session_state.messages       = load_log()
if "renaming"       not in st.session_state: st.session_state.renaming       = None
if "confirm_delete" not in st.session_state: st.session_state.confirm_delete = None


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💎 Permata Bank")
    st.markdown("**Contact Center AI**")
    st.markdown("---")

    # Health status
    is_online    = check_health()
    status_text  = "Agent Online" if is_online else "Agent Offline"
    status_color = "#4ade80"      if is_online else "#f87171"
    st.markdown(f"""
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;">
            <div style="width:8px;height:8px;border-radius:50%;background:{status_color};"></div>
            <span style="font-size:0.78rem;color:{status_color};font-weight:600;
                         text-transform:uppercase;letter-spacing:0.08em;">{status_text}</span>
        </div>
    """, unsafe_allow_html=True)

    # total_msgs = len([m for m in st.session_state.messages if m["role"] == "user"])
    total_msgs = len([
    m for m in st.session_state.messages
    if isinstance(m, dict) and m.get("role") == "user"
])
    c1, c2 = st.columns(2)
    c1.metric("Queries", total_msgs)
    c2.metric("Session", "Active")

    # Sample prompts
    st.markdown("---")
    st.markdown("**💡 Sample Prompts**")
    sample_prompts = [
        "Apa produk tabungan Permata Bank?",
        "How to open a new account?",
        "Berapa bunga deposito saat ini?",
        "What are the KYC requirements?",
        "Bagaimana cara transfer antar bank?",
    ]
    for prompt in sample_prompts:
        if st.button(prompt, key=f"sample_{prompt}", use_container_width=True):
            st.session_state["prefill"] = prompt
            st.rerun()

    # ── Past Sessions ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("**📋 Past Sessions**")
    sessions = load_history_sessions()

    if sessions:
        history_dir = os.path.join(os.path.dirname(LOG_PATH), "history")

        for session_file in sessions[:10]:
            parts = session_file.replace(".json", "").split("_", 2)
            try:
                date_str = f"{parts[0][:4]}-{parts[0][4:6]}-{parts[0][6:]}"
                time_str = f"{parts[1][:2]}:{parts[1][2:4]}"
                label    = parts[2].replace("_", " ") if len(parts) > 2 else "session"
                display  = label[:22]
                sub      = f"{date_str} {time_str}"
            except Exception:
                display = session_file[:28]
                sub     = ""

            # ── Rename mode ───────────────────────────────────────────────────
            if st.session_state.renaming == session_file:
                new_name = st.text_input(
                    "Rename",
                    value=label.replace("_", " "),
                    key=f"rename_input_{session_file}",
                    label_visibility="collapsed",
                    placeholder="Enter new name...",
                )
                col_s, col_c = st.columns(2)
                with col_s:
                    if st.button("✅ Save", key=f"save_rename_{session_file}", use_container_width=True):
                        if new_name.strip():
                            rename_session(session_file, new_name.strip())
                        st.session_state.renaming = None
                        st.rerun()
                with col_c:
                    if st.button("✖ Cancel", key=f"cancel_rename_{session_file}", use_container_width=True):
                        st.session_state.renaming = None
                        st.rerun()

            # ── Delete confirm ────────────────────────────────────────────────
            elif st.session_state.confirm_delete == session_file:
                st.markdown(
                    f'<div style="font-size:0.75rem;color:#f87171;padding:4px 0;">'
                    f'Delete "{display}"?</div>',
                    unsafe_allow_html=True,
                )
                col_y, col_n = st.columns(2)
                with col_y:
                    if st.button("🗑 Yes", key=f"confirm_del_{session_file}", use_container_width=True):
                        delete_session(session_file)
                        st.session_state.confirm_delete = None
                        st.rerun()
                with col_n:
                    if st.button("✖ No", key=f"cancel_del_{session_file}", use_container_width=True):
                        st.session_state.confirm_delete = None
                        st.rerun()

            # ── Normal row ────────────────────────────────────────────────────
            else:
                col_load, col_rename, col_del = st.columns([5, 1, 1])
                with col_load:
                    st.markdown(
                        f'<div style="font-size:0.78rem;color:#c4a050;font-weight:500;'
                        f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
                        f'💬 {display}</div>'
                        f'<div style="font-size:0.65rem;color:#3a4459;">{sub}</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button("load", key=f"load_{session_file}", use_container_width=True, help=f"Load: {display}"):
                        try:
                            with open(os.path.join(history_dir, session_file), "r", encoding="utf-8") as f:
                                data = json.load(f)
                                # st.session_state.messages = data.get("messages", data)
                                #edit code
                                loaded = data.get("messages", data)

                                # sanitize messages
                                clean_messages = []
                                for m in loaded:
                                    if isinstance(m, dict):
                                        clean_messages.append({
                                            "role": m.get("role", "assistant"),
                                            "content": m.get("content", ""),
                                            "sources": m.get("sources", {}),
                                            "time": m.get("time", "")
                                        })

                                st.session_state.messages = clean_messages
                                #edit code
                                save_log(st.session_state.messages)
                                st.rerun()
                        except Exception:
                            pass
                with col_rename:
                    if st.button("✏️", key=f"rename_{session_file}", help="Rename session"):
                        st.session_state.renaming       = session_file
                        st.session_state.confirm_delete = None
                        st.rerun()
                with col_del:
                    if st.button("🗑", key=f"delete_{session_file}", help="Delete session"):
                        st.session_state.confirm_delete = session_file
                        st.session_state.renaming       = None
                        st.rerun()

            st.markdown('<hr style="margin:4px 0;border-color:rgba(196,160,80,0.08);">', unsafe_allow_html=True)

    else:
        st.markdown(
            '<div style="font-size:0.75rem;color:#3a4459;padding:8px 0;">'
            'No saved sessions yet.<br>Click ✏️ New Chat to start.</div>',
            unsafe_allow_html=True,
        )

    # ── Configuration ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("**⚙️ Configuration**")
    st.text_input("Agent URL", value=AGENT_URL, key="agent_url_input")

    st.markdown("---")

    # New Chat
    if st.button("✏️ New Chat", use_container_width=True):
        archive_log(st.session_state.messages)
        st.session_state.messages = []
        save_log([])
        st.rerun()

    # Save Chat Log download
    if st.session_state.messages:
        log_json = json.dumps(st.session_state.messages, ensure_ascii=False, indent=2)
        st.download_button(
            label="💾 Save Chat Log",
            data=log_json,
            file_name=f"chat_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True,
        )
    else:
        st.button("💾 Save Chat Log", disabled=True, use_container_width=True)

    # Clear history
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.messages = []
        save_log([])
        st.rerun()

    st.markdown("""
        <div style="font-size:0.7rem;color:#3a4459;margin-top:24px;text-align:center;">
            Powered by LangGraph + FAISS<br>Multilingual RAG Pipeline
        </div>
    """, unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-block">
    <h1>💎 Contact Center AI</h1>
    <p>Permata Bank · Multilingual Knowledge Assistant</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="status-badge">
    <div class="status-dot"></div>
    RAG Pipeline Active
</div>
""", unsafe_allow_html=True)


# ── Chat history ──────────────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown("""
        <div style="text-align:center;padding:60px 20px;">
            <div style="font-size:2.5rem;margin-bottom:12px;">💬</div>
            <div style="font-family:'DM Serif Display',serif;font-size:1.1rem;
                        color:#5a6478;margin-bottom:8px;">Start a conversation</div>
            <div style="font-size:0.8rem;color:#3a4459;">
                Ask anything about Permata Bank products &amp; services.<br>
                Supports Bahasa Indonesia &amp; English.
            </div>
        </div>
    """, unsafe_allow_html=True)
else:
    for msg in st.session_state.messages:
        if not isinstance(msg, dict):
            continue

        role     = msg.get("role", "assistant")   # fallback
        content  = msg.get("content", "")
    # for msg in st.session_state.messages:
    #     role     = msg["role"]
    #     content  = msg["content"]
        time_str = msg.get("time", "")

        if role == "user":
            with st.chat_message("user", avatar="👤"):
                st.write(content)
                st.markdown(f'<div class="msg-time">{time_str}</div>', unsafe_allow_html=True)
        else:
            sources = msg.get("sources", {})
            with st.chat_message("assistant", avatar="💎"):
                if sources:
                    st.markdown(render_with_citations(content, sources), unsafe_allow_html=True)
                else:
                    st.write(content)
                st.markdown(f'<div class="msg-time">{time_str}</div>', unsafe_allow_html=True)


# ── Chat input ────────────────────────────────────────────────────────────────
prefill    = st.session_state.pop("prefill", None)
user_input = st.chat_input(placeholder="Ask about Permata Bank products, services...")
query      = prefill or user_input

if query and query.strip():
    query = query.strip()
    now   = datetime.now().strftime("%H:%M")

    # Show user bubble immediately
    with st.chat_message("user", avatar="👤"):
        st.write(query)
        st.markdown(f'<div class="msg-time">{now}</div>', unsafe_allow_html=True)

    st.session_state.messages.append({"role": "user", "content": query, "time": now})

    # Call agent
    with st.chat_message("assistant", avatar="💎"):
        with st.spinner("Agent is thinking..."):
            answer, sources = call_agent(query)
        if sources:
            st.markdown(render_with_citations(answer, sources), unsafe_allow_html=True)
        else:
            st.write(answer)
        reply_time = datetime.now().strftime("%H:%M")
        st.markdown(f'<div class="msg-time">{reply_time}</div>', unsafe_allow_html=True)

    st.session_state.messages.append({
        "role":    "assistant",
        "content": answer,
        "sources": sources,
        "time":    reply_time,
    })

    save_log(st.session_state.messages)
    st.rerun()