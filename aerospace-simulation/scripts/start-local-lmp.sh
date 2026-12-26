#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT/multiplayer/LMPServer"
exec "$ROOT/multiplayer/dotnet/dotnet" "$ROOT/multiplayer/LMPServer/Server.dll"
