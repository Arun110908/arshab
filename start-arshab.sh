#!/bin/zsh
set -e

PROJECT="/Users/arun/Downloads/arshab-project"

# Backend start
cd "$PROJECT/backend"
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# Frontend start
cd "$PROJECT/frontend"
npm run dev -- --host 127.0.0.1 --port 5173 &
FRONTEND_PID=$!

# Ctrl+C press panna rendu server-um clean-ah stop aagum
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

# 2 seconds wait panni browser-la open pannu
sleep 2
open "http://127.0.0.1:5173"

echo "ARSHAB running: http://127.0.0.1:5173 (Stop panna Ctrl+C press pannu)"
wait
