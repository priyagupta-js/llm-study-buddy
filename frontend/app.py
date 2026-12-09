import os
import streamlit as st
import requests

from pathlib import Path
from dotenv import load_dotenv

# Get the directory containing app.py
BASE_DIR = Path(__file__).resolve().parent

# Load frontend environment variables
load_dotenv(BASE_DIR / ".env")

# Read backend URL
BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

# Validate configuration
if not BACKEND_URL.startswith(("http://", "https://")):
    st.error("Invalid BACKEND_URL configuration.")
    st.stop()
    
st.set_page_config(
    page_title="LLM Study Buddy",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 LLM Study Buddy")

st.caption(
    "Learn AI, LLMs, Python and software engineering "
    "with your AI tutor."
)

# Initialize conversation state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0

# Sidebar
with st.sidebar:
    st.subheader("Model Information")

    st.write("Provider: NVIDIA")
    st.write("Model: GPT-OSS 20B")

    st.metric(
        "Total tokens used",
        st.session_state.total_tokens
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        st.rerun()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input(
    "Ask me anything about LLMs..."
)

if question:

    # Display user message
    with st.chat_message("user"):
        st.markdown(question)

    # Previous history, excluding current question
    history = st.session_state.messages.copy()

    payload = {
        "question": question,
        "history": history
    }

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json=payload,
                    timeout=180
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]

                st.markdown(answer)

                # Save user and assistant messages
                st.session_state.messages.append({
                    "role": "user",
                    "content": question
                })

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                # Update token usage
                usage = result.get("usage")

                if usage:
                    tokens = usage.get("total_tokens") or 0
                    st.session_state.total_tokens += tokens

                    st.caption(
                        f"Input: {usage['input_tokens']} | "
                        f"Output: {usage['output_tokens']} | "
                        f"Total: {tokens} tokens"
                    )

            except requests.RequestException as error:
                st.error(
                    f"Unable to connect to backend: {error}"
                )

            except Exception as error:
                st.error(f"Something went wrong: {error}")
