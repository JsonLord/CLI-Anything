import os
import tempfile
from fastapi import FastAPI
import gradio as gr
from pydantic import BaseModel

app = FastAPI(
    title="CLI-Anything API Generator",
    description="Generate CLI wrappers from API documentation",
    docs_url="/api-docs",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

from openai import OpenAI

def generate_cli(api_docs: str):
    """
    Generates a CLI and documentation from the provided API docs using the BLABLADOR OpenAI-compatible API.
    """
    blablador_api_key = os.environ.get("BLABLADOR_API_KEY")
    if blablador_api_key:
        try:
            client = OpenAI(
                base_url="https://api.helmholtz-blablador.fz-juelich.de/v1",
                api_key=blablador_api_key
            )

            prompt = f"""You are an expert developer. Your sole task is to generate a lightweight, focused CLI tool strictly from the provided API endpoint documentation.
Your task is to generate two minimal files based on the HTTP API endpoints below:
1. 'cli.py' using the Click library and the 'requests' library to wrap the HTTP endpoints.
2. 'CLI.md' explaining how to use the generated CLI.

Do not attempt to convert whole applications, GUI features, or local libraries. Focus ONLY on wrapping the HTTP REST API endpoints documented below into standard CLI commands.

Respond ONLY with the file contents, separated by the exact delimiter "===FILE_SEPARATOR===".
Do not use markdown code blocks like ```python around the whole text, just provide the raw text.

API Endpoint Documentation:
{api_docs}

Format your response EXACTLY like this:
<cli_code_here>
===FILE_SEPARATOR===
<cli_md_here>
"""
            response = client.chat.completions.create(
                model="alias-large",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2048,
                temperature=0.2
            )

            content = response.choices[0].message.content
            parts = content.split("===FILE_SEPARATOR===")
            if len(parts) == 2:
                cli_code = parts[0].strip()
                cli_md = parts[1].strip()
            else:
                raise ValueError("LLM response did not contain the expected file separator.")
        except Exception as e:
            # Fallback if LLM fails
            cli_code = f"# Generation failed: {e}\nimport click\n\n@click.command()\ndef cli():\n    print('Failed to generate CLI.')\n\nif __name__ == '__main__':\n    cli()"
            cli_md = f"# Error\nGeneration failed: {e}"
    else:
        # Fallback if no BLABLADOR_API_KEY is provided
        cli_code = f"""import click
import requests

@click.group()
def cli():
    pass

@cli.command()
def info():
    click.echo('Generated from API docs (LLM generation disabled due to missing BLABLADOR_API_KEY)')

if __name__ == '__main__':
    cli()
"""
        cli_md = f"""# Generated CLI Documentation

Based on the provided API docs:
```
{api_docs[:100]}...
```

**Note:** LLM generation was skipped because BLABLADOR_API_KEY environment variable is missing.

## Usage
Run `python cli.py --help`
"""

    temp_dir = tempfile.mkdtemp()
    cli_py_path = os.path.join(temp_dir, "cli.py")
    cli_md_path = os.path.join(temp_dir, "CLI.md")

    with open(cli_py_path, "w") as f:
        f.write(cli_code)
    with open(cli_md_path, "w") as f:
        f.write(cli_md)

    return [cli_py_path, cli_md_path]

# Create Gradio interface
with gr.Blocks() as interface:
    gr.Markdown("# CLI Generator from API Documentation")
    with gr.Row():
        api_input = gr.Textbox(lines=10, label="API Documentation", placeholder="Paste your API documentation here...")
    with gr.Row():
        generate_btn = gr.Button("Generate CLI")
    with gr.Row():
        output_files = gr.File(label="Generated Files (cli.py, CLI.md)", file_count="multiple")

    generate_btn.click(fn=generate_cli, inputs=api_input, outputs=output_files, api_name="generate")

# Mount Gradio app on FastAPI
app = gr.mount_gradio_app(app, interface, path="/")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
