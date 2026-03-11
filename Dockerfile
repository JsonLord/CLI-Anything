FROM python:3.10-slim

WORKDIR /app
COPY . /app

# Install OS dependencies for actual software backends
# In a real environment, you would install GIMP, Blender, LibreOffice etc. here.
# For demo purposes, we install just the Python packages and some lightweight ones.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ffmpeg sox curl ca-certificates jq && \
    rm -rf /var/lib/apt/lists/*

# Install web dependencies
RUN pip install --no-cache-dir fastapi uvicorn pydantic gradio requests click prompt_toolkit pytest huggingface_hub openai

# Install all the CLI packages in the repo
RUN for d in */agent-harness; do \
      if [ -d "$d" ]; then pip install -e "$d"; fi; \
    done

EXPOSE 7860
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
