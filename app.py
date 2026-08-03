import base64
import json
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from menu_pdf import build_menu_pdf

load_dotenv()

MODEL = "llama-3.3-70b-versatile"

# ── Page setup (must be the first Streamlit call) ─────────────
st.set_page_config(
    page_title="Feane Cafe",
    page_icon="☕",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ── Data ──────────────────────────────────────────────────────
@st.cache_data
def load_cafe_data():
    with open("cafe_data.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def get_logo_base64():
    try:
        with open("logo.svg", "r", encoding="utf-8") as f:
            return base64.b64encode(f.read().encode()).decode()
    except OSError:
        return None


@st.cache_data
def get_menu_pdf(data):
    return build_menu_pdf(data)


def build_context(data):
    lines = [
        f"Cafe Name: {data['cafe_name']}",
        f"Tagline: {data['tagline']}",
        f"Address: {data['location']['address']}, {data['location']['city']}",
        f"Parking: {data['location']['parking']}",
        f"Phone: {data['contact']['phone']}",
        f"Email: {data['contact']['email']}",
        f"Hours Monday-Friday: {data['hours']['monday_friday']}",
        f"Hours Saturday-Sunday: {data['hours']['saturday_sunday']}",
        f"Hours Holidays: {data['hours']['holidays']}",
        "\nHOT DRINKS MENU:",
    ]
    for item in data["menu"]["hot_drinks"]:
        lines.append(f"  {item['name']} - ${item['price']} | {item['description']}")
    lines.append("\nCOLD DRINKS MENU:")
    for item in data["menu"]["cold_drinks"]:
        lines.append(f"  {item['name']} - ${item['price']} | {item['description']}")
    lines.append("\nFOOD MENU:")
    for item in data["menu"]["food"]:
        lines.append(f"  {item['name']} - ${item['price']} | {item['description']}")
    lines += [
        f"\nWiFi Network: {data['wifi']['network']}",
        f"WiFi Password: {data['wifi']['password']}",
        f"Facilities: {', '.join(data['facilities'])}",
        f"Specialties: {', '.join(data['specialties'])}",
        f"Reservations: {data['policies']['reservations']}",
        f"Payment: {data['policies']['payment']}",
        f"Loyalty Program: {data['policies']['loyalty']}",
    ]
    return "\n".join(lines)


# ── Credentials ───────────────────────────────────────────────
def get_api_key():
    """Streamlit Cloud secrets first, local .env second."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY")


# ── Groq LLM chat (streamed) ──────────────────────────────────
def stream_reply(messages, context, api_key):
    client = Groq(api_key=api_key)
    system_prompt = f"""You are a warm, knowledgeable assistant for {CAFE_NAME}.
Your job is to help customers with any questions about the cafe.
Be friendly, enthusiastic, and use occasional emojis to feel welcoming.
Always answer based on the cafe data provided. If something is not in the data, politely say you are not sure.
Keep answers helpful and concise.

CAFE DATA:
{context}"""

    groq_messages = [{"role": "system", "content": system_prompt}]
    groq_messages += [{"role": m["role"], "content": m["content"]} for m in messages]

    stream = client.chat.completions.create(
        model=MODEL,
        messages=groq_messages,
        max_tokens=512,
        temperature=0.7,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


data = load_cafe_data()
CAFE_NAME = data["cafe_name"]
context = build_context(data)
logo_b64 = get_logo_base64()

# ── Styling ───────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;800&family=Lato:wght@300;400;700&display=swap');

:root {
    --gold: #c8860a;
    --gold-soft: #e0a63c;
    --cream: #f5e6c8;
    --coffee: #1e1005;
    --coffee-deep: #120a03;
}

html, body, [class*="css"] { font-family: 'Lato', sans-serif; }
h1, h2, h3 { font-family: 'Playfair Display', serif !important; }

/* Hide Streamlit chrome: deploy button, hamburger, footer badge */
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu, header, footer { display: none !important; visibility: hidden !important; }
.block-container { padding-top: 2rem !important; }

/* ── Hero ─────────────────────────────────────────────── */
.hero {
    position: relative;
    text-align: center;
    padding: 2.2rem 1rem 1.8rem;
    border-radius: 24px;
    margin-bottom: 1.6rem;
    overflow: hidden;
    background:
        radial-gradient(120% 90% at 50% -10%, rgba(200,134,10,0.28) 0%, transparent 60%),
        linear-gradient(165deg, #241405 0%, #150c04 55%, #0d0602 100%);
    border: 1px solid rgba(200,134,10,0.35);
    box-shadow: 0 18px 45px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,215,140,0.12);
    animation: riseIn 0.9s cubic-bezier(.21,1,.21,1);
}
@keyframes riseIn {
    from { opacity: 0; transform: translateY(-18px) scale(.985); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}
.hero::after {
    content: "";
    position: absolute; inset: 0;
    background: linear-gradient(115deg, transparent 35%, rgba(255,225,160,0.09) 50%, transparent 65%);
    transform: translateX(-100%);
    animation: sweep 6s ease-in-out infinite;
}
@keyframes sweep { 0%,65% { transform: translateX(-100%);} 100% { transform: translateX(100%);} }

.hero-logo { margin: 0 auto .6rem; animation: float 4s ease-in-out infinite; }
@keyframes float { 0%,100% { transform: translateY(0);} 50% { transform: translateY(-9px);} }

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 3.1rem; font-weight: 800; letter-spacing: .04em;
    margin: .3rem 0 .1rem;
    background: linear-gradient(100deg, #b9770a 0%, #ffe9b8 45%, #c8860a 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 5s linear infinite;
}
@keyframes shimmer { to { background-position: 200% center; } }

.hero-tagline { color: #e8d4ab; font-style: italic; font-size: 1.08rem; opacity: .92; margin: 0; }

.hero-badges { margin-top: .9rem; display: flex; gap: .5rem; justify-content: center; flex-wrap: wrap; }
.badge {
    font-size: .76rem; letter-spacing: .04em;
    padding: .3rem .75rem; border-radius: 999px;
    background: rgba(200,134,10,0.13);
    border: 1px solid rgba(200,134,10,0.4);
    color: #f0dcb4;
}
.badge.open  { background: rgba(70,160,80,0.16); border-color: rgba(90,200,110,0.45); color: #b6e7bd; }
.badge.shut  { background: rgba(160,70,70,0.16); border-color: rgba(200,90,90,0.45); color: #f0bcbc; }

/* ── Chat ─────────────────────────────────────────────── */
.stChatMessage {
    border-radius: 18px; padding: 10px; margin: .45rem 0;
    animation: slideIn .35s ease-out;
}
@keyframes slideIn { from { opacity:0; transform: translateY(8px);} to { opacity:1; transform:none;} }

div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, rgba(200,134,10,0.14) 0%, rgba(200,134,10,0.05) 100%);
    border-left: 3px solid var(--gold);
}
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {
    background: linear-gradient(135deg, rgba(60,36,12,0.45) 0%, rgba(30,16,5,0.25) 100%);
    border-left: 3px solid #8b5a00;
}
[data-testid="stChatInput"] { border: 1px solid rgba(200,134,10,.45); border-radius: 16px; }

/* ── Sidebar ──────────────────────────────────────────── */
div[data-testid="stSidebar"] {
    border-right: 1px solid rgba(200,134,10,.45);
    background: linear-gradient(180deg, #120a03 0%, #1e1005 100%);
}
.side-head { text-align: center; padding: .4rem 0 .2rem; }
.side-head h2 { margin: 0; font-size: 1.35rem; color: var(--cream); }
.side-head p { margin: .15rem 0 0; font-size: .78rem; color: #a8906a; letter-spacing: .05em; }

.side-label {
    font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
    color: #a8906a; margin: .2rem 0 .5rem; font-weight: 700;
}

.info-card {
    background: linear-gradient(135deg, #1e1005 0%, #2c1a08 100%);
    padding: .6rem .75rem; border-radius: 12px; margin: .4rem 0;
    border-left: 3px solid var(--gold);
    font-size: .86rem; color: #e8d9bb;
    transition: transform .25s ease, box-shadow .25s ease;
}
.info-card:hover { transform: translateX(4px); box-shadow: 0 6px 18px rgba(200,134,10,.25); }
.info-card b { color: var(--gold-soft); }

/* Buttons */
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; font-weight: 600; border: 1px solid rgba(200,134,10,.45);
    transition: transform .2s ease, box-shadow .2s ease, background .2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(200,134,10,.32);
    border-color: var(--gold);
}
.stDownloadButton > button {
    background: linear-gradient(135deg, var(--gold) 0%, #8b5a00 100%);
    color: #1a0f04 !important;
}

/* ── Menu cards ───────────────────────────────────────── */
.menu-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: .7rem; margin: .4rem 0 1rem; }
.menu-card {
    background: linear-gradient(140deg, rgba(45,26,10,.85) 0%, rgba(24,14,5,.9) 100%);
    border: 1px solid rgba(200,134,10,.28);
    border-radius: 16px; padding: .85rem .95rem;
    transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
}
.menu-card:hover {
    transform: translateY(-4px);
    border-color: rgba(200,134,10,.7);
    box-shadow: 0 12px 26px rgba(0,0,0,.45);
}
.menu-card .row { display: flex; align-items: baseline; justify-content: space-between; gap: .5rem; }
.menu-card .name { font-family:'Playfair Display',serif; font-size: 1.02rem; font-weight: 700; color: var(--cream); }
.menu-card .price {
    font-weight: 700; font-size: .9rem; color: #1a0f04;
    background: linear-gradient(135deg, var(--gold-soft), var(--gold));
    padding: .12rem .5rem; border-radius: 999px; white-space: nowrap;
}
.menu-card .desc { margin-top: .3rem; font-size: .82rem; color: #b7a483; line-height: 1.35; }

.section-head {
    display:flex; align-items:center; gap:.6rem;
    margin: 1.1rem 0 .3rem; color: var(--cream);
    font-family:'Playfair Display',serif; font-size: 1.3rem; font-weight: 700;
}
.section-head::after { content:""; flex:1; height:1px; background: linear-gradient(90deg, rgba(200,134,10,.6), transparent); }

.cafe-footer { text-align:center; margin: 2rem 0 .5rem; font-size:.78rem; color:#8a734f; letter-spacing:.03em; }

::-webkit-scrollbar { width: 9px; }
::-webkit-scrollbar-track { background: var(--coffee-deep); }
::-webkit-scrollbar-thumb { background: linear-gradient(180deg, var(--gold) 0%, #8b5a00 100%); border-radius: 5px; }
</style>
""", unsafe_allow_html=True)


# ── Conversation state ────────────────────────────────────────
def welcome_message():
    return (
        f"👋 Welcome to **{CAFE_NAME}**!\n\n"
        "I'm your cafe assistant. Ask me about:\n\n"
        "- ☕ **Our menu** — hot drinks, cold drinks and kitchen\n"
        "- 🕐 **Hours** — when we're brewing\n"
        "- 📍 **Location** — finding us and parking\n"
        "- 📶 **Amenities** — WiFi, seating, facilities\n"
        "- 🎁 **Rewards** — how the loyalty card works\n\n"
        "What can I get started for you? 😊"
    )


def blank_chat():
    return {
        "title": "New conversation",
        "started": datetime.now().strftime("%I:%M %p"),
        "messages": [{"role": "assistant", "content": welcome_message()}],
    }


if "chats" not in st.session_state:
    st.session_state.chats = [blank_chat()]
    st.session_state.active = 0
if "pending" not in st.session_state:
    st.session_state.pending = None

active_chat = st.session_state.chats[st.session_state.active]


def start_new_chat():
    st.session_state.chats.append(blank_chat())
    st.session_state.active = len(st.session_state.chats) - 1
    st.session_state.pending = None


def clear_all_chats():
    st.session_state.chats = [blank_chat()]
    st.session_state.active = 0
    st.session_state.pending = None


def is_open_now():
    """Rough open/closed badge from the weekday vs weekend hours."""
    now = datetime.now()
    key = "saturday_sunday" if now.weekday() >= 5 else "monday_friday"
    try:
        start_s, end_s = [p.strip() for p in data["hours"][key].split("-")]
        start = datetime.strptime(start_s, "%I:%M %p").time()
        end = datetime.strptime(end_s, "%I:%M %p").time()
        return start <= now.time() <= end, data["hours"][key]
    except (ValueError, KeyError):
        return None, data["hours"][key]


# ── Hero ──────────────────────────────────────────────────────
open_now, today_hours = is_open_now()
if open_now is True:
    status = f'<span class="badge open">● Open now · {today_hours}</span>'
elif open_now is False:
    status = f'<span class="badge shut">● Closed · today {today_hours}</span>'
else:
    status = f'<span class="badge">● Today {today_hours}</span>'

logo_img = (f'<img src="data:image/svg+xml;base64,{logo_b64}" width="150" class="hero-logo">'
            if logo_b64 else "")

st.markdown(f"""
<div class="hero">
    {logo_img}
    <div class="hero-title">{CAFE_NAME}</div>
    <p class="hero-tagline">✨ {data['tagline']} ✨</p>
    <div class="hero-badges">
        {status}
        <span class="badge">📍 {data['location']['city']}</span>
        <span class="badge">📶 Free WiFi</span>
        <span class="badge">🐾 Pet friendly</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
        <div class="side-head">
            <h2>☕ {CAFE_NAME}</h2>
            <p>ASSISTANT</p>
        </div>
    """, unsafe_allow_html=True)
    st.divider()

    if st.button("✨  New Chat", use_container_width=True, type="primary",
                 help="Start a fresh conversation and keep this one"):
        start_new_chat()
        st.rerun()

    if st.button("🗑️  Clear Chat History", use_container_width=True,
                 help="Delete every conversation and start over"):
        clear_all_chats()
        st.rerun()

    # Conversation switcher
    if len(st.session_state.chats) > 1:
        st.markdown('<div class="side-label">Conversations</div>', unsafe_allow_html=True)
        for i, chat in enumerate(reversed(st.session_state.chats)):
            idx = len(st.session_state.chats) - 1 - i
            marker = "🟡" if idx == st.session_state.active else "○"
            if st.button(f"{marker}  {chat['title']}", key=f"chat_{idx}",
                         use_container_width=True, type="tertiary"):
                st.session_state.active = idx
                st.rerun()

    st.divider()

    st.markdown('<div class="side-label">Take the menu with you</div>', unsafe_allow_html=True)
    st.download_button(
        "📄 Download Menu (PDF)",
        data=get_menu_pdf(data),
        file_name=f"{CAFE_NAME.replace(' ', '-').lower()}-menu.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

    st.divider()

    st.markdown('<div class="side-label">Quick info</div>', unsafe_allow_html=True)
    st.markdown(f"""
        <div class="info-card">🕐 <b>Mon–Fri</b><br>{data['hours']['monday_friday']}</div>
        <div class="info-card">🕐 <b>Sat–Sun</b><br>{data['hours']['saturday_sunday']}</div>
        <div class="info-card">📍 <b>Location</b><br>{data['location']['address']}<br>{data['location']['city']}</div>
        <div class="info-card">📞 <b>Call us</b><br>{data['contact']['phone']}</div>
        <div class="info-card">📧 <b>Email</b><br>{data['contact']['email']}</div>
        <div class="info-card">📶 <b>WiFi</b><br>{data['wifi']['network']} / {data['wifi']['password']}</div>
    """, unsafe_allow_html=True)

# ── Resolve input before rendering, so new turns land in order ─
prompt = st.chat_input(f"Ask me anything about {CAFE_NAME}... ☕")
if st.session_state.pending:
    prompt = st.session_state.pending
    st.session_state.pending = None

if prompt:
    api_key = get_api_key()
    if not api_key:
        st.error(
            "⚠️ No Groq API key found. Set `GROQ_API_KEY` in your `.env` file locally, "
            "or add it under **Secrets** in your deployment settings."
        )
        st.stop()

    active_chat["messages"].append({"role": "user", "content": prompt})
    if active_chat["title"] == "New conversation":
        active_chat["title"] = prompt[:28] + ("…" if len(prompt) > 28 else "")

# ── Tabs ──────────────────────────────────────────────────────
chat_tab, menu_tab = st.tabs(["💬  Chat with us", "📖  Our Menu"])

with menu_tab:
    st.markdown('<div class="section-head">Browse the menu</div>', unsafe_allow_html=True)
    st.caption("Everything we serve, with prices. Grab the PDF to keep or print it.")

    st.download_button(
        "📄 Download the full menu as PDF",
        data=get_menu_pdf(data),
        file_name=f"{CAFE_NAME.replace(' ', '-').lower()}-menu.pdf",
        mime="application/pdf",
        use_container_width=True,
        key="dl_menu_main",
    )

    for key, label, icon in [("hot_drinks", "Hot Drinks", "🔥"),
                             ("cold_drinks", "Cold Drinks", "🧊"),
                             ("food", "Kitchen", "🍽️")]:
        items = data["menu"].get(key, [])
        if not items:
            continue
        st.markdown(f'<div class="section-head">{icon} {label}</div>', unsafe_allow_html=True)
        cards = "".join(
            f"""<div class="menu-card">
                    <div class="row">
                        <span class="name">{item['name']}</span>
                        <span class="price">${item['price']:.2f}</span>
                    </div>
                    <div class="desc">{item['description']}</div>
                </div>"""
            for item in items
        )
        st.markdown(f'<div class="menu-grid">{cards}</div>', unsafe_allow_html=True)

    st.markdown(f"""
        <div class="section-head">☕ Good to know</div>
        <div class="info-card"><b>Specialties</b><br>{', '.join(data['specialties'])}</div>
        <div class="info-card"><b>Facilities</b><br>{', '.join(data['facilities'])}</div>
        <div class="info-card"><b>Loyalty</b><br>{data['policies']['loyalty']}</div>
        <div class="info-card"><b>Payment</b><br>{data['policies']['payment']}</div>
        <div class="info-card"><b>Reservations</b><br>{data['policies']['reservations']}</div>
    """, unsafe_allow_html=True)

with chat_tab:
    for msg in active_chat["messages"]:
        avatar = "☕" if msg["role"] == "assistant" else "🙂"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    if prompt:
        # Stream the answer to the turn we appended above
        with st.chat_message("assistant", avatar="☕"):
            try:
                reply = st.write_stream(
                    stream_reply(active_chat["messages"], context, get_api_key())
                )
                active_chat["messages"].append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"⚠️ Sorry, something went wrong: {e}")
                active_chat["messages"].pop()

    # Suggestion chips — only while the conversation is still fresh
    elif len(active_chat["messages"]) == 1:
        st.markdown('<div class="side-label">Try asking</div>', unsafe_allow_html=True)
        suggestions = [
            "☕ What's your signature drink?",
            "🥗 Do you have vegan options?",
            "🕐 What time do you close today?",
            "🎁 How does the loyalty card work?",
            "🐾 Can I bring my dog?",
            "🅿️ Where can I park?",
        ]
        cols = st.columns(2)
        for i, text in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(text, key=f"sug_{i}", use_container_width=True):
                    st.session_state.pending = text.split(" ", 1)[1]
                    st.rerun()

st.markdown(
    f'<div class="cafe-footer">{CAFE_NAME} · {data["location"]["address"]}, '
    f'{data["location"]["city"]} · {data["contact"]["phone"]}</div>',
    unsafe_allow_html=True,
)
