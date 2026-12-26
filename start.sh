#!/usr/bin/env bash
# Start the school portal on macOS / Linux:  bash start.sh
cd "$(dirname "$0")"
PY=python3; command -v python3 >/dev/null || PY=python
mkdir -p ~/.streamlit
[ -f ~/.streamlit/credentials.toml ] || printf '[general]\nemail = ""\n' > ~/.streamlit/credentials.toml
$PY -m pip install -r requirements.txt && $PY -m streamlit run app.py
