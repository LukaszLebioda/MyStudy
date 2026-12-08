# Rahul

## Python => .venv (instead of uv)

```bash
cd "project/path"
source .venv/bin/activate
deactivate
```

# Max

## Python => uv (instead of venv)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh # installation
uv init # new python project (newer version)
uv init --no-package # new python project (older version that creates main.py as Max uses it)
uv sync # installs all libraries from pyproject.toml
uv add requests # installs library
uv add python-dotenv # installs library
```

## AI API -> Proprietary (like OpenAI, Google) or Open (like Ollama)

https://platform.openai.com/home - create an account and get the API key from OpenAI (or GPT account can be used via Google)

or

```bash
curl -fsSL https://ollama.com/install.sh | sh # install Ollama (that allows to run LLMs locally)
ollama pull gemma4 # downloads a model
ollama run gemma4 # downloads (if not downloaded yet) a model, loads it into memory and starts an interactive session (chat)
ollama list # lists all downloaded models
```

Ollama spins up a server, that exposes API to communicate with LLM model downloaded locally.
