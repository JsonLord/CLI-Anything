# Agent.md

## 1. Deployment Configuration

### Target Space
- **Profile:** `harvesthealth`
- **Space:** `agenticSeek`
- **Full Identifier:** `harvesthealth/agenticSeek`
- **Frontend Port:** `7860` (mandatory for all Hugging Face Spaces)

### Deployment Method
Choose the correct SDK based on the app type based on the codebase language:

- **Docker SDK** — for all other applications (recommended default for flexibility)

### HF Token
- The environment variable **`HF_TOKEN` will always be provided at execution time**.
- Never hardcode the token. Always read it from the environment.
- All monitoring and log‑streaming commands rely on `$HF_TOKEN`.

### Required Secrets
- The environment variable **`BLABLADOR_API_KEY`** is required for accessing the Helmholtz Blablador OpenAI-compatible endpoint.
- Never hardcode these tokens. Always read them from the environment or Hugging Face Space secrets.

### Required Files
- `Dockerfile` (or `app.py` for Gradio/Streamlit SDKs)
- `README.md` with Hugging Face YAML frontmatter:
  ```yaml
  ---
  title: CLI-Anything
  sdk: docker
  app_port: 7860
  ---
  ```
- `.hfignore` to exclude unnecessary files
- This `Agent.md` file (must be committed before deployment)

---

## 2. API Exposure and Documentation

### Mandatory Endpoints
Every deployment **must** expose:

- **`/health`**
  - Returns HTTP 200 when the app is ready.
  - Required for Hugging Face to transition the Space from *starting* → *running*.

- **`/api-docs`**
  - Documents **all** available API endpoints.
  - Must be reachable at:
    `https://harvesthealth-agenticseek.hf.space/api-docs`

### Functional Endpoints

### /health
- **Method:** GET
- **Path:** `/health`
- **Purpose:** Health check endpoint to confirm application is running
- **Request Example:** N/A
- **Response Example:**
  ```json
  {
    "status": "ok"
  }
  ```

### /api/generate
- **Method:** POST (Gradio API endpoint)
- **Path:** `/api/generate` or via `gradio_client.Client(url).predict("API Docs...", api_name="/generate")`
- **Purpose:** Generate a CLI script (`cli.py`) and markdown docs (`CLI.md`) from a given string of API documentation.
- **Request Example:**
  ```json
  {
    "data": ["API documentation text here"]
  }
  ```
- **Response Example:**
  ```json
  {
    "data": [
      [
        {"orig_name": "cli.py", "name": "/tmp/gradio/cli.py", "size": 123},
        {"orig_name": "CLI.md", "name": "/tmp/gradio/CLI.md", "size": 456}
      ]
    ]
  }
  ```

---

## 3. Deployment Workflow

### Standard Deployment Command
After any code change, run:

```bash
hf upload harvesthealth/agenticSeek --repo-type=space
```

This command must be executed **after updating and committing Agent.md**.

### Deployment Steps
1. Ensure all code changes are committed.
2. Ensure `Agent.md` is updated and committed.
3. Run the upload command.
4. Wait for the Space to build.
5. Monitor logs (see next section).
6. When the Space is running, execute all test cases.

### Continuous Deployment Rule
After **every** relevant edit (logic, dependencies, API changes):

- Update `Agent.md`
- Redeploy using the upload command
- Re-run all test cases
- Confirm `/health` and `/api-docs` are functional

This applies even for long-running projects.

---

## 4. Monitoring and Logs

### Build Logs (SSE)
```bash
curl -N \
  -H "Authorization: Bearer $HF_TOKEN" \
  "https://huggingface.co/api/spaces/harvesthealth/agenticSeek/logs/build"
```

### Run Logs (SSE)
```bash
curl -N \
  -H "Authorization: Bearer $HF_TOKEN" \
  "https://huggingface.co/api/spaces/harvesthealth/agenticSeek/logs/run"
```

### Notes
- If the Space stays in *starting* for too long, `/health` is usually failing.
- If the Space times out after ~30 minutes, check logs immediately.
- Fix issues, commit changes, redeploy.

---

## 5. Test Run Cases (Mandatory After Every Deployment)

These tests ensure the agentic system can verify the deployment automatically.

### 1. Health Check
```
GET https://harvesthealth-agenticseek.hf.space/health
Expected: HTTP 200, body: {"status": "ok"} or similar
```

### 2. API Docs Check
```
GET https://harvesthealth-agenticseek.hf.space/api-docs
Expected: HTTP 200, valid documentation UI or JSON spec
```

### 3. Functional Endpoint Tests

POST https://harvesthealth-agenticseek.hf.space/api/generate
Payload:
```json
{
  "data": ["Test API documentation string"]
}
```
Expected:
- HTTP 200
- JSON with a "data" array containing file dictionaries with "orig_name" equal to "cli.py" and "CLI.md"

*Alternative via `gradio_client`:*
```python
from gradio_client import Client
client = Client("https://harvesthealth-agenticseek.hf.space/")
result = client.predict(api_input="Test API documentation", api_name="/generate")
assert len(result) == 2 # two files returned
```

### 4. End-to-End Behaviour
- Confirm the UI loads (if applicable)
- Confirm API endpoints respond within reasonable time
- Confirm no errors appear in run logs

---

## 6. Maintenance Rules

- `Agent.md` must always reflect the **current** deployment configuration, API surface, and test cases.
- Any change to:
  - API routes
  - Dockerfile
  - Dependencies
  - App logic
  - Deployment method
  requires updating this file.
- This file must be committed **before** every deployment.
- This file is the operational contract for autonomous agents interacting with the project.
