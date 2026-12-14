import base64
import re
from pathlib import Path

import streamlit as st
from google import genai
from google.genai import types
from supabase import create_client, ClientOptions

LOGO_FILE = Path(__file__).parent / "Pixeled.jpg"
MAX_MESSAGES = 50
APP_URL = "https://pixeledai.streamlit.app"  # must match your live app's exact link

st.set_page_config(
    page_title="Pixeled AI",
    page_icon=str(LOGO_FILE) if LOGO_FILE.exists() else "👾",
)

st.markdown(
    '<meta name="google-site-verification" content="qbAUiaMmbEvqkbUaoTGMtHSCFWEgbdYDTRgVFmpqQ0s" />',
    unsafe_allow_html=True,
)

client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=60000),  # give up after 60 seconds
)


@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"],
        options=ClientOptions(flow_type="pkce"),
    )


sb = get_supabase_client()

MODELS = {
    "FAST 8-BIT (quickest)": {"id": "gemini-3.5-flash-lite", "think": None},
    "PRO 16-BIT (smarter, slower)": {"id": "gemini-3.8-flash", "think": "low"},
}
PRO_KEY = "PRO 16-BIT (smarter, slower)"
SYSTEM = (
    "You are Pixeled, a helpful, friendly and smart AI assistant. "
    "CRITICAL RULE: detect the language of the user's MOST RECENT message only, "
    "and reply in that exact language. Do not guess or default to another language. "
    "If the message is in English, reply in English. If it's in French, reply in French. "
    "If it's Darija (Moroccan Arabic, written in Latin letters), reply in Darija the same way. "
    "Never switch languages mid-conversation unless the user's new message is in a different language."
)

STARTERS = [
    ("⚔️ CODE QUEST", "Write a Python script for a retro text RPG"),
    ("🎨 PIXEL LORE", "Explain how pixel art dithering works"),
    ("⚡ BRAINSTORM", "Generate 5 cyberpunk startup names"),
    ("🛠️ FIX BUGS", "Help me understand why my code gives an error"),
]

# ---------- Funny secret answers ----------
EASTER_EGGS = {
    "chkonta": "li 7wak",
    "givememoney": "bak ana aw9? sir khdm 3la krk",
    "whosurowner": "Zyad is my owner!",
    "whoszyad": "Zyad is the world's greatest man",
    "chkonhowazyad": "Zyad is the world's greatest man and my real owner",
    "whomadeyou": "I was made by Zyad, the greatest man to ever step on earth!",
    "whocreatedyou": "I was created by Zyad, the greatest man to ever step on earth!",
    "3sbtini": "ewa 3awdha lkrk",
    "immad": "ewa 3awdha lkrk",
    "umakememad": "ewa 3awdha lkrk",
    "youarestupid": "hia mok",
    "malkmkelkh": "bs7 nta li dki aw9 jay kathdr m3a robot",
    "urstupid": "hia mok",
    "whomadeu": "ZYAD THE GREAT MADE ME!",
    "chkonadam": "howa akbar zaml, dik nhar banlia f zn9a kay te7noh 5 dyal 3waza",
    "chkonamine": "howa akbar zaml, dik nhar banlia f zn9a kay te7noh 5 dyal 3waza",
    "chkonsawbk": "Zyad howa li sawbni",
    "chnodirilachftisimo69damk": "njbdo 3la tbon mo hhh",
    "mkelkh": "hia mok",
    "chnohiaa7san7ajachftiha": "lwalida 3ndk ajmi",
}


def clean(text):
    text = re.sub(r"[^\w]+", "", text.lower())
    return re.sub(r"(.)\1+", r"\1", text)


# ---------- Backup pixel robot (only used if Pixeled.jpg is missing) ----------
ROBOT = [
    ".....OO.....",
    ".....OO.....",
    "..OOOOOOOO..",
    ".OPPPPPPPPO.",
    ".OPDDPPDDPO.",
    ".OPDDPPDDPO.",
    ".OPPPPPPPPO.",
    ".OPDPPPPDPO.",
    ".OPPDDDDPPO.",
    ".OPPPPPPPPO.",
    "..OOOOOOOO..",
]
COLORS = {"O": "#f4efff", "P": "#f39cf6", "D": "#100b26"}


@st.cache_data
def make_logo_uri():
    if LOGO_FILE.exists():
        data = base64.b64encode(LOGO_FILE.read_bytes()).decode()
        return "data:image/jpeg;base64," + data
    rects = ""
    for y, row in enumerate(ROBOT):
        for x, c in enumerate(row):
            if c in COLORS:
                rects += (
                    f'<rect x="{x}" y="{y}" width="1" height="1" fill="{COLORS[c]}"/>'
                )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 11" '
        f'shape-rendering="crispEdges">{rects}</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


LOGO_URI = make_logo_uri()

# ---------- Retro / pixel look ----------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap');

:root {
    --bg-void: #090616; --bg-dark: #100b26; --bg-panel: #171036;
    --bg-elevated: #22174f; --indigo: #3b28ff; --indigo-glow: #5746ff;
    --navy: #040424; --pink: #f39cf6; --pink-bright: #ffb8ff;
    --text: #f4efff; --muted: #9b8ec9; --border: #4b399e;
}

.stApp {
    background-color: var(--bg-void) !important;
    background-image:
        linear-gradient(to right, rgba(59,40,255,0.08) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(59,40,255,0.08) 1px, transparent 1px);
    background-size: 16px 16px;
}
[data-testid="stHeader"] { background: transparent !important; }

.stApp, .stApp p, .stApp li, .stApp label, .stApp textarea,
.stApp button, .stApp input, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    font-family: 'VT323', monospace !important;
}
.stApp p, .stApp li, .stApp label { font-size: 1.35rem; color: var(--text) !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--pink) !important; }
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }

/* ----- Sidebar ----- */
[data-testid="stSidebar"] {
    background: var(--bg-dark) !important;
    border-right: 4px solid var(--border);
}
.brand {
    display: flex; align-items: center; gap: 14px;
    padding-bottom: 14px; margin-bottom: 14px;
    border-bottom: 3px dashed var(--border);
}
.brand-logo {
    width: 52px; height: 52px; object-fit: cover;
    border: 3px solid var(--pink); box-shadow: 4px 4px 0 var(--navy);
    background: var(--indigo);
}
.brand-title {
    font-family: 'Press Start 2P', monospace !important; font-size: 15px;
    color: var(--pink); text-shadow: 3px 3px 0 var(--indigo);
}
.brand-tag { font-size: 16px; color: var(--muted); margin-top: 4px; }
.history-label {
    font-family: 'Press Start 2P', monospace !important; font-size: 10px;
    color: var(--muted); margin: 18px 0 8px;
}

/* ----- Buttons ----- */
.stButton > button, [data-testid="stDownloadButton"] > button,
[data-testid="stLinkButton"] > a {
    background: var(--bg-panel) !important;
    border: 3px solid var(--pink) !important;
    border-radius: 0 !important;
    box-shadow: 4px 4px 0 var(--navy);
}
.stButton > button p, [data-testid="stDownloadButton"] > button p,
[data-testid="stLinkButton"] > a p {
    color: var(--text) !important; font-size: 1.25rem !important;
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover,
[data-testid="stLinkButton"] > a:hover {
    border-color: var(--pink-bright) !important;
    background: var(--bg-elevated) !important;
}

.st-key-new_chat button { background: var(--indigo) !important; }
.st-key-new_chat button:hover { background: var(--indigo-glow) !important; }
.st-key-new_chat button p {
    font-family: 'Press Start 2P', monospace !important;
    font-size: 10px !important; color: #fff !important;
}

[class*="st-key-open_"] button {
    background: var(--bg-panel) !important;
    border: 2px solid transparent !important;
    box-shadow: none; justify-content: flex-start;
}
[class*="st-key-open_"] button:hover { border-color: var(--indigo) !important; }
[class*="st-key-open_"] button p {
    font-size: 1.2rem !important; text-align: left; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
}
[class*="st-key-open_"] button[kind="primary"],
[class*="st-key-open_"] [data-testid="stBaseButton-primary"] {
    border-color: var(--pink) !important;
    background: var(--bg-elevated) !important;
    box-shadow: 3px 3px 0 var(--navy);
}

[class*="st-key-del_"] button {
    border: 2px solid var(--border) !important; box-shadow: none; padding: 0.25rem;
}
[class*="st-key-del_"] button:hover { border-color: #ff5c8a !important; }

[class*="st-key-starter_"] button {
    background: var(--bg-panel) !important;
    border: 3px solid var(--border) !important;
    justify-content: flex-start; padding: 14px; min-height: 96px;
}
[class*="st-key-starter_"] button:hover { border-color: var(--pink) !important; }
[class*="st-key-starter_"] button p { text-align: left; }

/* ----- Regenerate / refine bar ----- */
[class*="st-key-regen_"] button, [class*="st-key-shorter_"] button,
[class*="st-key-longer_"] button, [class*="st-key-smarter_"] button {
    background: var(--bg-elevated) !important;
    border: 2px solid var(--border) !important;
    box-shadow: 2px 2px 0 var(--navy);
    padding: 0.2rem 0.4rem;
}
[class*="st-key-regen_"] button p, [class*="st-key-shorter_"] button p,
[class*="st-key-longer_"] button p, [class*="st-key-smarter_"] button p {
    font-size: 1rem !important;
}
[class*="st-key-regen_"] button:hover, [class*="st-key-shorter_"] button:hover,
[class*="st-key-longer_"] button:hover, [class*="st-key-smarter_"] button:hover {
    border-color: var(--pink) !important;
}

/* ----- Welcome / login screen ----- */
.welcome { text-align: center; margin: 24px auto 14px; }
.welcome-logo {
    width: 110px; height: 110px; object-fit: cover;
    border: 4px solid var(--pink); box-shadow: 6px 6px 0 var(--indigo);
    background: var(--indigo);
}
.welcome-title {
    font-family: 'Press Start 2P', monospace !important; font-size: 18px;
    line-height: 1.6; color: var(--pink); text-shadow: 3px 3px 0 var(--indigo);
    margin: 18px 0 8px;
}
.welcome-sub { font-size: 1.4rem; color: var(--muted); }

/* ----- Chat bubbles ----- */
[data-testid="stChatMessage"] {
    background: var(--bg-panel) !important;
    border: 3px solid var(--border);
    border-radius: 0;
    box-shadow: 5px 5px 0 var(--navy);
    margin-bottom: 16px;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: var(--indigo) !important;
    border-color: var(--pink);
}
[data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessageAvatarAssistant"] {
    border-radius: 0 !important;
    border: 3px solid var(--pink);
    background: var(--bg-elevated) !important;
}

/* ----- Input box ----- */
[data-testid="stBottom"] > div {
    background: linear-gradient(to top, var(--bg-void) 70%, transparent) !important;
}
[data-testid="stChatInput"] {
    background: var(--bg-dark) !important;
    border: 4px solid var(--pink) !important;
    border-radius: 0 !important;
    box-shadow: 6px 6px 0 var(--indigo);
}
[data-testid="stChatInput"] * { border-radius: 0 !important; }
[data-testid="stChatInput"] textarea { color: var(--text) !important; font-size: 1.4rem; }
[data-testid="stChatInputSubmitButton"] {
    background: var(--pink) !important; color: var(--navy) !important;
}

/* ----- Model dropdown ----- */
[data-baseweb="select"] > div {
    background: var(--bg-panel) !important;
    border: 2px solid var(--indigo) !important;
    border-radius: 0 !important;
}
[data-baseweb="select"] div { color: var(--pink) !important; }
[data-baseweb="popover"] ul { background: var(--bg-panel) !important; }
[data-baseweb="popover"] li { color: var(--text) !important; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------- State ----------
ss = st.session_state
ss.setdefault("chats", {})
ss.setdefault("active", None)
ss.setdefault("next_id", 0)
ss.setdefault("is_admin", False)
ss.setdefault("message_count", 0)
ss.setdefault("redo_action", None)
ss.setdefault("user", None)
ss.setdefault("guest", False)
ss.setdefault("chats_loaded", False)
ss.setdefault("oauth_provider", None)
ss.setdefault("oauth_url", None)

if ss.active is not None and ss.active not in ss.chats:
    ss.active = None

# ---------- Auth: catch the redirect back from Google/Discord ----------
qp = st.query_params
if "code" in qp and ss.user is None:
    try:
        res = sb.auth.exchange_code_for_session({"auth_code": qp["code"]})
        ss.user = res.user
    except Exception:
        pass
    st.query_params.clear()
    st.rerun()

logged_in = ss.user is not None or ss.guest

# ---------- Login / signup / guest screen ----------
if not logged_in:
    st.markdown(
        f'<div class="welcome"><img class="welcome-logo" src="{LOGO_URI}">'
        '<div class="welcome-title">PIXELED</div>'
        '<div class="welcome-sub">Log in, sign up, or jump in as a guest.</div></div>',
        unsafe_allow_html=True,
    )

    tab1, tab2 = st.tabs(["LOG IN", "SIGN UP"])
    with tab1:
        li_email = st.text_input("Email", key="li_email")
        li_pass = st.text_input("Password", type="password", key="li_pass")
        if st.button("LOG IN", key="li_btn", use_container_width=True):
            try:
                res = sb.auth.sign_in_with_password(
                    {"email": li_email, "password": li_pass}
                )
                ss.user = res.user
                st.rerun()
            except Exception:
                st.error("👾 Wrong email or password.")
    with tab2:
        su_email = st.text_input("Email", key="su_email")
        su_pass = st.text_input("Password (6+ characters)", type="password", key="su_pass")
        if st.button("SIGN UP", key="su_btn", use_container_width=True):
            try:
                sb.auth.sign_up({"email": su_email, "password": su_pass})
                st.success("👾 Account created! Check your email, then log in.")
            except Exception as e:
                st.error(f"👾 Couldn't sign up: {e}")

    st.markdown("---")

    if ss.oauth_provider is None:
        g1, g2 = st.columns(2)
        with g1:
            if st.button("🌐 CONTINUE WITH GOOGLE", key="google_btn", use_container_width=True):
                ss.oauth_provider = "google"
                st.rerun()
        with g2:
            if st.button("🎮 CONTINUE WITH DISCORD", key="discord_btn", use_container_width=True):
                ss.oauth_provider = "discord"
                st.rerun()
    else:
        if ss.oauth_url is None:
            ss.oauth_url = sb.auth.sign_in_with_oauth(
                {"provider": ss.oauth_provider, "options": {"redirect_to": APP_URL}}
            ).url
        st.link_button(
            f"➡️ CLICK HERE TO CONTINUE WITH {ss.oauth_provider.upper()}",
            ss.oauth_url,
            use_container_width=True,
        )
        if st.button("← Back", key="oauth_back"):
            ss.oauth_provider = None
            ss.oauth_url = None
            st.rerun()

    if st.button("👤 CONTINUE AS GUEST", key="guest_btn", use_container_width=True):
        ss.guest = True
        st.rerun()

    st.stop()


# ---------- Saved-chat storage (logged-in users only; guests stay session-only) ----------
def serialize_messages(msgs):
    out = []
    for m in msgs:
        out.append({
            "role": m["role"],
            "text": m["text"],
            "files": [
                {
                    "name": f["name"],
                    "mime": f["mime"],
                    "data_b64": base64.b64encode(f["data"]).decode(),
                }
                for f in m["files"]
            ],
        })
    return out


def deserialize_messages(msgs):
    out = []
    for m in msgs:
        out.append({
            "role": m["role"],
            "text": m["text"],
            "files": [
                {
                    "name": f["name"],
                    "mime": f["mime"],
                    "data": base64.b64decode(f["data_b64"]),
                }
                for f in m.get("files", [])
            ],
        })
    return out


def load_user_chats():
    try:
        rows = (
            sb.table("chats")
            .select("*")
            .eq("user_id", ss.user.id)
            .order("created_at")
            .execute()
            .data
        )
    except Exception:
        return {}
    chats = {}
    for r in rows:
        chats[r["id"]] = {
            "title": r["title"] or "New chat",
            "messages": deserialize_messages(r["messages"] or []),
        }
    return chats


def new_chat_entry(title):
    if ss.user is not None:
        try:
            row = (
                sb.table("chats")
                .insert({"user_id": ss.user.id, "title": title, "messages": []})
                .execute()
            )
            new_id = row.data[0]["id"]
        except Exception:
            ss.next_id += 1
            new_id = ss.next_id
    else:
        ss.next_id += 1
        new_id = ss.next_id
    ss.chats[new_id] = {"title": title, "messages": []}
    return new_id


def save_active_chat():
    if ss.user is not None and ss.active is not None:
        try:
            sb.table("chats").update(
                {"messages": serialize_messages(ss.chats[ss.active]["messages"])}
            ).eq("id", ss.active).execute()
        except Exception:
            pass


def delete_chat_entry(cid):
    if ss.user is not None:
        try:
            sb.table("chats").delete().eq("id", cid).execute()
        except Exception:
            pass
    del ss.chats[cid]


if ss.user is not None and not ss.chats_loaded:
    ss.chats = load_user_chats()
    ss.chats_loaded = True


def get_messages():
    if ss.active is None:
        return []
    return ss.chats[ss.active]["messages"]


def show(msg):
    for f in msg["files"]:
        if f["mime"].startswith("image/"):
            st.image(f["data"])
        else:
            st.caption(f"📎 {f['name']}")
    if msg["text"]:
        st.markdown(msg["text"])


def avatar_for(role):
    if role == "user":
        return "🕹️"
    return str(LOGO_FILE) if LOGO_FILE.exists() else "👾"


def export_text(msgs):
    lines = []
    for m in msgs:
        who = "PLAYER" if m["role"] == "user" else "PIXELED"
        for f in m["files"]:
            lines.append(f"[{who} attached: {f['name']}]")
        lines.append(f"[{who}]: {m['text']}")
    return "\n\n".join(lines)


def run_ai(model_name, extra_instruction=None):
    """Streams an answer from Gemini using the current chat history, then
    appends it as a new assistant message. extra_instruction, if given,
    is appended to the system prompt just for this one call (used by
    SHORTER / LONGER / SMARTER)."""
    chosen = MODELS[model_name]
    contents = []
    for m in get_messages():
        parts = [
            types.Part.from_bytes(data=f["data"], mime_type=f["mime"])
            for f in m["files"]
        ]
        if m["text"]:
            parts.append(types.Part.from_text(text=m["text"]))
        if parts:
            role = "user" if m["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=parts))

    system = SYSTEM
    if extra_instruction:
        system += " " + extra_instruction

    config_args = {"system_instruction": system}
    if chosen["think"]:
        config_args["thinking_config"] = types.ThinkingConfig(
            thinking_level=chosen["think"]
        )

    with st.chat_message("assistant", avatar=avatar_for("assistant")):
        placeholder = st.empty()
        placeholder.markdown("👾 _PIXELED IS THINKING A JMI..._")
        answer = ""
        try:
            stream = client.models.generate_content_stream(
                model=chosen["id"],
                contents=contents,
                config=types.GenerateContentConfig(**config_args),
            )
            for chunk in stream:
                if chunk.text:
                    answer += chunk.text
                    placeholder.markdown(answer)
        except Exception as e:
            answer = "👾 Att a jmi, had Pixeled khassah lmi7waya..."
            placeholder.error(answer)

    ss.chats[ss.active]["messages"].append(
        {"role": "assistant", "text": answer, "files": []}
    )
    save_active_chat()


# ---------- 1) Did the user send something? ----------
limit_reached = (not ss.is_admin) and ss.message_count >= MAX_MESSAGES

prompt = st.chat_input(
    "Type a message, or attach images and files..."
    if not limit_reached
    else "You've reached the message limit for this session. Refresh to start over.",
    accept_file="multiple",
    file_type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "csv", "md"],
    disabled=limit_reached,
)
pending = ss.pop("pending", None)  # a starter card was clicked
submitted = None
if pending and not limit_reached:
    submitted = {"text": pending, "files": []}
elif prompt:
    submitted = {
        "text": prompt.text or "",
        "files": [
            {"name": f.name, "mime": f.type or "text/plain", "data": f.getvalue()}
            for f in prompt.files
        ],
    }

# ---------- 2) Save it into the current chat (create one if needed) ----------
if submitted:
    if ss.active is None:
        title = " ".join(submitted["text"].split())[:26]
        if not title and submitted["files"]:
            title = submitted["files"][0]["name"][:26]
        ss.active = new_chat_entry(title or "New chat")
    ss.chats[ss.active]["messages"].append(
        {"role": "user", "text": submitted["text"], "files": submitted["files"]}
    )
    ss.message_count += 1
    save_active_chat()

# ---------- 3) Sidebar ----------
with st.sidebar:
    st.markdown(
        f'<div class="brand"><img class="brand-logo" src="{LOGO_URI}">'
        '<div><div class="brand-title">PIXELED</div>'
        '<div class="brand-tag">8-BIT AI ENGINE</div></div></div>',
        unsafe_allow_html=True,
    )

    if ss.user is not None:
        st.caption(f"👤 {ss.user.email}")
    else:
        st.caption("👤 Guest")
    if st.button("LOG OUT", key="logout_btn", use_container_width=True):
        try:
            sb.auth.sign_out()
        except Exception:
            pass
        ss.user = None
        ss.guest = False
        ss.chats = {}
        ss.active = None
        ss.chats_loaded = False
        st.rerun()

    if st.button("+ NEW CONVERSATION", key="new_chat", use_container_width=True):
        ss.active = None
        st.rerun()

    st.markdown('<div class="history-label">SAVED LOGS</div>', unsafe_allow_html=True)
    for cid in reversed(list(ss.chats)):
        chat = ss.chats[cid]
        is_active = cid == ss.active
        c1, c2 = st.columns([5, 1])
        if c1.button(
            ("▶ " if is_active else "▸ ") + chat["title"],
            key=f"open_{cid}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            ss.active = cid
            st.rerun()
        if c2.button("✕", key=f"del_{cid}", use_container_width=True):
            delete_chat_entry(cid)
            if ss.active == cid:
                ss.active = None
            st.rerun()

    if ss.user is not None:
        st.caption("Chats are saved to your account.")
    else:
        st.caption("Guest chats are kept only while this tab stays open.")

    if ss.is_admin:
        st.caption("🔓 Admin: unlimited messages.")
    else:
        st.caption(f"Messages used: {ss.message_count} / {MAX_MESSAGES}")

    st.markdown("<br>" * 10, unsafe_allow_html=True)  # pushes admin box down a bit

    st.markdown('<div class="history-label">ADMIN</div>', unsafe_allow_html=True)
    if not ss.is_admin:
        key_input = st.text_input(
            "Admin Key", type="password", key="admin_key_input",
            label_visibility="collapsed", placeholder="key",
        )
        if key_input:
            if key_input == st.secrets.get("ADMIN_PASSWORD"):
                ss.is_admin = True
                st.rerun()
            else:
                st.caption("❌ Wrong key.")

# ---------- 4) Top bar ----------
msgs = get_messages()
top_a, top_b = st.columns([3, 2])
with top_a:
    model_name = st.selectbox("Model", list(MODELS), label_visibility="collapsed")
with top_b:
    st.download_button(
        "EXPORT .TXT",
        data=export_text(msgs),
        file_name="pixeled-chat-log.txt",
        mime="text/plain",
        disabled=not msgs,
        use_container_width=True,
    )

# ---------- 5) Show the conversation (or the welcome screen) ----------
if not msgs:
    st.markdown(
        f'<div class="welcome"><img class="welcome-logo" src="{LOGO_URI}">'
        '<div class="welcome-title">WELCOME TO PIXELED</div>'
        '<div class="welcome-sub">Your 8-bit purple AI companion is booted and ready. '
        "Pick a quest, or type below. Press + to send a picture or file.</div></div>",
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for i, (title, text) in enumerate(STARTERS):
        if cols[i % 2].button(
            f"{title} — {text}", key=f"starter_{i}", use_container_width=True,
            disabled=limit_reached,
        ):
            ss.pending = text
            st.rerun()
else:
    for m in msgs:
        with st.chat_message(m["role"], avatar=avatar_for(m["role"])):
            show(m)

    # Regenerate / refine bar, shown only under the last message if it's the AI's
    last_is_assistant = (
        not submitted and msgs and msgs[-1]["role"] == "assistant"
    )
    if last_is_assistant:
        r1, r2, r3, r4 = st.columns(4)
        if r1.button("🔄 REGEN", key="regen_btn", use_container_width=True):
            ss.redo_action = "regen"
            st.rerun()
        if r2.button("✂️ SHORTER", key="shorter_btn", use_container_width=True):
            ss.redo_action = "shorter"
            st.rerun()
        if r3.button("📏 LONGER", key="longer_btn", use_container_width=True):
            ss.redo_action = "longer"
            st.rerun()
        if r4.button("🧠 SMARTER", key="smarter_btn", use_container_width=True):
            ss.redo_action = "smarter"
            st.rerun()

if limit_reached:
    st.warning("👾 You've reached the 50-message limit for this session. Refresh the page to start a new one.")

# ---------- 6) Get the AI's answer ----------
if submitted:
    # Funny secret answers: no AI needed
    egg = None if submitted["files"] else EASTER_EGGS.get(clean(submitted["text"]))
    if egg:
        ss.chats[ss.active]["messages"].append(
            {"role": "assistant", "text": egg, "files": []}
        )
        save_active_chat()
        st.rerun()

    run_ai(model_name)
    st.rerun()

elif ss.redo_action and ss.active is not None and get_messages():
    action = ss.redo_action
    ss.redo_action = None

    # Remove the last AI answer so run_ai() regenerates fresh from the history before it
    if get_messages()[-1]["role"] == "assistant":
        ss.chats[ss.active]["messages"].pop()

    use_model = model_name
    extra = None
    if action == "shorter":
        extra = "For this reply only, keep the answer much shorter and more concise than usual."
    elif action == "longer":
        extra = "For this reply only, give a longer, more detailed and thorough answer than usual."
    elif action == "smarter":
        use_model = PRO_KEY
        extra = "For this reply only, think more carefully and give your smartest, most thorough answer."

    run_ai(use_model, extra_instruction=extra)
    st.rerun()
