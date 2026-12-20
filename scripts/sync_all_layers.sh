#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

for layer in "$HOME/Downloads/automata_etendu_full" "$HOME/Downloads/automata_etendu_mega" "$HOME/Downloads/automata_etendu_complet"; do
  if [ -d "$layer" ]; then
    echo "Syncing $layer ..."
    rsync -av "$layer/" .
  fi
done

pip install -e ".[dev]"
pytest -q
