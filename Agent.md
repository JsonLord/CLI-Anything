# Agent.md

## 1. Deployment Configuration

### Target Space
- **Profile:** `harvesthealth`
- **Space:** `supermemory`
- **Full Identifier:** `harvesthealth/supermemory`
- **Frontend Port:** `7860` (mandatory for all Hugging Face Spaces)

### Deployment Method
Choose the correct SDK based on the app type based on the codebase language:

- **Docker SDK** — for all other applications (recommended default for flexibility)

### HF Token
- The environment variable **`<linked_token_for_harvesthealth>` will always be provided at execution time**.
- Never hardcode the token. Always read it from the environment.
- All monitoring and log‑streaming commands rely on `<linked_token_for_harvesthealth>`.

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
    `https://harvesthealth-supermemory.hf.space/api-docs`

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

### /run_cli
- **Method:** POST
- **Path:** `/run_cli`
- **Purpose:** Execute a CLI-Anything harnessed command and return stdout/stderr
- **Request Example:**
  ```json
  {
    "command": "cli-anything-anygen --help"
  }
  ```
- **Response Example:**
  ```json
  {
    "stdout": "...",
    "stderr": "",
    "returncode": 0
  }
  ```

---

## 3. Deployment Workflow

### Standard Deployment Command
After any code change, run:

```bash
hf upload harvesthealth/supermemory --repo-type=space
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
  -H "Authorization: Bearer <linked_token_for_harvesthealth>" \
  "https://huggingface.co/api/spaces/harvesthealth/supermemory/logs/build"
```

### Run Logs (SSE)
```bash
curl -N \
  -H "Authorization: Bearer <linked_token_for_harvesthealth>" \
  "https://huggingface.co/api/spaces/harvesthealth/supermemory/logs/run"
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
GET https://harvesthealth-supermemory.hf.space/health
Expected: HTTP 200, body: {"status": "ok"} or similar
```

### 2. API Docs Check
```
GET https://harvesthealth-supermemory.hf.space/api-docs
Expected: HTTP 200, valid documentation UI or JSON spec
```

### 3. Functional Endpoint Tests

POST https://harvesthealth-supermemory.hf.space/run_cli
Payload:
```json
{
  "command": "cli-anything-anygen --help"
}
```
Expected:
- HTTP 200
- JSON with key "stdout" containing the help text
- "returncode" equal to 0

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
