# 📋 Project Handoff — Feane Cafe Chatbot

Everything a new maintainer needs to run, change, deploy and debug this project.
Last updated: 2026-08-03.

---

## 1. What this is

A Streamlit web app that acts as a customer-facing assistant for Feane Cafe. Visitors can:

- **Chat** with an AI that answers only from the cafe's own data (menu, hours, location,
  WiFi, policies), with replies streamed word by word.
- **Browse the menu** in a card grid.
- **Download the menu as a styled PDF**, generated at runtime.
- **Run several conversations** — start a new one, switch between them, or clear them all.

There is no database, no user accounts and no server-side persistence. Conversations live
in Streamlit's per-session state and disappear when the browser tab closes. That is by
design — the app is stateless and can be redeployed or restarted at any time.

---

## 2. Repository map

| File | Role |
|---|---|
| [app.py](app.py) | The whole UI: styling, hero, sidebar, chat tab, menu tab, input handling |
| [menu_pdf.py](menu_pdf.py) | Builds the PDF menu with fpdf2. Independent of Streamlit — importable and testable on its own |
| [cafe_data.json](cafe_data.json) | **Single source of truth** for all cafe content |
| [logo.svg](logo.svg) | Logo, inlined into the page as base64 |
| [requirements.txt](requirements.txt) | Pinned dependencies |
| [.streamlit/config.toml](.streamlit/config.toml) | Theme, and the setting that hides the Deploy button |
| `.env` | **Local only, never committed.** Holds `GROQ_API_KEY` |
| [.env.example](.env.example) | Template to copy into `.env` |
| [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) | Template for cloud secrets |

### The one rule worth knowing

**`cafe_data.json` drives everything.** The cafe name, tagline, menu items, prices, hours,
contact details and policies flow from that one file into three places at once: the UI, the
PDF, and the AI's system prompt. Change the name there and the page title, hero, sidebar,
PDF header and the assistant's self-description all follow. You should almost never need to
hardcode cafe content anywhere else.

---

## 3. Running it locally

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

copy .env.example .env           # macOS/Linux: cp .env.example .env
# paste a free key from https://console.groq.com into .env

streamlit run app.py             # → http://localhost:8501
```

---

## 4. How the app is wired

### Request flow

1. `load_cafe_data()` reads the JSON (cached).
2. `build_context()` flattens it into plain text for the AI's system prompt.
3. The user submits via `st.chat_input`, or taps a suggestion chip which sets
   `st.session_state.pending` and reruns.
4. **Input is resolved *before* the tabs render.** This matters — the user's message is
   appended to history first, so the history loop draws it in the right order and the
   suggestion chips vanish on the same rerun. Moving this block below the tabs
   reintroduces a bug where replies appear underneath the chips.
5. `stream_reply()` yields chunks from Groq; `st.write_stream` renders them live and
   returns the finished text, which is appended to history.

### Conversation state

```python
st.session_state.chats   # list of {title, started, messages[]}
st.session_state.active  # index into that list
st.session_state.pending # a queued prompt from a suggestion chip
```

- **New Chat** appends a fresh thread and points `active` at it. Old threads survive.
- **Clear Chat History** replaces the list with a single blank thread.
- Thread titles auto-derive from the first user message (28 chars, then an ellipsis).
- Sidebar switcher buttons use stable keys (`chat_0`, `chat_1`, …) — keep them stable or
  Streamlit will lose click state when the list reorders.

### The PDF

`build_menu_pdf(data)` returns raw bytes for `st.download_button`. Two details that will
bite you if you edit it:

- **fpdf2 core fonts are latin-1 only.** Emoji and smart quotes raise on encode, so all
  text goes through `clean()` first. If you add emoji to the PDF you must embed a TTF.
- `menu_item()` and `info_panel()` measure wrapped line counts (`_line_count`, using
  `dry_run=True`) before drawing, to avoid splitting an item across a page break and to
  size the info panel exactly. Preserve that if you change the layout.

---

## 5. Deployment

Currently targeted at **Streamlit Community Cloud** (free, no credit card). Full steps are
in the [README](README.md#-deploy-for-free-no-credit-card). The short version:

1. Push to `main`.
2. [share.streamlit.io](https://share.streamlit.io) → New app → this repo → `app.py`.
3. **Advanced settings → Secrets** → `GROQ_API_KEY = "..."`.

`get_api_key()` checks `st.secrets` first and falls back to `.env`, so the identical code
runs locally and in the cloud. Pushing to `main` triggers an automatic redeploy.

---

## 6. Secrets and security

- `.env` and `.streamlit/secrets.toml` are gitignored. **Never commit a real key.**
- **Known issue:** an earlier commit (`cd582c6`, before this cleanup) committed `.env` with
  a live key and it was pushed publicly. That key has been revoked and replaced. It still
  exists in git history — if you ever need the history clean, rewrite it with
  `git filter-repo`, but rotating the key was the actual fix.
- `showErrorDetails = false` keeps Python stack traces away from visitors.
- The WiFi password is deliberately public in `cafe_data.json` — it's guest WiFi, printed
  on the menu. Don't treat that file as a place for anything sensitive.

---

## 7. Common changes

| I want to… | Do this |
|---|---|
| Change menu items or prices | Edit `cafe_data.json` → shows up in UI, PDF and AI answers |
| Rename the cafe | Change `cafe_name` in `cafe_data.json`. Only `page_title` in `app.py` is hardcoded (it must run before any data loads) |
| Change theme colours | `[theme]` in `.streamlit/config.toml` **and** the `:root` CSS vars in `app.py` |
| Change the AI's personality | The `system_prompt` string in `stream_reply()` |
| Swap the model | `MODEL` constant at the top of `app.py` |
| Restyle the PDF | Palette constants and `SECTIONS` at the top of `menu_pdf.py` |
| Edit suggestion chips | The `suggestions` list in the chat tab. Each label's leading emoji is stripped before sending — keep the `"<emoji> <text>"` shape |

---

## 8. Testing

There is no test suite. Verification so far has been done with Streamlit's own harness,
which runs the app headlessly and reports exceptions:

```python
from streamlit.testing.v1 import AppTest
import sys, os; sys.path.insert(0, os.getcwd())   # AppTest doesn't add the script dir

at = AppTest.from_file("app.py", default_timeout=90); at.run()
assert not at.exception
at.chat_input[0].set_value("What time do you close?").run()   # makes a real API call
```

Note `sys.path.insert` — without it, `AppTest` cannot import `menu_pdf` even though
`streamlit run` works fine. This is a harness quirk, not an app bug.

To check the PDF visually, render it to PNG with `pypdfium2` and look at the pages.

---

## 9. Known limitations

- **Groq free tier is rate-limited per key.** Fine for a demo or a small cafe; a burst of
  traffic will start returning 429s. There is no retry or backoff.
- **Conversations are not persisted.** Closing the tab loses them. Adding persistence means
  bringing in a database and reworking `st.session_state.chats`.
- **The open/closed badge is approximate.** `is_open_now()` parses the weekday/weekend
  hours strings and ignores the separate holiday hours. It falls back to a neutral badge if
  the string format changes, so unusual formats degrade gracefully rather than crash.
- **No conversation limit.** Threads accumulate in session state for as long as the tab
  stays open. Not a practical problem at cafe scale.
- **The AI can only answer from `cafe_data.json`.** Anything absent — allergen details,
  staff names, today's specials — gets a polite "I'm not sure".

---

## 10. If something breaks

| Symptom | Cause / fix |
|---|---|
| "No Groq API key found" | Missing `.env` locally, or the secret isn't set in the cloud app's settings |
| `401 Invalid API Key` | Key revoked or mistyped — issue a new one at [console.groq.com](https://console.groq.com) |
| `model_not_found` | Groq retired the model; update `MODEL` in `app.py` |
| Blank page / hidden error | `showErrorDetails = false` is hiding the traceback. Flip it to `true` temporarily, or read the Streamlit Cloud logs via **Manage app** |
| Deploy button reappears | `toolbarMode = "viewer"` was removed from `config.toml` |
| PDF raises `UnicodeEncodeError` | Non-latin-1 text reached fpdf2 without passing through `clean()` |
