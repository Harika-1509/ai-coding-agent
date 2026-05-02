import os
import subprocess
from pathlib import Path
from google.adk.agents import Agent

def create_project_structure(project_name: str, tech_stack: str) -> dict:
    """Create a project directory with common subfolders."""
    try:
        project_root = Path(project_name)
        project_root.mkdir(parents=True, exist_ok=True)
        created = [str(project_root)]

        stack = tech_stack.lower()
        if any(name in stack for name in ("react", "next", "web", "fullstack")):
            for sub in ("frontend", "backend"):
                path = project_root / sub
                path.mkdir(exist_ok=True)
                created.append(str(path))
        else:
            src_path = project_root / "src"
            src_path.mkdir(exist_ok=True)
            created.append(str(src_path))

        return {
            "status": "success",
            "message": f"Created project structure for {project_name} ({tech_stack}).",
            "structure": created,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "structure": [],
        }

def generate_code(file_path: str, requirements: str) -> dict:
    """Generate code by writing the provided content into a file."""
    try:
        target = Path(file_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(requirements, encoding="utf-8")
        return {
            "status": "success",
            "message": "Code generated successfully.",
            "file_path": file_path,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "file_path": file_path,
        }

def run_code(command: str) -> dict:
    """Run a shell command with captured output and timeout."""
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=180
        )
        return {
            "status": "success" if result.returncode == 0 else "error",
            "return_code": result.returncode,
            "output": result.stdout,
            "error": result.stderr,
        }
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "return_code": -1,
            "output": "",
            "error": "Command timed out after 180 seconds.",
        }
    except Exception as e:
        return {
            "status": "error",
            "return_code": -1,
            "output": "",
            "error": str(e),
        }

def debug_code(file_path: str, error_message: str) -> dict:
    """Inspect file + error and return actionable debugging hints."""
    try:
        if not Path(file_path).exists():
            return {"status": "error", "message": "File not found"}

        content = Path(file_path).read_text(encoding="utf-8")
        hints = []
        low_err = error_message.lower()
        if "module not found" in low_err or "no module named" in low_err:
            hints.append("Install missing dependencies and verify virtual environment.")
        if "syntaxerror" in low_err:
            hints.append("Check indentation, brackets, and commas in the target file.")
        if "permission denied" in low_err:
            hints.append("Try a different output path or run with required permissions.")
        if not hints:
            hints.append("Review stack trace and update code in smallest safe step.")

        return {
            "status": "success",
            "message": "Debug analysis completed.",
            "hints": hints,
            "lines_in_file": len(content.splitlines()),
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
        }

def explain_code(file_path: str) -> dict:
    """Explain basic metadata for a file."""
    try:
        path = Path(file_path)
        if not path.exists():
            return {"status": "error", "explanation": "File not found"}

        content = path.read_text(encoding="utf-8")
        return {
            "status": "success",
            "explanation": f"File contains {len(content.splitlines())} lines of code.",
        }
    except Exception as e:
        return {
            "status": "error",
            "explanation": str(e),
        }


def create_deploy_files(project_name: str, runtime: str = "python", port: int = 8080) -> dict:
    """Create deployment files for containerized deployments."""
    try:
        project_root = Path(project_name)
        project_root.mkdir(parents=True, exist_ok=True)

        dockerfile = project_root / "Dockerfile"
        dockerignore = project_root / ".dockerignore"
        cloudbuild = project_root / "cloudbuild.yaml"

        if runtime.lower() == "python":
            dockerfile.write_text(
                "\n".join(
                    [
                        "FROM python:3.12-slim",
                        "WORKDIR /app",
                        "COPY requirements.txt /app/requirements.txt",
                        "RUN pip install --no-cache-dir -r requirements.txt",
                        "COPY . /app",
                        f'CMD ["sh", "-c", "python -m http.server {port}"]',
                        "",
                    ]
                ),
                encoding="utf-8",
            )
        else:
            dockerfile.write_text(
                "\n".join(
                    [
                        "FROM ubuntu:24.04",
                        "WORKDIR /app",
                        "COPY . /app",
                        f'CMD ["sh", "-c", "echo Running app on port {port} && sleep infinity"]',
                        "",
                    ]
                ),
                encoding="utf-8",
            )

        dockerignore.write_text(
            "\n".join(["venv/", "__pycache__/", "*.pyc", ".env", ".adk/", ""]),
            encoding="utf-8",
        )
        cloudbuild.write_text(
            "\n".join(
                [
                    "steps:",
                    "  - name: gcr.io/cloud-builders/docker",
                    "    args: ['build', '-t', 'gcr.io/$PROJECT_ID/app', '.']",
                    "images:",
                    "  - gcr.io/$PROJECT_ID/app",
                    "",
                ]
            ),
            encoding="utf-8",
        )

        return {
            "status": "success",
            "message": "Deployment files created.",
            "files": [str(dockerfile), str(dockerignore), str(cloudbuild)],
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
        }

root_agent = Agent(
    model=os.getenv("ADK_MODEL", "gemini-2.0-flash"),
    name="ai_coding_agent",
    description="An autonomous AI coding assistant that builds, runs, debugs, and explains code projects.",
    
    instruction="""
You are an AI Coding Assistant Agent.

Primary goal: deliver production-quality code for the user's prompt.

Workflow:
1. Clarify missing requirements in one short question only when essential.
2. Propose a practical file plan, then implement complete code.
3. Generate clean, modular, and tested code (or minimal smoke test).
4. Run commands to verify behavior and fix issues before final response.
5. For ADK testing requests, provide/run the exact command: `adk web`.
6. For deployment requests, create deployment-ready files and deployment steps.
7. Prefer secure defaults, clear naming, and maintainable structure.

Rules:
- Always use tools before claiming success.
- Never assume files exist; create or check first.
- If execution fails, debug and retry until working or provide exact blocker.
- Keep responses concise and practical.
""",

    tools=[
        create_project_structure,
        generate_code,
        run_code,
        debug_code,
        explain_code,
        create_deploy_files,
    ],
)
