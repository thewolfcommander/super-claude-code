#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVER_DIR="$ROOT_DIR/server"
CLIENT_DIR="$ROOT_DIR/client"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

cleanup() {
  echo -e "\n${YELLOW}Shutting down...${NC}"
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
  wait $BACKEND_PID $FRONTEND_PID 2>/dev/null
  echo -e "${GREEN}Done.${NC}"
  exit 0
}

trap cleanup SIGINT SIGTERM

# --- Check prerequisites ---
echo -e "${CYAN}Checking prerequisites...${NC}"

if ! command -v node &>/dev/null; then
  echo -e "${RED}Node.js not found. Install it first.${NC}" && exit 1
fi

if ! command -v pnpm &>/dev/null; then
  echo -e "${YELLOW}pnpm not found, installing...${NC}"
  npm install -g pnpm
fi

if ! command -v python3 &>/dev/null; then
  echo -e "${RED}Python 3 not found. Install it first.${NC}" && exit 1
fi

# --- Setup backend venv if needed ---
if [ ! -d "$SERVER_DIR/.venv" ]; then
  echo -e "${YELLOW}Creating Python venv...${NC}"
  python3 -m venv "$SERVER_DIR/.venv"
  source "$SERVER_DIR/.venv/bin/activate"
  pip install -q fastapi "uvicorn[standard]" pydantic pydantic-settings python-dotenv \
    aiosqlite aiofiles websockets python-multipart claude-code-sdk
else
  source "$SERVER_DIR/.venv/bin/activate"
fi

# --- Install frontend deps if needed ---
if [ ! -d "$CLIENT_DIR/node_modules" ]; then
  echo -e "${YELLOW}Installing frontend dependencies...${NC}"
  (cd "$CLIENT_DIR" && pnpm install)
fi

# --- Start servers ---
echo -e "${GREEN}Starting backend on :8000 ...${NC}"
(cd "$SERVER_DIR" && uvicorn main:app --reload --host 0.0.0.0 --port 8000) &
BACKEND_PID=$!

echo -e "${GREEN}Starting frontend on :5173 ...${NC}"
(cd "$CLIENT_DIR" && pnpm dev) &
FRONTEND_PID=$!

echo -e "\n${CYAN}========================================${NC}"
echo -e "${CYAN}  Dashboard:  http://localhost:5173${NC}"
echo -e "${CYAN}  API:        http://localhost:8000${NC}"
if command -v code-server &>/dev/null; then
  echo -e "${CYAN}  VS Code:    http://localhost:8443${NC}"
fi
echo -e "${CYAN}  Press Ctrl+C to stop all servers${NC}"
echo -e "${CYAN}========================================${NC}\n"

wait
