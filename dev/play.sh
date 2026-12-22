#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p outputs
nohup python3 dev/play.py </dev/null >outputs/play.log 2>&1 &
sleep 1
if ! curl -fsS http://127.0.0.1:8173/ready | grep -qx MackejFM; then
  cat outputs/play.log >&2
  exit 1
fi
if [[ -z "${CODESPACE_NAME:-}" ]]; then echo http://127.0.0.1:8173/; exit 0; fi
echo "https://${CODESPACE_NAME}-8173.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}/"
