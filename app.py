"""
Streamlit frontend for the AI GitHub Chatbot.
Clean, modern chat experience.
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from agent import run_agent

# Load environment variables
load_dotenv()

st.set_page_config(
    page_title="AI GitHub Chatbot",
    page_icon="🤖",
    layout="centered",
)

st.title("🤖 AI GitHub Chatbot")
st.caption("Grok-inspired • Excellent at coding • Full GitHub powers")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")

    github_token = st.text_input(
        "GitHub Token",
        value=os.getenv("GITHUB_TOKEN", ""),
        type="password",
        help="Personal Access Token with `repo` scope",
    )
    openai_key = st.text_input(
        "LLM API Key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="OpenAI or compatible provider key",
    )
    model = st.text_input(
        "Model",
        value=os.getenv("OPENAI_MODEL", "gpt-4o"),
        help="e.g. gpt-4o, grok-beta, claude-3-5-sonnet, etc.",
    )

    if github_token:
        os.environ["GITHUB_TOKEN"] = github_token
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
    if model:
        os.environ["OPENAI_MODEL"] = model

    st.markdown("---")
    st.markdown(
        "**Tips**\n"
        "- Ask me to create a new repo\n"
        "- Tell me to write code and commit it\n"
        "- Request branches, PRs, or issues\n"
        "- I can read existing files too"
    )

    if st.button("Clear conversation", type="secondary"):
        st.session_state.messages = []
        st.rerun()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    role = msg["role"]
    if role == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    elif role == "assistant" and msg.get("content"):
        with st.chat_message("assistant"):
            st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask me to code or manage your GitHub..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Check configuration
    if not os.getenv("GITHUB_TOKEN") or not os.getenv("OPENAI_API_KEY"):
        with st.chat_message("assistant"):
            st.error(
                "Please set both **GitHub Token** and **LLM API Key** in the sidebar before chatting."
            )
        st.stop()

    # Run the agent
    with st.chat_message("assistant"):
        status_placeholder = st.empty()
        response_placeholder = st.empty()

        full_response = ""
        try:
            # Convert session messages into the format the agent expects
            agent_messages = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages
                if m["role"] in ("user", "assistant") and m.get("content")
            ]

            for update in run_agent(agent_messages):
                if update.startswith("🔧") or update.startswith("✅") or update.startswith("❌"):
                    status_placeholder.info(update)
                else:
                    full_response = update
                    response_placeholder.markdown(full_response)

            status_placeholder.empty()

            if full_response:
                st.session_state.messages.append(
                    {"role": "assistant", "content": full_response}
                )
            else:
                st.session_state.messages.append(
                    {"role": "assistant", "content": "(No response generated)"}
                )

        except Exception as e:
            status_placeholder.empty()
            st.error(f"Error: {e}")
            st.session_state.messages.append(
                {"role": "assistant", "content": f"Sorry, something went wrong: {e}"}
            )
