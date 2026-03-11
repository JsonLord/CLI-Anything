from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import subprocess
import shlex

app = FastAPI(
    title="CLI-Anything Deployment API",
    description="API for accessing CLI-Anything generated harnesses",
    docs_url="/api-docs",
)

class CommandRequest(BaseModel):
    command: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/")
def read_root():
    return RedirectResponse(url="/api-docs")

@app.post("/run_cli")
def run_cli(req: CommandRequest):
    """
    Run a CLI-Anything command and return its output.
    Example: 'cli-anything-anygen --help'
    """
    allowed_clis = [
        "cli-anything-gimp", "cli-anything-blender", "cli-anything-inkscape",
        "cli-anything-audacity", "cli-anything-libreoffice", "cli-anything-obs-studio",
        "cli-anything-kdenlive", "cli-anything-shotcut", "cli-anything-zoom",
        "cli-anything-drawio", "cli-anything-anygen"
    ]

    cmd_parts = shlex.split(req.command)
    if not cmd_parts:
        raise HTTPException(status_code=400, detail="Empty command")

    base_cmd = cmd_parts[0]
    if base_cmd not in allowed_clis:
        raise HTTPException(status_code=400, detail=f"Command '{base_cmd}' not allowed. Allowed commands: {', '.join(allowed_clis)}")

    try:
        # Run the command
        result = subprocess.run(cmd_parts, capture_output=True, text=True, timeout=60)
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Command timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
