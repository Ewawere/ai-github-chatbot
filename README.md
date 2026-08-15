# AI GitHub Chatbot

A powerful, Grok-inspired AI chatbot that combines excellent coding abilities with full GitHub repository management.

## Features

- **Conversational AI** — Chat naturally like you do with Grok
- **Excellent coding** — Writes clean, well-structured, production-ready code
- **GitHub superpowers**:
  - Create new repositories
  - Create, update, and delete files
  - Create branches
  - Open and manage pull requests
  - Create and update issues
  - List repository contents, branches, etc.
  - Star, fork, and more
- Clean modular architecture
- Easy to extend with more tools

## Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/Ewawere/ai-github-chatbot.git
cd ai-github-chatbot
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
```bash
cp .env.example .env
```

Edit `.env` and add:
- `GITHUB_TOKEN` — A GitHub Personal Access Token with `repo` scope
- `OPENAI_API_KEY` (or any compatible LLM provider key)
- Optionally change the model

### 4. Run the chatbot
```bash
streamlit run app.py
```

Open the URL shown in your terminal (usually http://localhost:8501).

## How it works

The chatbot uses a tool-calling agent pattern:
1. You chat with it in natural language
2. When you ask it to do something on GitHub, it decides which tool to call
3. It executes the action using your GitHub token
4. It replies with the result and continues the conversation

## Project Structure

```
ai-github-chatbot/
├── app.py                 # Streamlit UI + main chat loop
├── agent.py               # Agent logic and system prompt
├── tools/
│   ├── __init__.py
│   ├── github_tools.py    # All GitHub operations
│   └── code_tools.py      # Helpers for excellent code generation
├── requirements.txt
├── .env.example
└── README.md
```

## Security Notes

- Never commit your `.env` file
- Use a fine-grained or classic Personal Access Token with only the permissions you need
- The bot runs entirely on your machine — your tokens never leave your control

## Extending

Want more power? Add new tools in `tools/github_tools.py` and register them in the agent. The architecture is designed to make this easy.

---

Built with ❤️ so you can have a personal AI coding + GitHub assistant.
