#!/usr/bin/env bash
# Compatibility entry point; API keys stay in the environment or .env.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if command -v node >/dev/null 2>&1 && node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 18 ? 0 : 1)' >/dev/null 2>&1; then
  exec node "$SCRIPT_DIR/generate_image.mjs" "$@"
elif command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
  exec python3 "$SCRIPT_DIR/generate_image.py" "$@"
fi
echo "[router] No Node or Python found; using fal/OpenRouter shell support. Direct OpenAI requires Node >= 18 or Python >= 3.10." >&2
exec bash "$SCRIPT_DIR/generate_image_legacy.sh" "$@"
