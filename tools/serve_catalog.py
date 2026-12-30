#!/usr/bin/env python3
"""Zero-dependency local HTTP server for Kawakib's interactive HTML5 Catalog + 3D GLB Viewer.

Usage:
  python3 tools/serve_catalog.py            # serves http://127.0.0.1:8765/docs/catalog.html
  python3 tools/serve_catalog.py --port 9000
"""
import argparse
import functools
import http.server
import os
import webbrowser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    url = f"http://127.0.0.1:{args.port}/docs/catalog.html"
    print(f"Serving Kawakib Catalog & 3D GLB Viewer at {url}  (Ctrl+C to stop)")
    if not args.no_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler).serve_forever()


if __name__ == "__main__":
    main()
