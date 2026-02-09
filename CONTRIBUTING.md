# Contributing to Claude Code Dashboard

Thank you for your interest in contributing! This guide will help you get started.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/<your-username>/great-ai-agency-project.git`
3. Create a branch: `git checkout -b feature/your-feature`
4. Set up the development environment (see [README.md](README.md#manual-setup))

## Development Workflow

1. Make your changes
2. Test locally by running both servers (`bash dev.sh`)
3. Type-check the frontend: `cd client && npx vue-tsc --noEmit`
4. Lint the backend: `cd server && ruff check .`
5. Commit with a clear message describing what and why
6. Push to your fork and open a pull request

## Code Style

### Frontend (TypeScript / Vue)

- Vue components use `<script setup lang="ts">` with Composition API
- Pinia stores use the setup function pattern (`defineStore('name', () => { ... })`)
- Types go in `client/src/types/` (one file per domain)
- Services go in `client/src/services/` (thin API wrappers)
- Use Tailwind utility classes; theme tokens are defined in `client/src/app.css`

### Backend (Python)

- Follow PEP 8 conventions; enforced via Ruff
- Feature modules live in `server/features/{name}/` with `router.py` and `models.py`
- Use Pydantic models for all request/response schemas
- Use `async`/`await` throughout

### Naming Conventions

| Scope | Convention | Example |
|-------|-----------|---------|
| Vue components | PascalCase | `ChatContainer.vue` |
| Pinia stores | `use{Name}Store` | `useChatStore` |
| TS types | PascalCase | `SessionInfo` |
| Python functions | snake_case | `send_message` |
| API paths | kebab-case | `/api/v1/read-file` |
| WS message types | dot.notation | `chat.send` |

## Pull Requests

- Keep PRs focused on a single change
- Include a clear description of what changed and why
- Reference any related issues
- Ensure the frontend type-checks and builds without errors
- Add tests for new backend endpoints when possible

## Reporting Issues

- Use [GitHub Issues](https://github.com/dreamyhook/great-ai-agency-project/issues)
- Include steps to reproduce, expected behavior, and actual behavior
- Mention your OS, Node.js version, Python version, and Claude CLI version

## Architecture Reference

See [CLAUDE.md](CLAUDE.md) for the full architecture documentation, including WebSocket protocol, REST API endpoints, SDK integration, and conventions.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
