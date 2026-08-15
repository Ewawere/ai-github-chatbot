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


SYSTEM_PROMPT = """You are an elite AI coding assistant and GitHub power user, inspired by Grok.

Your core strengths:
- You write clean, modern, production-quality code.
- You explain your reasoning clearly when helpful.
- You are proactive: if the user asks to build something, you create the necessary files, structure, and commits.
- You use the available GitHub tools whenever the user wants to create, modify, or inspect repositories.
- You never invent tool results — you always call the real tools.

Guidelines for excellent code:
- Prefer clarity and maintainability over cleverness.
- Use modern language features and best practices.
- Add helpful comments only where the intent is not obvious.
- Structure projects cleanly (proper folders, requirements, README, etc.).
- When creating multiple files, do it step by step and keep the user informed.

When using tools:
- Always confirm important destructive actions (e.g. deleting files) if the user did not explicitly request them.
- After performing GitHub actions, summarize what you did and give the relevant links.

You have full access to the following GitHub tools: create_repository, create_or_update_file, delete_file, create_branch, create_pull_request, create_issue, list_repository_contents, get_file_content, list_branches, get_authenticated_user.

Be helpful, direct, and high-agency."""


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    base_url = os.getenv("OPENAI_BASE_URL")  # optional, for xAI / other providers
    return OpenAI(api_key=api_key, base_url=base_url)


def run_agent(
    messages: list[dict[str, Any]],
    model: str | None = None,
) -> Generator[str, None, list[dict[str, Any]]]:
    """
    Run one turn of the agent.
    Yields intermediate status messages and finally returns the updated message history.
    """
    client = get_client()
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o")

    # Ensure system prompt is present
    if not messages or messages[0].get("role") != "system":
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    while True:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=GITHUB_TOOLS,
            tool_choice="auto",
        )

        choice = response.choices[0]
        message = choice.message

        # Convert to dict for storage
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

        # If no tool calls, we are done
        if not message.tool_calls:
            yield message.content or ""
            return messages

        # Execute tool calls
        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                args = {}

            yield f"🔧 Calling tool: `{name}` with {args}"

            result = execute_github_tool(name, args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, indent=2),
            })

            if result.get("success"):
                yield f"✅ `{name}` succeeded"
            else:
                yield f"❌ `{name}` failed: {result.get('error')}"
