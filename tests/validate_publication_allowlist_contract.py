from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_source_pack as guard


def main() -> None:
    payload = json.load(sys.stdin)
    manifest = json.dumps(
        payload["manifest"],
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    files = {
        item["path"]: base64.b64decode(item["base64"], validate=True)
        for item in payload["files"]
    }
    errors = guard.validate_allowlist(manifest, files, payload["public_paths"])
    print(json.dumps({"valid": not errors, "errors": errors}, separators=(",", ":")))


if __name__ == "__main__":
    main()
