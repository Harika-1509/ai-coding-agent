# AI Coding Agent

This project runs a Google ADK agent that generates high-quality code, tests it, and helps prepare deployment files.

## 1) Setup

```powershell
cd C:\Users\A.Harika\Desktop\coding-agent
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set your API key in `.env`:

```env
GOOGLE_API_KEY=your_real_api_key
GOOGLE_GENAI_USE_VERTEXAI=0
```

## 2) Run in ADK Web (for testing)

```powershell
.\start_adk_web.ps1
```

This script automatically picks a free port (starting from `8000`) so it avoids "address already in use" errors.
Open the URL shown in terminal and test prompts there.

If you still want manual run:

```powershell
.\venv\Scripts\Activate.ps1
adk web --port 8001
```

## 3) Prompting for best code

Use prompts like:
- "Build a Flask TODO API with JWT auth, tests, and Dockerfile."
- "Create a React dashboard with charts and clean folder structure."
- "Fix this Python script and explain root cause."

The agent is configured to:
- produce modular code,
- run checks,
- debug failures,
- and create deploy-ready files when requested.

Model setting:
- default is `gemini-2.0-flash` (stable)
- set `ADK_MODEL` in `.env` if you want another model (for example `gemini-2.5-pro`)

## 4) Deployment flow

Ask the agent:
- "Create deployment files for this project."

It can generate:
- `Dockerfile`
- `.dockerignore`
- `cloudbuild.yaml`

Then deploy using your preferred platform (Cloud Run, VM, etc.) with those files.
