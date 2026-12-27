#!/usr/bin/env bash
# Download benchmark data into ./data (gitignored). Only GitHub hosts are used,
# because HuggingFace and Google Drive are blocked in the sandbox.
# Usage: bash scripts/fetch_datasets.sh [locomo|beam|all]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$ROOT/data"
mkdir -p "$DATA"
what="${1:-all}"

fetch_repo() {  # $1 = owner/repo, $2 = target dir name
  local tmp; tmp="$(mktemp -d)"
  curl -sL -f -m 900 -o "$tmp/r.tgz" "https://codeload.github.com/$1/tar.gz/refs/heads/main"
  tar xzf "$tmp/r.tgz" -C "$tmp"
  rm -rf "$DATA/$2"; mv "$tmp"/*-main "$DATA/$2"; rm -rf "$tmp"
  echo "fetched $1 -> data/$2"
}

case "$what" in
  locomo) fetch_repo snap-research/locomo locomo ;;
  beam)   fetch_repo mohammadtavakoli78/BEAM beam ;;
  all)    fetch_repo snap-research/locomo locomo; fetch_repo mohammadtavakoli78/BEAM beam ;;
  *) echo "unknown dataset: $what"; exit 1 ;;
esac
# LongMemEval is NOT on GitHub; its JSON lives on HuggingFace (blocked here).
# Run it from a Kaggle notebook with internet on, or see research/DATASETS.md.
