import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="My AI Assistant", page_icon="💬")
st.title("💬 My AI Assistant")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
MODEL = "gemini-3.8-flash"  # if this ever stops working, we just change this name
SYSTEM = (
    "You are a helpful, friendly and smart AI assistant. "
    "Always reply in the same language the user writes in."
)

if "messages" not in st.session_state:
    st.session_state.messages = []


def show(msg):
    for f in msg["files"]:
        if f["mime"].startswith("image/"):
            st.image(f["data"])
        else:
            st.caption(f"📎 {f['name']}")
    if msg["text"]:
        st.markdown(msg["text"])


for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        show(m)

prompt = st.chat_input(
    "Type a message, or attach images and files...",
    accept_file="multiple",
    file_type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "csv", "md"],
)

if prompt:
    files = [
        {"name": f.name, "mime": f.type, "data": f.getvalue()} for f in prompt.files
    ]
    user_msg = {"role": "user", "text": prompt.text or "", "files": files}
    st.session_state.messages.append(user_msg)
    with st.chat_message("user"):
        show(user_msg)

    contents = []
    for m in st.session_state.messages:
        parts = [
            types.Part.from_bytes(data=f["data"], mime_type=f["mime"])
            for f in m["files"]
        ]
        if m["text"]:
            parts.append(types.Part.from_text(text=m["text"]))
        if parts:
            role = "user" if m["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=parts))

    def stream_answer():
        stream = client.models.generate_content_stream(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM,
                thinking_config=types.ThinkingConfig(thinking_level="low"),
            ),
        )
        for chunk in stream:
            if chunk.text:
                yield chunk.text

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(stream_answer())
        except Exception as e:
            answer = f"Sorry, something went wrong: {e}"
            st.error(answer)

    st.session_state.messages.append({"role": "assistant", "text": answer, "files": []})
