# Claude Code Dashboard

A localhost-operated web dashboard for interacting with Claude Code through a polished UI instead of the terminal. Uses the local `claude` CLI binary (your existing Claude Code subscription) — no API keys needed.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3.5 + Composition API + TypeScript 5.7 |
| Styling | Tailwind CSS v4 (JIT via `@tailwindcss/vite`, `@theme` in CSS) |
| State | Pinia 2.3 (setup-function stores) |
| Build | Vite 6 + pnpm |
| Backend | Python FastAPI 0.115 + Uvicorn |
| Claude | `claude-code-sdk` 0.1.33 (spawns local `claude` CLI as subprocess) |
| Database | SQLite via aiosqlite (session metadata) |
| Icons | lucide-vue-next |
| Markdown | marked 15 + marked-highlight + highlight.js + DOMPurify |

## Project Structure

```
great-ai-agency-project/
├── dev.sh                              # Start both servers (bash dev.sh)
├── CLAUDE.md                           # This file
├── .gitignore
│
├── client/                             # Vue 3 Frontend
│   ├── package.json
│   ├── vite.config.ts                  # Proxy /api→:8000, /ws→:8000; @tailwindcss/vite plugin
│   ├── tsconfig.json / tsconfig.app.json / tsconfig.node.json
│   ├── env.d.ts
│   ├── .env.example
│   └── src/
│       ├── main.ts                     # App bootstrap (createApp + Pinia + Router)
│       ├── App.vue                     # Root <RouterView />
│       ├── app.css                     # Tailwind v4 @import + @theme tokens
│       ├── router/index.ts             # 6 routes under DashboardLayout
│       ├── stores/                     # Pinia stores (composition API)
│       │   ├── chat.ts                 # Messages, streaming state, WS message handler
│       │   ├── session.ts              # Session CRUD, active session
│       │   ├── project.ts             # Project dir, validation, recent dirs
│       │   ├── settings.ts             # Model, permissions, CLI status, MCP config
│       │   └── usage.ts               # Cost/token accumulation
│       ├── composables/
│       │   ├── useWebSocket.ts         # WS connect/reconnect/send/onMessage
│       │   ├── useChat.ts             # Chat send/interrupt/resume
│       │   ├── useMarkdown.ts          # Marked + highlight.js + DOMPurify
│       │   ├── useFileExplorer.ts     # File browse/read/write
│       │   └── useGitOps.ts           # Git operations wrapper
│       ├── services/                   # REST API clients (fetch-based)
│       │   ├── api.ts                 # Base client: get/post/put/delete → /api/v1
│       │   ├── sessionService.ts
│       │   ├── projectService.ts
│       │   └── gitService.ts
│       ├── types/
│       │   ├── chat.ts                # ChatMessage, ContentBlock variants
│       │   ├── session.ts             # SessionInfo, SessionCreate
│       │   ├── websocket.ts           # WsClientMessage, WsServerMessage, ConnectionState
│       │   └── settings.ts            # CliStatus, ModelInfo, ToolInfo, PermissionMode, McpServerConfig
│       ├── layouts/
│       │   └── DashboardLayout.vue    # Sidebar + Header + <RouterView /> + Footer
│       ├── views/
│       │   ├── ChatView.vue           # Main chat interface
│       │   ├── SessionsView.vue       # Session manager (list, create, resume, fork, delete)
│       │   ├── FilesView.vue          # File explorer (tree, viewer, editor)
│       │   ├── GitView.vue            # Git panel (status, diff, commit, branches, PR)
│       │   ├── SettingsView.vue       # Config (CLI status, model, permissions, budget, tools)
│       │   └── DeployView.vue         # Deploy trigger and logs
│       └── components/
│           ├── layout/
│           │   ├── AppSidebar.vue     # Nav links with lucide icons
│           │   ├── AppHeader.vue      # Project dir picker, model badge, CLI badge, WS indicator
│           │   └── AppFooter.vue      # Cost display, token count, streaming indicator
│           ├── chat/
│           │   ├── ChatContainer.vue  # Message list with auto-scroll, empty/CLI-warning state
│           │   ├── ChatInput.vue      # Textarea + send/stop button, CLI-ready guard
│           │   ├── ChatMessage.vue    # Renders ContentBlock[] per message
│           │   ├── ToolUseCard.vue    # Collapsible tool execution/result card
│           │   └── ThinkingBlock.vue  # Collapsible extended thinking
│           └── common/
│               ├── BaseButton.vue     # variant: primary|secondary, size: sm|md|lg
│               ├── BaseModal.vue      # title, show prop, close emit, header/footer slots
│               ├── LoadingSpinner.vue # size: sm|md|lg
│               └── MarkdownRenderer.vue # content prop → sanitized HTML
│
└── server/                             # Python FastAPI Backend
    ├── pyproject.toml                  # Dependencies + hatchling build
    ├── config.py                       # Pydantic Settings (env-driven)
    ├── main.py                         # FastAPI app, lifespan, CORS, CLI detection, routers
    ├── models.py                       # Shared Pydantic models
    ├── exceptions.py                   # DashboardException hierarchy
    ├── .env.example
    ├── core/
    │   ├── claude_manager.py          # SDK wrapper: query(), session management, message translation
    │   ├── ws_manager.py              # WebSocket connection tracking + broadcast
    │   └── session_store.py           # SQLite CRUD for session metadata
    ├── features/
    │   ├── chat/
    │   │   ├── router.py              # WS /ws/chat endpoint
    │   │   ├── service.py             # Chat orchestration (create session → SDK → stream)
    │   │   └── models.py              # ChatSendPayload, SessionResumePayload, ChatInterruptPayload
    │   ├── sessions/
    │   │   ├── router.py              # REST CRUD /api/v1/sessions
    │   │   └── models.py              # SessionCreate, SessionFork
    │   ├── projects/
    │   │   ├── router.py              # File browse/read/write /api/v1/projects
    │   │   └── models.py              # FileNode, BrowseRequest, ReadFileRequest, etc.
    │   ├── git/
    │   │   ├── router.py              # Git ops /api/v1/git (status, commit, branch, diff, log, PR)
    │   │   └── models.py              # GitStatusResponse, CommitRequest, BranchInfo, etc.
    │   ├── config/
    │   │   └── router.py              # /api/v1/config (get/update config, list models/tools)
    │   └── deploy/
    │       └── router.py              # /api/v1/deploy (trigger + status polling)
    └── data/sessions/
        └── sessions.db                # SQLite database (auto-created)
```

## Commands

```bash
# Start both servers (recommended)
bash dev.sh

# Or start individually:
cd server && source .venv/bin/activate && uvicorn main:app --reload --port 8000
cd client && pnpm dev          # Port 5173, proxies /api and /ws to :8000

# Install
cd client && pnpm install
cd server && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"

# Type-check frontend
cd client && npx vue-tsc --noEmit

# Build frontend
cd client && pnpm build        # Output: client/dist/
```

## Architecture Overview

### Data Flow: Chat Message Round-Trip

```
User types in ChatInput
  → emit('send', text)
  → ChatView calls useChat().sendMessage(prompt)
  → chatStore.addUserMessage() + setStreaming(true)
  → useWebSocket.send({ type: 'chat.send', payload: { prompt, sessionId, projectDir, model, ... } })
  → WebSocket → FastAPI /ws/chat
  → features/chat/service.handle_chat_send()
  → claude_manager.send_message(prompt, options)
  → claude_code_sdk.query(prompt, ClaudeCodeOptions(...))
  → SDK spawns: claude --model X -p "prompt" --permission-mode Y --cwd Z ...
  → SDK yields: SystemMessage | AssistantMessage | ResultMessage
  → claude_manager._translate_message() → list of WS JSON dicts
  → ws_manager.send_json() per block → WebSocket
  → Client useWebSocket.onMessage() → chatStore.handleServerMessage()
  → Vue reactivity renders blocks: Text→Markdown, Thinking→collapsible, Tool→card
  → chat.result arrives → streaming=false, cost updated
```

### WebSocket Protocol

Single connection at `ws://localhost:8000/ws/chat`. All messages are typed JSON envelopes.

**Client → Server:**

| Type | Payload | Purpose |
|------|---------|---------|
| `chat.send` | `{ prompt, sessionId?, projectDir?, model?, permissionMode?, systemPrompt?, allowedTools?, maxTurns?, maxBudgetUsd? }` | Send a message |
| `session.resume` | `{ sessionId, prompt, forkSession? }` | Resume/fork a session |
| `chat.interrupt` | `{ session_id }` | Stop generation |
| `ping` | `{}` | Keep-alive (every 30s) |

**Server → Client:**

| Type | Payload | When |
|------|---------|------|
| `session.init` | `{ sessionId, subtype, data }` | New session created |
| `assistant.text` | `{ text, model }` | Text response block |
| `assistant.thinking` | `{ thinking }` | Extended thinking block |
| `tool.use` | `{ toolUseId, toolName, input }` | Tool invocation |
| `tool.result` | `{ toolUseId, content, isError }` | Tool execution result |
| `chat.result` | `{ subtype, durationMs, isError, numTurns, sessionId, totalCostUsd, usage, result }` | Chat complete |
| `chat.interrupted` | `{ sessionId, success }` | Interrupt acknowledged |
| `error` | `{ code, message }` | Error |

### REST API Endpoints

**CLI:**
- `GET  /api/v1/cli/status` → `CliStatus`
- `POST /api/v1/cli/refresh` → `CliStatus`

**Sessions:**
- `GET    /api/v1/sessions?limit=&offset=` → `{ sessions, total }`
- `POST   /api/v1/sessions` ← `SessionCreate` → `{ sessionId, status }`
- `GET    /api/v1/sessions/:id` → `SessionInfo`
- `DELETE /api/v1/sessions/:id` → `{ status }`
- `POST   /api/v1/sessions/:id/fork` ← `SessionFork` → `{ newSessionId, status }`

**Projects:**
- `POST /api/v1/projects/browse` ← `{ path, depth }` → `{ tree: FileNode[] }`
- `POST /api/v1/projects/read-file` ← `{ file_path, offset?, limit? }` → `{ content, totalLines }`
- `POST /api/v1/projects/write-file` ← `{ file_path, content }` → `{ status, bytesWritten }`
- `POST /api/v1/projects/validate-directory` ← `{ path }` → `{ valid, has_git, has_claude, has_package_json }`
- `GET  /api/v1/projects/directories` → `{ directories }`

**Git:**
- `GET  /api/v1/git/status?project_dir=` → `GitStatusResponse`
- `POST /api/v1/git/commit` ← `CommitRequest` → `CommitResponse`
- `GET  /api/v1/git/branches?project_dir=` → `{ branches, current }`
- `POST /api/v1/git/checkout` ← `CheckoutRequest` → `{ status, branch }`
- `GET  /api/v1/git/diff?project_dir=&staged=` → `{ diff }`
- `GET  /api/v1/git/log?project_dir=&limit=` → `{ commits }`
- `POST /api/v1/git/create-pr` ← `PRCreateRequest` → `{ prUrl, status }`

**Config:**
- `GET /api/v1/config` → full config
- `PUT /api/v1/config` ← config update → `{ status, config }`
- `GET /api/v1/config/models` → `{ models: ModelInfo[] }`
- `GET /api/v1/config/tools` → `{ tools: ToolInfo[] }`

**Deploy:**
- `POST /api/v1/deploy/trigger` ← `DeployRequest` → `{ deployId, status }`
- `GET  /api/v1/deploy/:id/status` → `{ status, logs, command }`

**Health:**
- `GET /health` → `HealthResponse`
- `GET /` → `{ name, version, status, cli_installed, cli_authenticated }`

## Claude Code SDK Integration

The backend uses `claude-code-sdk` which spawns the local `claude` CLI binary as a subprocess. No Anthropic API key is needed — it uses whatever authentication the CLI already has.

```python
from claude_code_sdk import ClaudeCodeOptions, query
from claude_code_sdk.types import (
    AssistantMessage, ResultMessage, SystemMessage,
    TextBlock, ThinkingBlock, ToolUseBlock, ToolResultBlock,
)

# query() is an async generator:
async for message in query(prompt=prompt, options=ClaudeCodeOptions(
    model="claude-sonnet-4-5-20250929",
    cwd="/path/to/project",
    permission_mode="acceptEdits",
    system_prompt="...",
    allowed_tools=["Read", "Write", "Bash"],
    max_turns=10,
    resume="session-id",  # To resume a previous session
)):
    # message is one of: SystemMessage, AssistantMessage, ResultMessage
    pass
```

**SDK message structure:**
- `AssistantMessage.content` = `list[TextBlock | ThinkingBlock | ToolUseBlock | ToolResultBlock]`
- `TextBlock` has `.text`
- `ThinkingBlock` has `.thinking`
- `ToolUseBlock` has `.id`, `.name`, `.input` (NOT `.tool_use_id` or `.tool_name`)
- `ToolResultBlock` has `.tool_use_id`, `.content`, `.is_error`
- `ResultMessage` has `.session_id`, `.total_cost_usd`, `.usage`, `.result`, `.num_turns`, `.duration_ms`, `.is_error`, `.subtype`

There are NO separate `ToolUseMessage` or `ToolResultMessage` types. Tool blocks are within `AssistantMessage.content`.

## Conventions

### Naming

| Scope | Convention | Example |
|-------|-----------|---------|
| Vue components | PascalCase `.vue` | `ChatContainer.vue`, `BaseButton.vue` |
| Pinia stores | `use{Name}Store` | `useChatStore`, `useSettingsStore` |
| Composables | `use{Name}` | `useChat`, `useWebSocket` |
| TS vars/functions | camelCase | `sendMessage`, `activeSessionId` |
| TS types/interfaces | PascalCase | `ChatMessage`, `SessionInfo` |
| Python vars/functions | snake_case | `send_message`, `session_id` |
| Python classes | PascalCase | `ClaudeManager`, `DashboardException` |
| API paths | kebab-case | `/api/v1/projects/read-file` |
| WS message types | dot.notation | `chat.send`, `assistant.text`, `tool.use` |
| CSS/Tailwind | Tailwind utility classes | `bg-surface-900`, `text-accent-400` |

### File Organization

**Server** — feature-based modules:
- `features/{name}/router.py` — FastAPI route handlers
- `features/{name}/models.py` — Pydantic request/response models
- `features/{name}/service.py` — Business logic (only `chat` has this)
- `core/` — Shared infrastructure (SDK wrapper, WS manager, session store)

**Client** — domain-based organization:
- `views/` — Routed page components (one per route)
- `components/{domain}/` — UI components grouped by feature
- `components/common/` — Shared base components
- `stores/` — Global state (one store per domain)
- `composables/` — Reusable logic (`use*.ts`)
- `services/` — REST API client wrappers
- `types/` — TypeScript interfaces (one file per domain)

### Patterns

**Pinia stores** use the Composition API style:
```ts
export const useExampleStore = defineStore('example', () => {
  const data = ref<Type>(initial)
  const derived = computed(() => ...)
  async function fetchData() { ... }
  return { data, derived, fetchData }
})
```

**Composables** encapsulate logic that crosses store boundaries:
```ts
export function useChat() {
  const chatStore = useChatStore()
  const { send } = useWebSocket()
  function sendMessage(prompt: string) { ... }
  return { sendMessage, ... }
}
```

**Error handling — server:**
```python
# Custom exception hierarchy (exceptions.py)
class DashboardException(Exception):       # Base, status 500
class SessionNotFoundError(DashboardException):  # 404, code SESSION_NOT_FOUND
class ProjectDirectoryError(DashboardException): # 400, code INVALID_DIRECTORY
class ClaudeSDKError(DashboardException):        # 502, code CLAUDE_SDK_ERROR

# Returned as: { "error": { "code": "...", "message": "..." } }
```

**Error handling — client:**
- `api.ts` throws on non-2xx, parses JSON error body
- Stores wrap API calls in try/catch with fallback defaults
- Components show error states from store data

### Tailwind v4 Theme

Uses `@theme` directive in `app.css` — no `tailwind.config.js`. Key tokens:

```
Surface palette (neutral grays):  surface-50 through surface-950
  Background: bg-surface-950 (near black)
  Cards/panels: bg-surface-900
  Borders: border-surface-800, border-surface-700
  Text: text-surface-100 (primary), text-surface-300 (secondary), text-surface-500 (muted)

Accent (blue):  accent-400, accent-500, accent-600
  Buttons: bg-accent-500 hover:bg-accent-600
  Focus rings: focus:border-accent-500
  Highlights: text-accent-400

Semantic:
  Success: success-500 (#22c55e) — connected states, CLI ready
  Warning: warning-500 (#f59e0b) — reconnecting, caution
  Error: error-500 (#ef4444) — disconnected, errors, stop button

Fonts:
  Sans: Inter, system-ui, sans-serif
  Mono: JetBrains Mono, Fira Code, monospace
```

## Configuration

### Server Environment (server/.env)

```bash
CLAUDE_CLI_PATH=            # Empty = auto-detect via PATH
DEFAULT_MODEL=claude-sonnet-4-5-20250929
DEFAULT_PERMISSION_MODE=acceptEdits
MAX_BUDGET_USD=5.0
ALLOWED_ORIGINS=["http://localhost:5173"]
SESSION_DATA_DIR=./data/sessions
LOG_LEVEL=DEBUG
```

### Client Environment (client/.env)

```bash
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### Vite Proxy (dev mode)

- `/api/*` → `http://localhost:8000` (REST)
- `/ws/*` → `ws://localhost:8000` (WebSocket)

No CORS issues in dev thanks to the proxy.

## Session Store Schema (SQLite)

```sql
CREATE TABLE sessions (
    session_id    TEXT PRIMARY KEY,
    project_dir   TEXT NOT NULL,
    model         TEXT NOT NULL DEFAULT 'claude-sonnet-4-5-20250929',
    permission_mode TEXT NOT NULL DEFAULT 'acceptEdits',
    created_at    TEXT NOT NULL,
    updated_at    TEXT NOT NULL,
    total_cost_usd REAL DEFAULT 0.0,
    total_turns   INTEGER DEFAULT 0,
    display_name  TEXT DEFAULT ''
);
```

## CLI Detection

On server startup (`main.py` lifespan), the backend:
1. Finds the `claude` binary via `CLAUDE_CLI_PATH` env or `shutil.which("claude")`
2. Runs `claude --version` to get version
3. Probes auth with `claude -p "respond with only the word OK" --max-turns 1 --output-format json`
4. Caches result in `_cli_status`; refreshable via `POST /api/v1/cli/refresh`

The frontend shows CLI status in:
- **AppHeader** — badge with shield icon (green=ready, red=not authed, grey=missing)
- **SettingsView** — full CLI section with path, version, refresh button
- **ChatContainer** — warning banner in empty state if CLI not ready
- **ChatInput** — disabled textarea/button if CLI not ready

## Key Dependencies

**Frontend (client/package.json):**
- `vue` 3.5, `vue-router` 4.5, `pinia` 2.3
- `tailwindcss` 4.0, `@tailwindcss/vite` 4.0
- `marked` 15 + `marked-highlight` 2.2 + `highlight.js` 11
- `dompurify` 3.2, `ansi-to-html` 0.7
- `lucide-vue-next` 0.474

**Backend (server/pyproject.toml):**
- `fastapi` 0.115, `uvicorn[standard]` 0.34
- `claude-code-sdk` 0.1.33
- `pydantic` 2.10, `pydantic-settings` 2.7
- `aiosqlite` 0.20, `aiofiles` 24.1
- `websockets` 14.0

## Gotchas & Notes

- **Tailwind v4**: No `tailwind.config.js`. Theme defined via `@theme` in `app.css`. Uses `@tailwindcss/vite` plugin.
- **marked v15**: Removed the `highlight` option. Must use `marked-highlight` package with `new Marked(markedHighlight({...}))`.
- **claude-code-sdk**: No `ToolUseMessage`/`ToolResultMessage` types. Tools are blocks inside `AssistantMessage.content`. Use `.name` and `.id` on `ToolUseBlock` (not `.tool_name`/`.tool_use_id`).
- **Python version**: `.python-version` says 3.12 but pyenv may resolve to 3.14. Both work.
- **pnpm**: Not pre-installed on all systems. `dev.sh` installs it if missing.
- **hatchling build**: `pyproject.toml` has `[tool.hatch.build.targets.wheel] packages = ["."]` because source files are at the server root, not in a sub-package.
