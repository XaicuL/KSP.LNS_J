#!/bin/zsh
set -e
cd "$(dirname "$0")/aerospace-simulation"
export PYTHONPATH="$PWD/src"
exec "$PWD/.venv/bin/python" -m aerosim.craftcheck_gui
