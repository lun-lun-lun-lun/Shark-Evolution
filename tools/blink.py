"""Compiles net.blink with the pinned Blink (rokit.toml) and puts the guard in front of the server's decoder.

    python tools/blink.py          regenerate src/server/Net/Blink.luau, src/client/Net/Blink.luau and
                                   src/server/Net/NetFrames.luau from net.blink
    python tools/blink.py check    fail if those files differ from a fresh compile (tools/check.sh runs this)

Blink 0.18's server decodes every client packet in its own OnServerEvent handler, with no size check (Blink issue
#45), so D5 and wiki/systems/networking.md require a size and rate check before it decodes anything. The stock
compiler has no hook for that, so this script adds one call at the top of each receive handler:

    if not NetGuard.allow(Player, Buffer, Instances, <reliable>) then return end

and writes NetFrames.luau: each client-to-server event's id and its size after the id byte, read off the generated
readers, which NetGuard walks packets by. Client-to-server events must have a fixed size; anything else, or any
change in the generated code's shape, fails here rather than slipping past the guard. Nothing else is changed.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "net.blink")
SERVER = os.path.join(ROOT, "src", "server", "Net", "Blink.luau")
CLIENT = os.path.join(ROOT, "src", "client", "Net", "Blink.luau")
FRAMES = os.path.join(ROOT, "src", "server", "Net", "NetFrames.luau")
SCRATCH = os.path.join(ROOT, ".cache", "blink")
BLINK = os.path.join(os.path.expanduser("~"), ".rokit", "bin", "blink.exe" if os.name == "nt" else "blink")

HANDLER = "{name}.OnServerEvent:Connect(function(Player: Player, Buffer: buffer, Instances: {{Instance}})\n"
GUARD = "\tif not NetGuard.allow(Player, Buffer, Instances, {reliable}) then return end\n"
REQUIRE_AFTER = 'local RunService = game:GetService("RunService")\n'
REQUIRE = "local NetGuard = require(script.Parent.NetGuard) -- added by tools/blink.py\n"
NOTE = "-- Patched by tools/blink.py: NetGuard checks every client packet before this decodes it.\n"


def compile_into(folder: str) -> tuple[str, str]:
    """Compiles net.blink into folder; returns the server and client sources."""
    os.makedirs(folder, exist_ok=True)
    with open(SOURCE, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r'option ServerOutput = "[^"]*"', 'option ServerOutput = "out/Server.luau"', text)
    text = re.sub(r'option ClientOutput = "[^"]*"', 'option ClientOutput = "out/Client.luau"', text)
    path = os.path.join(folder, "net.blink")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # From the repository root, so Rokit runs the version rokit.toml pins.
    result = subprocess.run([BLINK, os.path.relpath(path, ROOT), "-y", "-q"], cwd=ROOT, capture_output=True, text=True)
    server, client = os.path.join(folder, "out", "Server.luau"), os.path.join(folder, "out", "Client.luau")
    if result.returncode != 0 or not os.path.exists(server) or not os.path.exists(client):
        raise SystemExit("blink failed:\n" + result.stdout + result.stderr)
    with open(server, encoding="utf-8") as f, open(client, encoding="utf-8") as g:
        return f.read(), g.read()


def once(text: str, needle: str) -> int:
    count = text.count(needle)
    if count != 1:
        raise SystemExit("expected %r once in the generated server, found it %d times" % (needle.strip(), count))
    return text.index(needle)


def patch(server: str) -> str:
    if not server.startswith("--!strict\n"):
        raise SystemExit("the generated server doesn't start with --!strict")
    server = server.replace("-- This file is not meant to be edited\n", "-- This file is not meant to be edited\n" + NOTE, 1)
    at = once(server, REQUIRE_AFTER) + len(REQUIRE_AFTER)
    server = server[:at] + REQUIRE + server[at:]
    for name, reliable in (("Reliable", "true"), ("Unreliable", "false")):
        handler = HANDLER.format(name=name)
        at = once(server, handler) + len(handler)
        server = server[:at] + GUARD.format(reliable=reliable) + server[at:]
    return server


def handler_body(server: str, name: str) -> str:
    start = once(server, HANDLER.format(name=name))
    end = server.index("\nend)\n", start)
    return server[start:end]


def frames(server: str) -> list[tuple[int, str, int]]:
    """Each client-to-server event's (id, name, size after the id byte), from the generated readers."""
    if re.search(r"Index == \d+", handler_body(server, "Unreliable")):
        raise SystemExit("an unreliable client-to-server event: NetGuard only walks reliable ones")
    out = []
    for match in re.finditer(r"if Index == (\d+) then\n[^\n]*SerdesFunctions\.ReadEVENT_(\w+)\(\)", handler_body(server, "Reliable")):
        index, name = int(match.group(1)), match.group(2)
        start = once(server, "function SerdesFunctions.ReadEVENT_%s()" % name)
        body = server[start : server.index("\nend\n", start)]
        if re.search(r"Read\(Length|readstring|buffer\.create|\bfor\b|\bwhile\b|Instances", body):
            raise SystemExit("client-to-server event %s isn't fixed-size; NetGuard can't check it" % name)
        size = sum(int(n) for n in re.findall(r"-- Read BLOCK: (\d+) bytes", body))
        out.append((index, name, size))
    if not out:
        raise SystemExit("found no client-to-server events in the generated server")
    return out


def frames_module(table: list[tuple[int, str, int]]) -> str:
    lines = [
        "--!strict",
        "-- Generated by tools/blink.py from net.blink; don't edit, regenerate. Each client-to-server event's id on the",
        "-- wire, its name, and its size in bytes after the id byte, for NetGuard to walk packets by.",
        "",
        "return {",
    ]
    for index, name, size in table:
        lines.append('\t[%d] = { name = "%s", size = %d },' % (index, name, size))
    lines.append("} :: { [number]: { name: string, size: number } }")
    return "\n".join(lines) + "\n"


def build(folder: str) -> dict[str, str]:
    server, client = compile_into(folder)
    server = patch(server)
    return {SERVER: server, CLIENT: client, FRAMES: frames_module(frames(server))}


def main(argv: list[str]):
    outputs = build(SCRATCH)
    if argv[:1] == ["check"]:
        stale = []
        for path, text in outputs.items():
            if not os.path.exists(path):
                stale.append(path)
                continue
            with open(path, encoding="utf-8") as f:
                if f.read() != text:
                    stale.append(path)
        shutil.rmtree(SCRATCH, ignore_errors=True)
        if stale:
            print("blink: out of date, run python tools/blink.py: " + ", ".join(os.path.relpath(p, ROOT) for p in stale))
            sys.exit(1)
        print("blink: up to date")
        return
    for path, text in outputs.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", os.path.relpath(path, ROOT))
    shutil.rmtree(SCRATCH, ignore_errors=True)


if __name__ == "__main__":
    main(sys.argv[1:])
