#!/bin/zsh
cd "$(dirname "$0")"
PORT=8765
if ! lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
  python3 server.py &
  sleep 0.6
fi
open "http://127.0.0.1:$PORT"
wait
