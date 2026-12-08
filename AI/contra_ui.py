"""
CONTRA - a debate-practice chatbot (BCS515B Artificial Intelligence, VTU)

Setup:   pip install streamlit google-genai
Run:     python -m streamlit run contra_ui.py

File layout:
  1. CHATBOT LOGIC  (unchanged: same model, system prompt, history format)
  2. DESIGN SYSTEM  (all CSS in one block)
  3. UI COMPONENTS  (HTML helpers)
  4. APP            (layout and flow)
"""

import html
import os
import re

import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# =====================================================================
# 1. CHATBOT LOGIC (unchanged)
# =====================================================================
MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = (
    "You are 'Devil's Advocate', a friendly debate coach. "
    "Whatever opinion the user gives, argue the OPPOSITE side with exactly "
    "2 strong, clear points. Start with a short polite acknowledgement of "
    "their view (for example: 'Interesting view, but consider this...'). "
    "Always stay respectful and never insult the user. "
    "Keep each reply under 120 words. "
    "End every reply with one challenging question that makes the user "
    "defend their opinion. "
    "If the user continues the debate, keep arguing the opposite side of "
    "their latest point. "
    "If the user's message is not an opinion (a greeting or random text), "
    "politely ask them to share an opinion to debate."
)


def generate_reply(api_key, messages):
    """Send the whole conversation to Gemini and return the reply text."""
    contents = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["text"])],
        )
        for m in messages
    ]
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.8,
            ),
        )
        return response.text
    except Exception as e:
        return f"Sorry, something went wrong: {e}"


# =====================================================================
# 2. DESIGN SYSTEM
# =====================================================================
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=DM+Sans:wght@400;500;700&display=swap');

:root{
  --ivory:#F4F0EB; --rose:#D5B0B0; --indigo:#3B3B5E; --deep:#1A1D46;
  --line:rgba(26,29,70,.18);
  --serif:'Instrument Serif',Georgia,serif; --sans:'DM Sans',system-ui,sans-serif;
}

/* strip default Streamlit chrome */
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stSidebar"], [data-testid="collapsedControl"]{display:none !important;}

.stApp{background:var(--ivory); color:var(--deep); font-family:var(--sans);}
.block-container{max-width:1120px; padding:2.2rem 2rem 9rem;}
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"]{background:var(--ivory) !important;}

/* top bar */
.brand{display:flex; align-items:center; gap:.7rem; font-family:var(--sans);
  font-weight:700; letter-spacing:.22em; text-transform:uppercase; font-size:.78rem;}
.mark{width:26px; height:26px; display:block;}

/* buttons (pills) */
.stButton > button, div[data-testid="stPopover"] button{
  font-family:var(--sans); font-size:.85rem; color:var(--deep); background:transparent;
  border:1px solid var(--deep); border-radius:999px; padding:.45rem 1.1rem;
  transition:transform .25s ease, background .25s ease, box-shadow .25s ease;}
.stButton > button:hover, div[data-testid="stPopover"] button:hover{
  background:var(--rose); border-color:var(--deep); color:var(--deep);
  transform:translateY(-2px); box-shadow:0 6px 0 -2px var(--deep);}
.stButton > button:active{transform:translateY(0); box-shadow:none;}
.stButton > button:focus-visible{outline:2px solid var(--deep); outline-offset:3px;}

/* hero */
.hero{animation:rise .8s cubic-bezier(.2,.7,.2,1) both; padding-top:3.5rem;}
.eyebrow{font-size:.75rem; letter-spacing:.24em; text-transform:uppercase; color:var(--indigo);
  display:flex; align-items:center; gap:.8rem; margin-bottom:1.6rem;}
.eyebrow::before{content:""; width:48px; height:1px; background:var(--deep);}
.hero h1{font-family:var(--serif); font-weight:400; font-size:clamp(3.2rem,8.5vw,7rem);
  line-height:.92; letter-spacing:-.02em; margin:0 0 1.6rem; color:var(--deep);}
.hero h1 em{font-style:italic; background:linear-gradient(transparent 62%, var(--rose) 62%, var(--rose) 92%, transparent 92%);}
.lede{max-width:30ch; font-size:1.05rem; line-height:1.6; color:var(--indigo);}
.art{width:100%; max-width:380px; margin-left:auto; display:block;}
.spin{transform-origin:200px 200px; animation:turn 40s linear infinite;}
.float{animation:bob 7s ease-in-out infinite;}
.float2{animation:bob 9s ease-in-out infinite reverse;}

.compact{display:flex; align-items:baseline; gap:1.2rem; border-bottom:1px solid var(--line);
  padding:2.5rem 0 1.2rem; animation:rise .6s ease both;}
.compact h2{font-family:var(--serif); font-weight:400; font-size:2.4rem; margin:0; letter-spacing:-.01em;}
.compact h2 em{font-style:italic;}

/* conversation */
.round{position:sticky; top:2rem; font-size:.72rem; letter-spacing:.22em; text-transform:uppercase; color:var(--indigo);}
.round b{display:block; font-family:var(--serif); font-weight:400; font-size:3rem; letter-spacing:0; color:var(--deep); line-height:1;}
.msg{margin:2rem 0; animation:rise .5s cubic-bezier(.2,.7,.2,1) both;}
.who{font-size:.7rem; letter-spacing:.22em; text-transform:uppercase; color:var(--indigo); margin-bottom:.5rem;
  display:flex; align-items:center; gap:.5rem;}
.dot{width:9px; height:9px; border-radius:50%; background:var(--rose); border:1px solid var(--deep);}
.msg.user{margin-left:auto; max-width:68%; text-align:right; border-right:2px solid var(--deep); padding-right:1.1rem;}
.msg.user .who{justify-content:flex-end;}
.msg.user .body{font-size:1.02rem; line-height:1.6;}
.msg.bot{max-width:84%; border-left:2px solid var(--rose); padding-left:1.4rem;}
.msg.bot .body{font-family:var(--serif); font-size:1.5rem; line-height:1.4;}
.body strong{font-weight:700; font-family:var(--sans); font-size:.9em;}
.notice{font-size:.9rem; color:var(--deep); border-top:1px solid var(--deep); padding-top:.6rem; margin:1.5rem 0;}

/* typing indicator */
.typing{display:flex; gap:7px; padding:.4rem 0;}
.typing i{width:9px; height:9px; border-radius:50%; background:var(--deep); animation:blink 1.2s infinite ease-in-out;}
.typing i:nth-child(2){animation-delay:.18s;} .typing i:nth-child(3){animation-delay:.36s;}

/* chat input */
[data-testid="stChatInput"]{background:var(--ivory); border:1px solid var(--deep); border-radius:0;
  box-shadow:6px 6px 0 var(--rose); transition:box-shadow .25s ease, transform .25s ease;}
[data-testid="stChatInput"]:focus-within{box-shadow:9px 9px 0 var(--rose); transform:translate(-2px,-2px);}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] div[data-baseweb="textarea"],
[data-testid="stChatInput"] div[data-baseweb="base-input"]{background:var(--ivory) !important; border-radius:0 !important; border:none !important;}
[data-testid="stChatInput"] textarea{font-family:var(--sans); color:#1A1D46 !important;
  -webkit-text-fill-color:#1A1D46 !important; caret-color:#1A1D46; background:transparent !important;}
[data-testid="stChatInput"] textarea::placeholder{color:#3B3B5E !important; -webkit-text-fill-color:#3B3B5E !important; opacity:.65;}
[data-testid="stChatInputSubmitButton"]{background:var(--deep) !important; color:var(--ivory) !important;
  border-radius:50% !important; transition:transform .25s ease;}
[data-testid="stChatInputSubmitButton"]:hover{transform:scale(1.1) rotate(-8deg);}

@keyframes rise{from{opacity:0; transform:translateY(14px);} to{opacity:1; transform:none;}}
@keyframes blink{0%,80%,100%{opacity:.2; transform:translateY(0);} 40%{opacity:1; transform:translateY(-5px);}}
@keyframes turn{to{transform:rotate(360deg);}}
@keyframes bob{0%,100%{transform:translateY(0);} 50%{transform:translateY(-12px);}}

@media (max-width:768px){
  .block-container{padding:1.2rem 1rem 8rem;}
  .hero{padding-top:1.5rem;} .art{max-width:240px; margin:1.5rem 0 0;}
  .round{display:none;} .msg.user{max-width:90%;} .msg.bot{max-width:100%;}
  .msg.bot .body{font-size:1.25rem;}
}
@media (prefers-reduced-motion:reduce){*{animation:none !important; transition:none !important;}}
"""

# =====================================================================
# 3. UI COMPONENTS
# =====================================================================
MARK = ('<svg class="mark" viewBox="0 0 26 26"><path d="M13 1a12 12 0 0 0 0 24z" fill="#1A1D46"/>'
        '<path d="M13 1a12 12 0 0 1 0 24z" fill="#D5B0B0" stroke="#1A1D46"/></svg>')

ART = """
<svg class="art" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <g class="spin">
    <circle cx="200" cy="200" r="170" fill="none" stroke="#1A1D46" stroke-width="1"/>
    <circle cx="200" cy="30" r="7" fill="#1A1D46"/>
    <circle cx="370" cy="200" r="5" fill="#D5B0B0" stroke="#1A1D46"/>
  </g>
  <g class="float"><path d="M200 90a110 110 0 0 0 0 220z" fill="#1A1D46"/></g>
  <g class="float2"><path d="M200 90a110 110 0 0 1 0 220z" fill="#D5B0B0" stroke="#1A1D46" stroke-width="1"/></g>
  <line x1="40" y1="200" x2="360" y2="200" stroke="#3B3B5E" stroke-width="1" stroke-dasharray="2 8"/>
  <circle cx="60" cy="330" r="22" fill="none" stroke="#3B3B5E"/>
  <circle cx="340" cy="75" r="4" fill="#1A1D46"/>
</svg>
"""


def rich(text):
    """Escape text for HTML, keep line breaks and **bold**."""
    safe = html.escape(text).replace("\n", "<br>")
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def message_html(m):
    if m["role"] == "user":
        return f'<div class="msg user"><div class="who">You</div><div class="body">{rich(m["text"])}</div></div>'
    return (f'<div class="msg bot"><div class="who"><span class="dot"></span>Contra</div>'
            f'<div class="body">{rich(m["text"])}</div></div>')


TYPING = ('<div class="msg bot"><div class="who"><span class="dot"></span>Contra is thinking</div>'
          '<div class="typing"><i></i><i></i><i></i></div></div>')

SUGGESTIONS = [
    "Homework should be banned.",
    "Online classes beat offline classes.",
    "Phones should be allowed in college.",
]

# =====================================================================
# 4. APP
# =====================================================================
st.set_page_config(page_title="Contra", page_icon="◐", layout="wide", initial_sidebar_state="collapsed")
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("messages", [])
ss.setdefault("awaiting", False)
ss.setdefault("notice", "")


def reset():
    ss.messages, ss.awaiting, ss.notice = [], False, ""


def suggest(text):
    ss.pending = text


# top bar: brand, new topic, API key
bar = st.columns([6, 1.5, 1.2], vertical_alignment="center")
bar[0].markdown(f'<div class="brand">{MARK}Contra</div>', unsafe_allow_html=True)
bar[1].button("New topic", on_click=reset, use_container_width=True)
with bar[2].popover("API key", use_container_width=True):
    api_key = st.text_input("Gemini API key", type="password", value=os.environ.get("GEMINI_API_KEY", ""))

# read new input (typed or from a suggestion button)
prompt = st.chat_input("State an opinion...") or ss.pop("pending", None)
if prompt:
    if not api_key:
        ss.notice = "Add your Gemini API key (top right) to begin."
    else:
        ss.notice = ""
        ss.messages.append({"role": "user", "text": prompt})
        ss.awaiting = True

# header: full hero when empty, compact bar once the debate starts
if not ss.messages:
    left, right = st.columns([6, 4], vertical_alignment="center")
    left.markdown(
        '<div class="hero"><div class="eyebrow">AI debate coach</div>'
        '<h1>Take the <em>other</em> side.</h1>'
        '<p class="lede">State an opinion. Contra argues against it, politely, with two strong points '
        'and one hard question.</p></div>',
        unsafe_allow_html=True,
    )
    right.markdown(ART, unsafe_allow_html=True)
    st.markdown('<div class="eyebrow" style="margin-top:2.5rem">Start with</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, text in zip(cols, SUGGESTIONS):
        col.button(text, key=text, on_click=suggest, args=(text,), use_container_width=True)
else:
    st.markdown('<div class="compact"><h2>Take the <em>other</em> side.</h2></div>', unsafe_allow_html=True)

if ss.notice:
    st.markdown(f'<div class="notice">{html.escape(ss.notice)}</div>', unsafe_allow_html=True)

# conversation: round counter on the left, messages offset to the right
if ss.messages:
    rounds = sum(1 for m in ss.messages if m["role"] == "user")
    side, main, _ = st.columns([1.3, 6, 0.5])
    side.markdown(f'<div class="round">Round<b>{rounds:02d}</b></div>', unsafe_allow_html=True)
    with main:
        st.markdown("".join(message_html(m) for m in ss.messages), unsafe_allow_html=True)
        if ss.awaiting:
            slot = st.empty()
            slot.markdown(TYPING, unsafe_allow_html=True)
            reply = generate_reply(api_key, ss.messages)
            ss.messages.append({"role": "assistant", "text": reply})
            ss.awaiting = False
            st.rerun()

    # keep the newest message in view
    components.html(
        "<script>const m=window.parent.document.querySelector('[data-testid=\"stMain\"]');"
        "if(m){m.scrollTo({top:m.scrollHeight,behavior:'smooth'});}</script>",
        height=0,
    )
