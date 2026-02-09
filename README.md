# Claude Code Dashboard

A localhost web dashboard for interacting with [Claude Code](https://docs.anthropic.com/en/docs/claude-code) through a polished UI instead of the terminal. Uses your local `claude` CLI binary (your existing Claude Code subscription) — **no API keys needed**.

![License](https://img.shields.io/badge/license-MIT-blue)

## Features

- **Chat** — Stream conversations with Claude Code, view tool calls, thinking blocks, and markdown responses in real time
- **Sessions** — Create, resume, fork, and manage conversation sessions
- **Files** — Browse, read, and edit project files with an embedded VS Code editor
- **Git** — View status, diffs, branches, commit, and create PRs
- **Skills** — Create and manage custom Claude Code skills (SKILL.md files)
- **Agents** — Build and configure custom subagents with model, tool, and permission controls
- **Plugins** — Browse the Claude Code plugin marketplace, install/uninstall/enable/disable plugins
- **Deploy** — Trigger and monitor deployments
- **Settings** — Configure model, permissions, budget, system prompt, and allowed tools

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3.5 + TypeScript 5.7 + Tailwind CSS v4 + Pinia |
| Backend | Python FastAPI + Uvicorn |
| Claude | `claude-code-sdk` (spawns local `claude` CLI as subprocess) |
| Database | SQLite (session metadata) |
| Build | Vite 6 + pnpm |

## Prerequisites

- **Node.js** >= 18
- **pnpm** (`npm install -g pnpm`)
- **Python** >= 3.12
- **Claude Code CLI** installed and authenticated (`npm install -g @anthropic-ai/claude-code`)

## Quick Start

```bash
# Clone the repository
git clone https://github.com/dreamyhook/great-ai-agency-project.git
cd great-ai-agency-project

# Start both servers
bash dev.sh
```

Open http://localhost:5173 in your browser.

### Manual Setup

**Backend:**

```bash
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env        # Edit if needed
uvicorn main:app --reload --port 8000
```

**Frontend:**

```bash
cd client
pnpm install
cp .env.example .env        # Edit if needed
pnpm dev                    # http://localhost:5173
```

## Configuration

### Server (`server/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `CLAUDE_CLI_PATH` | *(auto-detect)* | Path to `claude` binary |
| `DEFAULT_MODEL` | `claude-sonnet-4-5-20250929` | Default model for new sessions |
| `DEFAULT_PERMISSION_MODE` | `acceptEdits` | Default permission mode |
| `MAX_BUDGET_USD` | `5.0` | Maximum budget per session |
| `ALLOWED_ORIGINS` | `["http://localhost:5173"]` | CORS origins |
| `LOG_LEVEL` | `DEBUG` | Logging level |

### Client (`client/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:8000` | Backend URL |
| `VITE_WS_URL` | `ws://localhost:8000` | WebSocket URL |

## Project Structure

```
great-ai-agency-project/
├── client/                 # Vue 3 frontend
│   ├── src/
│   │   ├── views/          # Page components (Chat, Sessions, Files, Git, Skills, Agents, Plugins, ...)
│   │   ├── components/     # Reusable UI components
│   │   ├── stores/         # Pinia state management
│   │   ├── services/       # REST API clients
│   │   ├── composables/    # Shared logic (useChat, useWebSocket, ...)
│   │   └── types/          # TypeScript interfaces
│   └── vite.config.ts
├── server/                 # Python FastAPI backend
│   ├── core/               # SDK wrapper, WebSocket manager, session store
│   ├── features/           # Feature modules (chat, sessions, git, skills, agents, plugins, ...)
│   ├── main.py             # App entry point
│   └── config.py           # Environment settings
├── dev.sh                  # Start both servers
├── CLAUDE.md               # Full architecture docs
└── CONTRIBUTING.md          # Contribution guidelines
```

## Architecture

The dashboard connects to your local `claude` CLI binary via the `claude-code-sdk` Python package. No Anthropic API key is required — it uses whatever authentication your CLI already has.

```
Browser  ──WebSocket──▶  FastAPI  ──subprocess──▶  claude CLI
         ◀─streaming───           ◀──SDK events──
```

For the full architecture reference (WebSocket protocol, REST API endpoints, SDK integration details, conventions), see [CLAUDE.md](CLAUDE.md).

## Development

```bash
# Type-check frontend
cd client && npx vue-tsc --noEmit

# Build frontend
cd client && pnpm build

# Lint backend
cd server && ruff check .

# Run tests
cd server && pytest
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

[MIT](LICENSE)
