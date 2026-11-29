#!/usr/bin/env python3
"""Serve the generated export over loopback for Playwright E2E checks."""
from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORT_ROOT = ROOT / "out"


class StaticExportHandler(SimpleHTTPRequestHandler):
    def send_error(
        self,
        code: int,
        message: str | None = None,
        explain: str | None = None,
    ) -> None:
        if code != 404:
            super().send_error(code, message, explain)
            return

        error_page = Path(self.directory or ".") / "404.html"
        try:
            body = error_page.read_bytes()
        except OSError:
            super().send_error(code, message, explain)
            return

        self.send_response(404, message)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="out")
    parser.add_argument("--port", type=int, default=4173)
    args = parser.parse_args()

    candidate = Path(args.directory)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    try:
        export_root = candidate.resolve(strict=True)
    except OSError:
        parser.error("static export directory is unavailable")

    if export_root != EXPORT_ROOT.resolve(strict=False) or not export_root.is_dir():
        parser.error("server accepts only the generated out directory")
    if not 1024 <= args.port <= 65535:
        parser.error("port must be between 1024 and 65535")

    handler = partial(StaticExportHandler, directory=str(export_root))
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
