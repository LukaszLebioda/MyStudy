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

## AI API

https://platform.openai.com/home - create an account and get the API key from OpenAI (or GPT account can be used via Google)

or

```bash
curl -fsSL https://ollama.com/install.sh | sh # install Ollama (that allows to run LLMs locally)
ollama run gemma4 # install gemma4 and get access to its API (it spins local server)
```
