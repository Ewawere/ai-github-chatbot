"""
Streamlit frontend for the AI GitHub Chatbot.
Works both locally and on Streamlit Community Cloud.
"""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from agent import run_agent

# Load .env for local development
load_dotenv()

st.set_page_config(
    page_title="AI GitHub Chatbot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.title("🤖 AI GitHub Chatbot")
st.caption("Grok-inspired • Excellent at coding • Full GitHub powers")


def get_secret(key: str, default: str = "") -> str:
    """Get value from environment or Streamlit secrets."""
    # Prefer environment variable (local .env or system)
    value = os.getenv(key)
    if value:
        return value
    # Fall back to Streamlit secrets (used on Streamlit Community Cloud)
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


# Sidebar configuration
with st.sidebar:
    st.header("⚡ Configuration")

    github_token = st.text_input(
        "GitHub Token",
        value=get_secret("GITHUB_TOKEN"),
        type="password",
        help="Personal Access Token with `repo` scope",
        placeholder="ghp_...",
    )
    openai_key = st.text_input(
        "LLM API Key",
        value=get_secret("OPENAI_API_KEY"),
        type="password",
        help="Gemini / OpenAI-compatible API key",
        placeholder="your-api-key",
    )
    model = st.text_input(
        "Model",
        value=get_secret("OPENAI_MODEL", "gemini-3.7-flash"),
        help="Current good options: gemini-3.7-flash, gemini-3.6-flash, gemini-3.5-flash",
    )
    base_url = st.text_input(
        "Base URL (optional)",
        value=get_secret("OPENAI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
        help="For Gemini use: https://generativelanguage.googleapis.com/v1beta/openai/",
        placeholder="https://generativelanguage.googleapis.com/v1beta/openai/",
    )

    # Write back to environment so the agent can see them
    if github_token:
        os.environ["GITHUB_TOKEN"] = github_token
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
    if model:
        os.environ["OPENAI_MODEL"] = model
    if base_url:
        os.environ["OPENAI_BASE_URL"] = base_url
    elif "OPENAI_BASE_URL" in os.environ:
        del os.environ["OPENAI_BASE_URL"]

    st.markdown("---")
    st.markdown(
        "**What I can do**\n"
        "- Create new repositories\n"
        "- Write & commit excellent code\n"
        "- Create branches & pull requests\n"
        "- Open issues\n"
        "- Read existing files\n"
        "- List branches and contents"
    )

    st.markdown("---")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Tokens stay on this machine / Streamlit Cloud secrets.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    elif msg["role"] == "assistant" and msg.get("content"):
        with st.chat_message("assistant"):
            st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask me to code or manage your GitHub repos..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # Validate configuration
    if not os.getenv("GITHUB_TOKEN") or not os.getenv("OPENAI_API_KEY"):
        with st.chat_message("assistant"):
            st.error(
                "Please set both **GitHub Token** and **LLM API Key** "
                "in the sidebar (or as Streamlit secrets) before chatting."
            )
        st.stop()

    with st.chat_message("assistant"):
        status = st.status("Thinking...", expanded=True)
        response_placeholder = st.empty()

        full_response = ""

        try:
            # Build conversation for the agent (only user + assistant messages)
            agent_messages = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
                if m["role"] in ("user", "assistant") and m.get("content")
            ]

            for update in run_agent(agent_messages):
                if update.startswith(("🔧", "✅", "❌")):
                    status.write(update)
                else:
                    full_response = update
                    response_placeholder.markdown(full_response)

            status.update(label="Done", state="complete", expanded=False)

            if not full_response:
                full_response = "(No response generated)"
                response_placeholder.markdown(full_response)

            st.session_state.messages.append(
                {"role": "assistant", "content": full_response}
            )

        except Exception as e:
            status.update(label="Error", state="error")
            error_msg = f"Something went wrong: `{e}`"
            response_placeholder.error(error_msg)
            st.session_state.messages.append(
                {"role": "assistant", "content": error_msg}
            )
