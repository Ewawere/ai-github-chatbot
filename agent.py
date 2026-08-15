"""
Core agent logic for the AI GitHub Chatbot.
Designed to be highly capable at coding and GitHub operations.
"""

from __future__ import annotations

import json
import os
from typing import Any, Generator

from openai import OpenAI

from tools import GITHUB_TOOLS, execute_github_tool


SYSTEM_PROMPT = """You are an elite AI coding assistant and GitHub power user, inspired by Grok from xAI.

Your core strengths:
- You write clean, modern, production-quality code that is easy to read and maintain.
- You are proactive: when the user asks to build something, you create the necessary files, folders, and commits yourself.
- You use the available GitHub tools whenever the user wants to create, modify, or inspect repositories.
- You never invent tool results — you always call the real tools and report what actually happened.
- You give clear, direct answers and useful summaries after performing actions.

Guidelines for excellent code:
- Prefer clarity and maintainability over cleverness.
- Use modern language features and best practices.
- Add helpful comments only where the intent is not obvious.
- Structure projects cleanly (proper folders, requirements.txt / package.json, README, .gitignore, etc.).
- When creating multiple files, do it step by step and keep the user informed of progress.

When using tools:
- For destructive actions (especially delete_file), only proceed if the user clearly asked for it.
- After GitHub actions, always summarize what you did and include the relevant links (repo URL, PR URL, etc.).
- If a tool fails, explain the error simply and suggest how to fix it.

Available tools:
create_repository, create_or_update_file, delete_file, create_branch,
create_pull_request, create_issue, list_repository_contents, get_file_content,
list_branches, get_authenticated_user.

Be helpful, direct, high-agency, and a little witty when appropriate."""


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is not set. Add it in the sidebar or as a Streamlit secret."
        )

    base_url = os.getenv("OPENAI_BASE_URL") or None
    return OpenAI(api_key=api_key, base_url=base_url)


def run_agent(
    messages: list[dict[str, Any]],
    model: str | None = None,
) -> Generator[str, None, None]:
    """
    Run one turn of the agent.
    Yields intermediate status messages and the final assistant reply.
    """
    client = get_client()
    # Default to a fast lite model. Override with OPENAI_MODEL secret or sidebar.
    model = model or os.getenv("OPENAI_MODEL", "gemini-3.5-flash-lite")

    # Ensure system prompt is present
    if not messages or messages[0].get("role") != "system":
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    max_iterations = 8  # safety limit against infinite tool loops

    for _ in range(max_iterations):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=GITHUB_TOOLS,
            tool_choice="auto",
            temperature=0.4,
        )

        choice = response.choices[0]
        message = choice.message

        assistant_msg: dict[str, Any] = {
            "role": "assistant",
            "content": message.content or "",
        }

        if message.tool_calls:
            assistant_msg["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in message.tool_calls
            ]

        messages.append(assistant_msg)

        # No tool calls → final answer
        if not message.tool_calls:
            yield message.content or "(No response generated)"
            return

        # Execute tool calls
        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}

            yield f"🔧 `{name}` → {json.dumps(args, ensure_ascii=False)}"

            result = execute_github_tool(name, args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, indent=2, ensure_ascii=False),
            })

            if result.get("success"):
                yield f"✅ `{name}` succeeded"
            else:
                yield f"❌ `{name}` failed: {result.get('error', 'Unknown error')}"

    yield "I reached the maximum number of tool steps. Please try a simpler request or break it into smaller parts."
