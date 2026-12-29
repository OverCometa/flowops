#!/bin/sh
cd "$(dirname "$0")" || exit 1
export PYTHONUTF8=1
if command -v python3.12 >/dev/null; then exec python3.12 INICIAR.py --personal; else exec python3 INICIAR.py --personal; fi
