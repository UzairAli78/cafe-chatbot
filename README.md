# ☕ Feane Cafe — AI Chatbot Assistant

An AI-powered cafe assistant built with Streamlit and Groq's Llama 3.3 70B. Customers can
chat about the menu, hours, location and amenities — or browse the menu themselves and
download it as a styled PDF.

> 📋 **Taking over this project?** Read [HANDOFF.md](HANDOFF.md) — it covers the
> architecture, how state flows, deployment, secrets, common changes, known limitations
> and a troubleshooting table.

## ✨ Features

- **Streaming chat** — replies appear word by word, powered by Llama 3.3 70B on Groq
- **Browsable menu tab** — every item as a hover-lift card with price pills
- **Downloadable PDF menu** — a typeset, print-ready menu generated on the fly ([menu_pdf.py](menu_pdf.py))
- **Multiple conversations** — **New Chat** starts a fresh thread while keeping the old
  one; **Clear Chat History** wipes them all. Switch between threads from the sidebar
- **One-tap suggestion chips** to start the conversation
- **Live open/closed badge** derived from today's opening hours
- **Clean visitor UI** — Streamlit's Deploy button, dev menu and footer are hidden

## 🚀 Run locally

```bash
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

copy .env.example .env         # macOS/Linux: cp .env.example .env
# paste your free key from https://console.groq.com into .env

streamlit run app.py
```

Opens at `http://localhost:8501`.

## 🌍 Deploy for free (no credit card)

### Streamlit Community Cloud — recommended

Free, unlimited public apps, sign in with GitHub, **no credit card ever**. It runs
Streamlit natively, so this repo needs no extra config.

1. Push this repo to GitHub (make sure `.env` is **not** committed — it's gitignored).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. **New app** → pick this repo, branch `main`, main file `app.py`.
4. Open **Advanced settings → Secrets** and paste:
   ```toml
   GROQ_API_KEY = "your_real_key_here"
   ```
5. **Deploy.** You get a public `https://<your-app>.streamlit.app` URL — paste it at the
   top of this README once it's live.

Every later push to `main` redeploys the app automatically.

The app reads `st.secrets` first and falls back to `.env`, so the same code works in both
places with no changes.

### Hugging Face Spaces — alternative

Also free with no credit card. Create a Space → SDK **Streamlit** → push this repo →
add `GROQ_API_KEY` under **Settings → Variables and secrets**.

> Note: Groq's free API tier is rate-limited per key. Fine for a demo or a small cafe,
> but not for heavy traffic.

## 📁 Project structure

```
cafe-chatbot/
├── app.py                        # Streamlit UI, chat and menu tabs
├── menu_pdf.py                   # Builds the styled PDF menu with fpdf2
├── cafe_data.json                # All cafe content — the single source of truth
├── logo.svg                      # Cafe logo
├── requirements.txt              # Pinned dependencies
├── HANDOFF.md                    # Maintainer handoff: architecture, gotchas, runbook
├── .env.example                  # Template for local secrets
├── .gitignore
└── .streamlit/
    ├── config.toml               # Theme + hides the Deploy button
    └── secrets.toml.example      # Template for cloud secrets
```

## 🎨 Customization

**Cafe content** — edit [cafe_data.json](cafe_data.json). The name, tagline, menu, hours,
contact details and policies all flow from there into the UI, the PDF and the AI's context.
Changing `cafe_name` renames the app everywhere.

**Theme colours** — edit `[theme]` in [.streamlit/config.toml](.streamlit/config.toml) and
the `:root` CSS variables at the top of [app.py](app.py).

**PDF layout** — the palette and section order live at the top of
[menu_pdf.py](menu_pdf.py).

## 🔒 Security notes

- `.env` and `.streamlit/secrets.toml` are gitignored. Never commit a real key.
- If a key is ever pushed, revoke it at [console.groq.com](https://console.groq.com) and
  issue a new one — rotating is the only real fix, since git keeps history.
- `showErrorDetails = false` in config.toml keeps stack traces away from visitors.

## 🔧 Technical details

| | |
|---|---|
| Model | `llama-3.3-70b-versatile` via Groq |
| Streaming | `stream=True` rendered with `st.write_stream` |
| Max tokens | 512 |
| Temperature | 0.7 |
| PDF engine | fpdf2 (pure Python, no system dependencies) |

The assistant answers only from `cafe_data.json`, which is injected into the system
prompt, and politely declines anything outside it.

## 🐛 Troubleshooting

**"No Groq API key found"** — check `.env` exists with `GROQ_API_KEY=...` locally, or that
the secret is set in your deployment settings.

**401 Invalid API Key** — the key was revoked or mistyped; generate a fresh one at
[console.groq.com](https://console.groq.com).

**Model not found** — Groq retires models occasionally; update `MODEL` at the top of
[app.py](app.py).

---

Made with ☕ for Feane Cafe.
