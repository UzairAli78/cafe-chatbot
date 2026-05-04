import streamlit as st
import json
from groq import Groq
import os
from dotenv import load_dotenv
import base64

load_dotenv()

# ── Load cafe data from JSON file ──────────────────────────────
@st.cache_data
def load_cafe_data():
    with open("cafe_data.json", "r") as f:
        return json.load(f)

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
    for item in data['menu']['hot_drinks']:
        lines.append(f"  {item['name']} - ${item['price']} | {item['description']}")
    lines.append("\nCOLD DRINKS MENU:")
    for item in data['menu']['cold_drinks']:
        lines.append(f"  {item['name']} - ${item['price']} | {item['description']}")
    lines.append("\nFOOD MENU:")
    for item in data['menu']['food']:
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

# ── Load and encode logo ───────────────────────────────────────
@st.cache_data
def get_logo_base64():
    try:
        with open("logo.svg", "r") as f:
            svg_content = f.read()
        return base64.b64encode(svg_content.encode()).decode()
    except:
        return None

# ── Groq LLM chat ──────────────────────────────────────────────
def chat_with_groq(messages, context, api_key):
    client = Groq(api_key=api_key)

    system_prompt = f"""You are a warm, knowledgeable assistant for The Cozy Corner Cafe.
Your job is to help customers with any questions about the cafe.
Be friendly, enthusiastic, and use occasional emojis to feel welcoming.
Always answer based on the cafe data provided. If something is not in the data, politely say you are not sure.
Keep answers helpful and concise.

CAFE DATA:
{context}"""

    groq_messages = [{"role": "system", "content": system_prompt}]
    for msg in messages:
        groq_messages.append({"role": msg["role"], "content": msg["content"]})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=groq_messages,
        max_tokens=512,
        temperature=0.7,
    )
    return response.choices[0].message.content

# ── Page setup ────────────────────────────────────────────────
st.set_page_config(
    page_title="The Cozy Corner Cafe",
    page_icon="☕",
    layout="centered"
)

# Custom CSS for enhanced cafe atmosphere
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;700&display=swap');

/* Global Styles */
html, body, [class*="css"] {
    font-family: 'Lato', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
}

/* Header Animation */
.cafe-header {
    text-align: center;
    padding: 2rem 0 1rem 0;
    background: linear-gradient(180deg, #1e1005 0%, #120a03 100%);
    border-radius: 20px;
    margin-bottom: 2rem;
    box-shadow: 0 4px 20px rgba(200, 134, 10, 0.3);
    animation: fadeIn 1s ease-in;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(-20px); }
    to { opacity: 1; transform: translateY(0); }
}

.cafe-logo {
    margin: 0 auto 1rem;
    animation: float 3s ease-in-out infinite;
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}

.cafe-title {
    font-size: 3rem !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, #c8860a 0%, #f5e6c8 50%, #c8860a 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0.5rem 0 !important;
    animation: shimmer 3s ease-in-out infinite;
}

@keyframes shimmer {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

.cafe-tagline {
    font-size: 1.2rem;
    color: #f5e6c8;
    font-style: italic;
    opacity: 0.9;
}

/* Enhanced Chat Messages */
.stChatMessage {
    border-radius: 20px;
    padding: 8px;
    margin: 0.5rem 0;
    backdrop-filter: blur(10px);
    animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
    from { opacity: 0; transform: translateX(-20px); }
    to { opacity: 1; transform: translateX(0); }
}

/* User messages */
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, #c8860a20 0%, #c8860a10 100%);
    border-left: 3px solid #c8860a;
}

/* Assistant messages */
div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {
    background: linear-gradient(135deg, #1e100520 0%, #1e100510 100%);
    border-left: 3px solid #8b5a00;
}

/* Chat Input Enhancement */
.stChatInputContainer {
    border-top: 2px solid #c8860a;
    padding-top: 1rem;
    background: linear-gradient(180deg, transparent 0%, #120a0320 100%);
}

/* Sidebar Enhancements */
div[data-testid="stSidebar"] {
    border-right: 2px solid #c8860a;
    background: linear-gradient(180deg, #120a03 0%, #1e1005 100%);
}

.sidebar-section {
    background: #1e1005;
    padding: 1rem;
    border-radius: 15px;
    margin: 0.5rem 0;
    border: 1px solid #3a2510;
    transition: all 0.3s ease;
}

.sidebar-section:hover {
    border-color: #c8860a;
    box-shadow: 0 2px 10px rgba(200, 134, 10, 0.2);
    transform: translateX(5px);
}

/* Info Cards */
.info-card {
    background: linear-gradient(135deg, #1e1005 0%, #3a2510 100%);
    padding: 0.8rem;
    border-radius: 12px;
    margin: 0.5rem 0;
    border-left: 3px solid #c8860a;
    transition: all 0.3s ease;
}

.info-card:hover {
    transform: translateX(5px);
    box-shadow: 0 4px 15px rgba(200, 134, 10, 0.3);
}

/* Button Styles */
.stButton>button {
    background: linear-gradient(135deg, #c8860a 0%, #8b5a00 100%);
    color: #f5e6c8;
    font-weight: 600;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.2rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(200, 134, 10, 0.3);
}

.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(200, 134, 10, 0.5);
    background: linear-gradient(135deg, #d69610 0%, #9a6500 100%);
}

/* Decorative Elements */
.coffee-bean {
    display: inline-block;
    width: 8px;
    height: 12px;
    background: #8b5a00;
    border-radius: 50%;
    margin: 0 4px;
    animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

/* Spinner Enhancement */
.stSpinner > div {
    border-top-color: #c8860a !important;
}

/* Scrollbar Styling */
::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-track {
    background: #120a03;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #c8860a 0%, #8b5a00 100%);
    border-radius: 5px;
}

::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #d69610 0%, #9a6500 100%);
}
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────
data = load_cafe_data()
context = build_context(data)
logo_b64 = get_logo_base64()

# ── Enhanced Header with Logo ─────────────────────────────────
header_html = f"""
<div class="cafe-header">
    {'<img src="data:image/svg+xml;base64,' + logo_b64 + '" width="200" class="cafe-logo">' if logo_b64 else ''}
    <h1 class="cafe-title">{data['cafe_name']}</h1>
    <p class="cafe-tagline">✨ {data['tagline']} ✨</p>
</div>
"""
st.markdown(header_html, unsafe_allow_html=True)

# ── Enhanced Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h2 style="margin: 0;">☕ Cafe Assistant</h2>
        </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Quick Info Section
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### 📋 Quick Info")
    st.markdown(f"""
        <div class="info-card">
            🕐 <b>Mon–Fri:</b><br>{data['hours']['monday_friday']}
        </div>
        <div class="info-card">
            🕐 <b>Sat–Sun:</b><br>{data['hours']['saturday_sunday']}
        </div>
        <div class="info-card">
            📍 <b>Location:</b><br>{data['location']['address']}<br>{data['location']['city']}
        </div>
        <div class="info-card">
            📞 <b>Call us:</b><br>{data['contact']['phone']}
        </div>
        <div class="info-card">
            📧 <b>Email:</b><br>{data['contact']['email']}
        </div>
        <div class="info-card">
            📶 <b>WiFi:</b><br>Network: <code>{data['wifi']['network']}</code><br>
            Password: <code>{data['wifi']['password']}</code>
        </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.divider()
    
    # Clear Chat Button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()
    
    st.divider()
    
    # Suggestions Section
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### 💡 Try asking:")
    st.markdown("""
        - *What's your signature drink?*
        - *Do you have vegan options?*
        - *What food do you serve?*
        - *How does the loyalty program work?*
        - *Can I bring my pet?*
        - *What are your specialties?*
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Initialize API key from .env (hidden from user)
if "api_key" not in st.session_state:
    st.session_state["api_key"] = os.getenv("GROQ_API_KEY")

# ── Welcome message on first load ─────────────────────────────
if not st.session_state["messages"]:
    welcome = (
        f"👋 Welcome to **{data['cafe_name']}**!\n\n"
        "I'm your friendly cafe assistant, ready to help you discover:\n\n"
        "☕ **Our Menu** – Hot drinks, cold refreshments, and delicious food\n"
        "🕐 **Hours** – When we're brewing and serving\n"
        "📍 **Location** – How to find us and where to park\n"
        "📶 **Amenities** – WiFi, seating, and facilities\n"
        "🎁 **Rewards** – Our loyalty program benefits\n\n"
        "What would you like to know? I'm here to make your visit perfect! 😊"
    )
    st.session_state["messages"].append({"role": "assistant", "content": welcome})

# ── Render chat history ───────────────────────────────────────
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Handle user input ─────────────────────────────────────────
if prompt := st.chat_input("Ask me anything about our cafe... ☕"):
    # Check if API key is available
    if not st.session_state.get("api_key"):
        st.error("⚠️ API key not found. Please check your .env file.")
        st.stop()

    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Brewing your answer... ☕"):
            try:
                reply = chat_with_groq(
                    st.session_state["messages"],
                    context,
                    st.session_state["api_key"]
                )
                st.markdown(reply)
                st.session_state["messages"].append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"⚠️ Oops! Something went wrong: {str(e)}\n\nPlease make sure your API key is valid in the .env file.")