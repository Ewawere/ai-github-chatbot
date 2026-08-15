# AI GitHub Chatbot

A powerful, Grok-inspired AI chatbot that combines **excellent coding abilities** with full GitHub repository management.

**Live repo:** https://github.com/Ewawere/ai-github-chatbot

---

## Features

- Natural conversation (Grok-style)
- Excellent, clean, production-ready code generation
- Full GitHub powers:
  - Create repositories
  - Create / update / delete files
  - Create branches
  - Open pull requests
  - Create issues
  - List files, branches, and read existing code
- Beautiful dark-themed Streamlit UI
- Works locally **and** on Streamlit Community Cloud
- Supports any OpenAI-compatible LLM (OpenAI, xAI/Grok, Groq, Together, OpenRouter, etc.)
- Safe tool-calling agent with iteration limits

---

## Quick Start (Local)

### 1. Clone the repository
```bash
git clone https://github.com/Ewawere/ai-github-chatbot.git
cd ai-github-chatbot
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your keys
```bash
cp .env.example .env
```

Edit the `.env` file:

```env
GITHUB_TOKEN=ghp_your_personal_access_token
OPENAI_API_KEY=sk-your_llm_key
OPENAI_MODEL=gpt-4o
# Optional — only needed for non-OpenAI providers
# OPENAI_BASE_URL=https://api.x.ai/v1
```

**How to get a GitHub token:**
1. Go to https://github.com/settings/tokens
2. Generate a classic token
3. Give it the `repo` scope (and `workflow` if you want Actions later)

### 5. Run the app
```bash
streamlit run app.py
```

Open the URL that appears (usually http://localhost:8501).

---

## Deploy to Streamlit Community Cloud (Recommended)

This is the easiest free way to put your chatbot online using GitHub.

### Step-by-step

1. **Make sure your code is on GitHub**  
   (You already have it at https://github.com/Ewawere/ai-github-chatbot)

2. **Go to Streamlit Community Cloud**  
   Open → [https://share.streamlit.io](https://share.streamlit.io)  
   Sign in with the **same GitHub account** that owns the repository.

3. **Click "New app"**

4. **Fill in the form:**
   - **Repository**: `Ewawere/ai-github-chatbot`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - Click **Deploy**

5. **Add Secrets** (very important)  
   After the first deploy starts (or before), go to the app settings → **Secrets** and paste:

   ```toml
   GITHUB_TOKEN = "ghp_your_github_token_here"
   OPENAI_API_KEY = "sk-your_llm_key_here"
   OPENAI_MODEL = "gpt-4o"
   # Optional
   # OPENAI_BASE_URL = "https://api.x.ai/v1"
   ```

6. **Save** the secrets and let the app redeploy.

7. Your chatbot will be live at a public URL like:  
   `https://ai-github-chatbot-xxxx.streamlit.app`

You can now share the link with yourself (or keep it private by adjusting visibility).

---

## Alternative Deployment Options

### Option A — Render
1. Create a new **Web Service** on [render.com](https://render.com)
2. Connect the GitHub repo
3. Set:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
4. Add the same environment variables (`GITHUB_TOKEN`, `OPENAI_API_KEY`, etc.)

### Option B — Railway / Fly.io / Hugging Face Spaces
All work well. Just point them to `app.py` and inject the same secrets.

---

## Project Structure

```
ai-github-chatbot/
├── app.py                  # Streamlit UI
├── agent.py                # Agent + system prompt
├── tools/
│   ├── __init__.py
│   └── github_tools.py     # All GitHub operations
├── .streamlit/
│   └── config.toml         # Dark theme + server settings
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Security Notes

- Never commit your `.env` file or real tokens
- On Streamlit Cloud, always use the **Secrets** panel
- Use a fine-grained or classic Personal Access Token with only the scopes you need (`repo` is the main one)
- The app never sends your tokens anywhere except the official GitHub and LLM APIs

---

## Tips for Best Results

- Use a strong model (`gpt-4o`, `grok-3`, Claude 3.5/4, or Llama 3.3 70B`)
- Be specific: “Create a private repo called `my-api` and add a FastAPI hello-world with a README”
- For big projects, work step-by-step (the agent has a safety limit on tool calls per turn)

---

Built so you can have your own personal AI coding + GitHub assistant.
