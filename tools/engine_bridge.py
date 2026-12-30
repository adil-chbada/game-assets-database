#!/usr/bin/env python3
"""Live "Send to Engine" Local HTTP/WebSocket Bridge (#4).

Listens on http://127.0.0.1:8766 (CORS enabled for https://game-assets-database.vercel.app
and local catalog.html). When you click "Send to Engine" in the browser, it:
  1. Logs and queues the requested model IDs for any connected Godot / Unity / VS Code client
  2. If --target <project_dir> is configured, automatically runs take.py to import
     the assets directly into your active game project!

Usage:
  python3 tools/engine_bridge.py [--port 8766] [--target /path/to/my_godot_game] [--format godot|threejs|unity|r3f]
"""
import argparse
import http.server
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TAKE = os.path.join(ROOT, "library_tools", "take.py")
QUEUE: list[dict] = []


def make_handler(target_dir: str, fmt: str):
    class BridgeHandler(http.server.BaseHTTPRequestHandler):
        def _cors(self, code: int = 200):
            self.send_response(code)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Content-Type", "application/json")
            self.end_headers()

        def do_OPTIONS(self):
            self._cors(204)

        def do_GET(self):
            if self.path.startswith("/health"):
                self._cors(200)
                self.wfile.write(json.dumps({"ok": True, "bridge": "kawakib-engine-bridge-2.0", "target": target_dir, "format": fmt, "queued": len(QUEUE)}).encode())
            elif self.path.startswith("/poll"):
                self._cors(200)
                items = list(QUEUE)
                QUEUE.clear()
                self.wfile.write(json.dumps({"items": items}).encode())
            else:
                self._cors(404)
                self.wfile.write(b'{"error":"not_found"}')

        def do_POST(self):
            if not self.path.startswith("/send"):
                self._cors(404)
                return
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            ids = body.get("ids", [])
            req_fmt = body.get("format", fmt)
            QUEUE.append({"ids": ids, "format": req_fmt})
            imported = False
            detail = "Queued for connected engine plugin"
            if target_dir and ids:
                cmd = [sys.executable, TAKE, target_dir]
                if req_fmt != "godot":
                    cmd += ["--format", req_fmt]
                cmd += ids
                r = subprocess.run(cmd, capture_output=True, text=True)
                imported = (r.returncode == 0)
                detail = (r.stdout or r.stderr).strip()[-300:]
            self._cors(200)
            self.wfile.write(json.dumps({"ok": True, "ids": ids, "imported": imported, "detail": detail}).encode())

        def log_message(self, fmt_s, *args):
            print(f"[EngineBridge] {fmt_s % args}")

    return BridgeHandler


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--target", default="", help="Optional active Godot/Unity/R3F project folder for instant auto-import")
    ap.add_argument("--format", default="godot", choices=["godot", "glb", "threejs", "r3f", "unity", "unreal", "blender"])
    args = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(args.target, args.format))
    print(f"Kawakib Engine Bridge listening on http://127.0.0.1:{args.port} (target={args.target or 'poll-only'}, format={args.format})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
