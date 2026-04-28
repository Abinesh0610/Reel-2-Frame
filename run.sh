#!/bin/bash
# ─────────────────────────────────────────────────────────────
#  run.sh  —  Activate venv and run the frame extractor
#  Usage:
#    bash run.sh                        # 2 fps, jpg (default)
#    bash run.sh --fps 5                # 5 fps
#    bash run.sh --fps 10 --format png  # Waymo-grade, lossless
#    bash run.sh --every_n_sec 2        # 1 frame every 2 seconds
# ─────────────────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
PYTHON="$VENV_DIR/bin/python"

# Create venv if it doesn't exist
if [ ! -f "$PYTHON" ]; then
    echo "🔧  Virtual environment not found. Creating it..."
    python3 -m venv "$VENV_DIR"
    echo "📦  Installing dependencies..."
    "$VENV_DIR/bin/pip" install --quiet -r "$SCRIPT_DIR/requirements.txt"
    echo "✅  Setup complete!"
    echo ""
fi

# Run extractor with all passed arguments
echo "🚀  Starting frame extractor..."
"$PYTHON" "$SCRIPT_DIR/extract_frames.py" "$@"
