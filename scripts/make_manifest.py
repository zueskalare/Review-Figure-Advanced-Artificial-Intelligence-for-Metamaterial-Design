#!/usr/bin/env python3
"""Regenerate release checksums after intentionally changing distributed files."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", "outputs", ".venv", "__pycache__", ".ipynb_checkpoints"}
records = []
for path in sorted(ROOT.rglob("*")):
    rel = path.relative_to(ROOT)
    if not path.is_file() or any(x in EXCLUDED for x in rel.parts) or path.name in {"file_manifest.json", ".DS_Store"}:
        continue
    records.append({"path": rel.as_posix(), "bytes": path.stat().st_size,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
(ROOT / "results/file_manifest.json").write_text(json.dumps({"algorithm": "sha256", "files": records}, indent=2) + "\n")
print(f"Wrote {len(records)} checksums.")
