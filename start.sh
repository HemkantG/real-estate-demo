#!/bin/bash
# ============================================================
# LuxeEstates AI — Complete Startup Script
# ============================================================

set -e

BOLD='\033[1m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BOLD}${BLUE}"
echo "╔══════════════════════════════════════════════╗"
echo "║     🏠 LuxeEstates AI — Exhibition Demo      ║"
echo "║    Conversational Property Matching Agent     ║"
echo "╚══════════════════════════════════════════════╝"
echo -e "${NC}"

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

# ── Step 1: Check Ollama ──────────────────────────────
echo -e "\n${YELLOW}[1/5]${NC} Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo -e "  ${GREEN}✓${NC} Ollama found"
    # Check if llama3.2 model exists
    if ollama list 2>/dev/null | grep -q "llama3.2"; then
        echo -e "  ${GREEN}✓${NC} llama3.2 model available"
    else
        echo -e "  ${YELLOW}⚠${NC} Pulling llama3.2 model (this may take a few minutes)..."
        ollama pull llama3.2
    fi
    # Ensure Ollama is running
    if ! curl -s http://localhost:11434/api/tags &>/dev/null; then
        echo -e "  ${YELLOW}⚠${NC} Starting Ollama..."
        ollama serve &>/dev/null &
        sleep 3
    fi
    echo -e "  ${GREEN}✓${NC} Ollama running"
else
    echo -e "  ${RED}✗${NC} Ollama not found. Install from https://ollama.ai"
    echo -e "  ${YELLOW}→${NC} Agent will fall back to limited mode"
fi

# ── Step 2: Python Backend Setup ──────────────────────
echo -e "\n${YELLOW}[2/5]${NC} Setting up Python backend..."
cd "$ROOT_DIR/packages/backend"

if [ ! -d "venv" ]; then
    echo -e "  Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
echo -e "  Installing dependencies..."
pip install -q -r requirements.txt 2>/dev/null
echo -e "  ${GREEN}✓${NC} Backend dependencies installed"

cd "$ROOT_DIR"

# ── Step 3: Frontend Setup ────────────────────────────
echo -e "\n${YELLOW}[3/5]${NC} Setting up frontend..."
cd "$ROOT_DIR/packages/frontend"

if [ ! -d "node_modules" ]; then
    echo -e "  Installing npm packages..."
    npm install --silent 2>/dev/null
fi
echo -e "  ${GREEN}✓${NC} Frontend dependencies installed"

cd "$ROOT_DIR"

# ── Step 4: Start Backend ─────────────────────────────
echo -e "\n${YELLOW}[4/5]${NC} Starting backend server..."
cd "$ROOT_DIR/packages/backend"
source venv/bin/activate

# Kill any existing backend process
lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo -e "  ${GREEN}✓${NC} Backend starting on http://localhost:8000 (PID: $BACKEND_PID)"

cd "$ROOT_DIR"

# ── Step 5: Start Frontend ────────────────────────────
echo -e "\n${YELLOW}[5/5]${NC} Starting frontend..."
cd "$ROOT_DIR/packages/frontend"

# Kill any existing frontend process
lsof -ti:3000 2>/dev/null | xargs kill -9 2>/dev/null || true

npm run dev &
FRONTEND_PID=$!
echo -e "  ${GREEN}✓${NC} Frontend starting on http://localhost:3000 (PID: $FRONTEND_PID)"

cd "$ROOT_DIR"

# ── Done ──────────────────────────────────────────────
echo -e "\n${BOLD}${GREEN}"
echo "╔══════════════════════════════════════════════╗"
echo "║           🚀 All Systems Online!             ║"
echo "╠══════════════════════════════════════════════╣"
echo "║                                              ║"
echo "║  🌐 App:       http://localhost:3000         ║"
echo "║  📡 API:       http://localhost:8000         ║"
echo "║  📊 Dashboard: http://localhost:3000/dashboard║"
echo "║  📖 API Docs:  http://localhost:8000/docs    ║"
echo "║                                              ║"
echo "║  Press Ctrl+C to stop all services           ║"
echo "╚══════════════════════════════════════════════╝"
echo -e "${NC}"

# Cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✓ All services stopped${NC}"
}
trap cleanup EXIT INT TERM

# Wait
wait
