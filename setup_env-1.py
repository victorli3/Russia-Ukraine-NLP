# scripts/setup_env.py
import shutil, sys
from pathlib import Path

TEMPLATE = Path(__file__).parent / "env.template"
DEST     = Path(__file__).parent / "env"

if DEST.exists():
    print("⚡ env already exists; nothing to do.")
    sys.exit(0)

shutil.copy(TEMPLATE, DEST)
print(f"✅  Created {DEST}. Edit it with your API key, then rerun your command.")
