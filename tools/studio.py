"""Talks to Roblox Studio through its built-in MCP server (StudioMCP.exe), the same server the
project's agents use to run code, take screenshots and upload images.

    python tools/studio.py state
    python tools/studio.py run builder/SomeScript.luau [Edit|Server|Client]
    python tools/studio.py shot shots/name.png  cx cy cz  lx ly lz

Studio picks the instance whose name contains STUDIO_NAME (default "SharkEvolution", the place tools/playtest.py opens); set the environment
variable SE_STUDIO_NAME to aim at another open place.
"""
from __future__ import annotations

import base64
import functools
import glob
import http.server
import json
import os
import queue
import socketserver
import subprocess
import sys
import threading
import time

ROBLOX = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox")
STUDIO_NAME = os.environ.get("SE_STUDIO_NAME", "SharkEvolution")
PICK_WAIT = 15  # seconds to wait for the named window to show up


def script_errors(console: str) -> list[str]:
    """The errors in Studio's output, from any script: the message before each stack, and any line that says it's an
    error. An infinite yield prints a stack too, and it stops a script just as an error does."""
    lines = console.splitlines()
    found: list[str] = []
    for i, line in enumerate(lines):
        if "Stack Begin" in line:
            message = lines[i - 1] if i > 0 else line
        elif ("error" in line.lower() or "attempt to" in line) and "rbxassetid" not in line:
            message = line
        else:
            continue
        if message not in found:
            found.append(message)
    return found


def find_exe() -> str:
    candidates = glob.glob(os.path.join(ROBLOX, "Versions", "*", "StudioMCP.exe"))
    if not candidates:
        raise SystemExit("StudioMCP.exe not found under " + ROBLOX)
    return max(candidates, key=os.path.getmtime)


class Studio:
    """One StudioMCP.exe process, speaking MCP over stdio (one JSON message per line)."""

    def __init__(self, name: str = STUDIO_NAME):
        self.proc = subprocess.Popen(
            [find_exe()], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        self.inbox: queue.Queue = queue.Queue()
        self.next_id = 1
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._drain_stderr, daemon=True).start()
        self._request("initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "shark-evolution-tools", "version": "1"},
        })
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.studio_id = self._pick(name)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.terminate()
        except Exception:
            pass

    def _read(self):
        for line in self.proc.stdout:
            line = line.strip()
            if line:
                try:
                    self.inbox.put(json.loads(line))
                except json.JSONDecodeError:
                    pass

    def _drain_stderr(self):
        for _ in self.proc.stderr:
            pass

    def _send(self, message: dict):
        self.proc.stdin.write((json.dumps(message) + "\n").encode())
        self.proc.stdin.flush()

    def _request(self, method: str, params: dict | None = None, timeout: float = 900) -> dict:
        rid = self.next_id
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            message["params"] = params
        self._send(message)
        deadline = time.time() + timeout
        while True:
            remaining = deadline - time.time()
            if remaining <= 0:
                raise TimeoutError(method)
            reply = self.inbox.get(timeout=remaining)
            if reply.get("id") == rid:
                return reply

    def call(self, tool: str, args: dict | None = None, timeout: float = 900) -> dict:
        args = dict(args or {})
        if tool != "list_roblox_studios":
            args.setdefault("studio_id", self.studio_id)
        reply = self._request("tools/call", {"name": tool, "arguments": args}, timeout)
        if "error" in reply:
            raise RuntimeError(json.dumps(reply["error"]))
        return reply["result"]

    def text(self, tool: str, args: dict | None = None, timeout: float = 900) -> str:
        result = self.call(tool, args, timeout)
        return "\n".join(p.get("text", "") for p in result.get("content", []) if p.get("type") == "text")

    def _pick(self, name: str) -> str:
        """Waits for the window asked for: open windows take a few seconds to show up after connecting. It never
        settles for another window, because these tools can overwrite a place's scripts."""
        deadline = time.time() + PICK_WAIT
        while True:
            studios = json.loads(self.text("list_roblox_studios"))["studios"]
            for studio in studios:
                if studio.get("name") and name.lower() in studio["name"].lower():
                    return studio["id"]
            if time.time() >= deadline:
                raise SystemExit("No Studio instance named like %r: %r" % (name, studios))
            time.sleep(1)

    # Helpers -------------------------------------------------------------------------------

    def run(self, code: str, datamodel: str = "Edit", timeout: float = 900) -> str:
        return self.text("execute_luau", {"code": code, "datamodel_type": datamodel}, timeout)

    def state(self) -> str:
        return self.text("get_studio_state")

    def play(self, start: bool) -> str:
        return self.text("start_stop_play", {"is_start": start})

    def console(self) -> str:
        return self.text("get_console_output")

    def shot(self, path: str, camera=None, look=None, timeout: float = 300) -> str:
        args = {"capture_id": "Shot_%d" % int(time.time() * 1000)}
        if camera is not None:
            args["camera_position"] = [float(v) for v in camera]
            args["look_at_position"] = [float(v) for v in look]
        result = self.call("screen_capture", args, timeout)
        for part in result.get("content", []):
            if part.get("type") == "image":
                os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(base64.b64decode(part["data"]))
                return path
        raise RuntimeError("no image: " + json.dumps(result)[:500])

    def upload_images(self, folder: str, names: list[str]) -> dict[str, str]:
        """Serves `folder` on a local port just long enough for Studio to upload `names`.
        Returns {name: "rbxassetid://..."}."""
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=folder)
        handler.log_message = lambda *a, **k: None  # type: ignore[attr-defined]
        with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
            port = httpd.server_address[1]
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            try:
                urls = ["http://127.0.0.1:%d/%s" % (port, n) for n in names]
                mapping = json.loads(self.text("upload_image", {"imagePaths": urls}, timeout=900))
            finally:
                httpd.shutdown()
        out = {}
        for url, asset in mapping.items():
            out[url.rsplit("/", 1)[-1]] = asset
        return out


MCP = Studio

# With SE_OFFLINE set, every tool that asks for Studio gets a ree session instead (tools/offline.py): the same calls,
# answered by the whole game running with no Studio.
if os.environ.get("SE_OFFLINE"):
    from offline import Offline as Studio  # type: ignore[assignment]  # noqa: E402,F811


def main(argv: list[str]):
    command = argv[1] if len(argv) > 1 else "state"
    with Studio() as studio:
        if command == "state":
            print(studio.state())
        elif command == "run":
            code = open(argv[2], encoding="utf-8").read()
            print(studio.run(code, argv[3] if len(argv) > 3 else "Edit"))
        elif command == "shot":
            nums = [float(v) for v in argv[3:9]]
            print(studio.shot(argv[2], nums[:3], nums[3:]))
        elif command == "console":
            print(studio.console()[-6000:])
        elif command == "play":
            print(studio.play(argv[2] == "start"))
        else:
            raise SystemExit("unknown command " + command)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
