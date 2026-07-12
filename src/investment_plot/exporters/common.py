from __future__ import annotations

from pathlib import Path


def find_template(pattern: str, folders: list[Path]) -> Path | None:
    for folder in folders:
        if folder.exists():
            matches = sorted(folder.glob(pattern))
            if matches:
                return matches[0]
    return None
