#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

MODE="build"
if [[ $# -gt 0 && "$1" == "overleaf" ]]; then
  MODE="overleaf"
  shift
fi

RAW_SOURCE=${1:-"my_cv.md"}
if [[ "$RAW_SOURCE" != /* ]]; then
  RAW_SOURCE="$ROOT_DIR/$RAW_SOURCE"
fi
SOURCE_MD=$(python3 - "$RAW_SOURCE" <<'PY'
import pathlib
import sys

path = pathlib.Path(sys.argv[1]).expanduser().resolve()
print(path)
PY
)

if [[ "$MODE" == "overleaf" ]]; then
  python3 "$ROOT_DIR/scripts/build_cv.py" --export-overleaf "$SOURCE_MD"
  echo "Overleaf bundle available at $ROOT_DIR/output/overleaf_bundle.zip"
  exit 0
fi

python3 "$ROOT_DIR/scripts/build_cv.py" "$SOURCE_MD"

xelatex -interaction=nonstopmode -halt-on-error -output-directory "$ROOT_DIR/build" "$ROOT_DIR/build/human_cv.tex" >/dev/null
xelatex -interaction=nonstopmode -halt-on-error -output-directory "$ROOT_DIR/build" "$ROOT_DIR/build/human_cv.tex" >/dev/null

pdflatex -interaction=nonstopmode -halt-on-error -output-directory "$ROOT_DIR/build" "$ROOT_DIR/build/ats_cv.tex" >/dev/null

NAME=$(awk -F': ' '/^Name:/{print $2; exit}' "$SOURCE_MD" || true)
if [[ -z "$NAME" ]]; then
  NAME=$(python3 - "$SOURCE_MD" <<'PY'
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
name = ""
with path.open(encoding="utf-8") as handle:
    for line in handle:
        if line.startswith("# "):
            name = line[2:].strip()
            break
print(name)
PY
)
fi
SAFE_NAME=$(printf '%s' "$NAME" | tr '[:space:]' '_' | tr -cd '[:alnum:]_')
[[ -n "$SAFE_NAME" ]] || SAFE_NAME="cv"

cp "$ROOT_DIR/build/human_cv.pdf" "$ROOT_DIR/output/${SAFE_NAME}_human.pdf"
cp "$ROOT_DIR/build/ats_cv.pdf" "$ROOT_DIR/output/${SAFE_NAME}_ats.pdf"

echo "Generated PDFs:"
echo "  $ROOT_DIR/output/${SAFE_NAME}_human.pdf"
echo "  $ROOT_DIR/output/${SAFE_NAME}_ats.pdf"
