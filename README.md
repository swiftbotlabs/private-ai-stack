# Private AI Stack — demo

A minimal private AI agent stack on open-weight models, shown running on a single machine (see the demo video). The chat
model is self-hosted; in this demo the two larger open-weight models are reached through Groq behind the same gateway, so
coding prompts go to Groq. In production those two are served on your own rented GPUs and nothing leaves your network.

- **Self-hosted open-weight model** — `qwen2.5-0.5b` served by `llama.cpp` on an OpenAI-compatible endpoint.
- **LiteLLM gateway** (`litellm.config.yaml`) — exposes 3 open-weight models (one self-hosted, two via Groq) on **one** endpoint and routes between them.
- **Agentic coding loop** (`agent/build.py`) — takes a brief and writes + runs a small multi-file web project, no copy/paste.
- **MCP** (`mcp/server.mjs` + `mcp/client.mjs`) — a custom MCP server with a **web/fetch**, a **git** and a **filesystem** tool.
- **Chat UI** (`chat/index.html` + `relay.py`) — a tiny team chat that picks between the models through the gateway.

Swap the 0.5B model and the Groq entries for 70B/32B-class models on a rented GPU (vLLM or SGLang) and this is the same stack at production scale.

## Run

```sh
# 1. self-hosted model
python -m llama_cpp.server --model qwen2.5-0.5b.gguf --host 127.0.0.1 --port 8081 --n_ctx 2048
# 2. gateway (set GROQ_API_KEY + LITELLM_MASTER_KEY)
litellm --config litellm.config.yaml --port 8082
# 3. agentic coding on the self-hosted model
python agent/build.py "a tip calculator web page"
# 4. three MCP tools
cd mcp && npm i && node client.mjs
# 5. chat UI (self-hosted model picker)
python relay.py   # http://127.0.0.1:8090
```

Built by Swift Bot Labs. MIT.
