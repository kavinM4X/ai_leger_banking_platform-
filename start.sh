#!/bin/bash

# Function to clean up background processes on Ctrl+C / exit
cleanup() {
    echo ""
    echo "Shutting down frontend and backend services..."
    kill $(jobs -p) 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=================================================="
echo "  Starting Ledger Banking AI Platform Services"
echo "=================================================="

# 1. Start FastAPI backend
echo "[1/2] Launching FastAPI Backend on http://0.0.0.0:5842 ..."
(cd "$ROOT_DIR/fastapi_server" && python3 -m uvicorn main:app --host 0.0.0.0 --port 5842 --reload) &

# 2. Start Vite frontend
echo "[2/2] Launching Vite Frontend on http://0.0.0.0:4201 ..."
(cd "$ROOT_DIR/client" && npm run dev) &

# Wait for both processes
wait
