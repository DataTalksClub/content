from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

EXCEPTIONS_PATH = Path("migration/podcast-release-date-exceptions.json")
# Exact metadata blobs for 28 already-published undated episodes from content
# main 6be512e. Match the production importer's pin.
EXCEPTIONS_SHA256 = "84dd2eb925f92eaf05fd088288b86163c899a1d230d1fa24b83f88e8d836abcb"


def load_release_date_exceptions(root: Path) -> dict[str, str]:
    path = root / EXCEPTIONS_PATH
    if not path.is_file():
        return {}
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXCEPTIONS_SHA256:
        raise ValueError(f"{path}: podcast release date exceptions differ from the pinned contract")
    return json.loads(raw)


def validate_release_date(
    root: Path, path: Path, metadata: dict, exceptions: dict[str, str]
) -> None:
    value = metadata.get("dateadded")
    if type(value) is date:
        return
    if isinstance(value, str):
        try:
            if date.fromisoformat(value).isoformat() == value:
                return
        except ValueError:
            pass
    if "dateadded" not in metadata:
        expected = exceptions.get(path.relative_to(root).as_posix())
        if expected is not None:
            raw = path.read_bytes().replace(b"\r\n", b"\n")
            if hashlib.sha256(raw).hexdigest() == expected:
                return
    raise ValueError(f"{path}: dateadded must be the verified publication date (YYYY-MM-DD)")
