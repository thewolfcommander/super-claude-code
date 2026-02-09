# Claude Code Dashboard

## Project Structure
- Monorepo: `/client` (Vue 3 + Tailwind v4) and `/server` (Python FastAPI)
- Frontend: Vue 3 Composition API, Pinia stores, TypeScript
- Backend: FastAPI + claude-agent-sdk, feature-based module structure

## Conventions
- Frontend components: PascalCase `.vue` files
- Backend modules: snake_case `.py` files
- Each backend feature: `router.py`, `service.py`, `models.py`
- Composables: `use<Name>.ts` pattern
- Stores: Pinia with Composition API (`defineStore` with setup function)
- Types: separate `.ts` files in `types/` directory

## Commands
- Frontend dev: `cd client && pnpm dev`
- Backend dev: `cd server && uvicorn main:app --reload`
- Install frontend: `cd client && pnpm install`
- Install backend: `cd server && pip install -e ".[dev]"`
