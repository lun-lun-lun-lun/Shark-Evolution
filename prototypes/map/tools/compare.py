"""Says which of the game's and the map's scripts in the open Studio place differ from the files on disk. It only
reads: nothing in the place changes. Run it before installing (game.py, game_scripts.py, install.py) to see what an
install would change, and after to see that everything matches. It also prints Workspace's attributes and streaming
settings (which no installer sets) and any script tabs open in the editor.

    SE_STUDIO_NAME=Test1 python prototypes/map/tools/compare.py           the game's scripts and the map's
    SE_STUDIO_NAME=Test1 python prototypes/map/tools/compare.py --diff    and the lines that differ, for each that does
    SE_STUDIO_NAME=Test1 python prototypes/map/tools/compare.py --put-map then gives each of the MAP's scripts that
                                                                          differs the files' text (edit mode only)

--put-map is for a change to a few of the map's or the water's scripts: install.py puts the whole map's scripts and
data in again, and game_scripts.py only the game's. It sets Source on scripts the place already has, and nothing else.

A place can hold a script the files never had: Test1's Hud went back to an old copy twice in a day (2026-11-13), most
likely from a script tab left open in Studio. So what differs is listed by name, to be told apart from what's meant
to change, and --diff prints the place's own lines for each.

Each script is compared by its length and a hash of its text, worked out in the place and here, so the answer is a
few KB whatever the scripts' size. With --diff a script that differs is fetched in pieces (one reply from Studio's
MCP cuts off near 78 KB).
"""
from __future__ import annotations

import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import game  # noqa: E402
import install  # noqa: E402
from studio import Studio  # noqa: E402

CHUNK = 30000
# Workspace's streaming settings, reported beside its attributes.
STREAMING = ["StreamingEnabled", "StreamingTargetRadius", "StreamingMinRadius", "StreamOutBehavior",
             "StreamingIntegrityMode", "ModelStreamingBehavior"]


def text_hash(text: str) -> int:
    h = 0
    for byte in text.encode("utf-8"):
        h = (h * 31 + byte) % 4294967296
    return h


MAP_PATHS: set[str] = set()


def wanted() -> list[tuple[str, str]]:
    """(path in the place, source on disk) for every script the installers put in."""
    out: list[tuple[str, str]] = []
    for parent, name, _cls, source in game.wanted():
        if source is not None:
            out.append((parent + "." + name, source))
    for parent, name, _cls, file in install.TREE:
        if file:
            with open(os.path.normpath(os.path.join(ROOT, file)), encoding="utf-8") as f:
                out.append((parent + "." + name, f.read()))
            MAP_PATHS.add(parent + "." + name)
    return out


def main(argv: list[str]):
    rows = wanted()
    lines = [
        install.FIND,
        "local out = {}",
        "local function sum(path)",
        "\tlocal inst = find(path)",
        '\tif not inst or not inst:IsA("LuaSourceContainer") then',
        '\t\ttable.insert(out, path .. " missing")',
        "\t\treturn",
        "\tend",
        "\tlocal source = inst.Source",
        "\tlocal h = 0",
        "\tfor i = 1, #source do",
        "\t\th = (h * 31 + string.byte(source, i)) % 4294967296",
        "\tend",
        '\ttable.insert(out, path .. " " .. #source .. " " .. h)',
        "end",
    ]
    for path, _ in rows:
        lines.append("sum(%r)" % path)
    lines += [
        "local attributes = {}",
        "for name in workspace:GetAttributes() do table.insert(attributes, name) end",
        "table.sort(attributes)",
        'table.insert(out, "ATTRIBUTES " .. table.concat(attributes, ","))',
        'local ok, docs = pcall(function() return game:GetService("ScriptEditorService"):GetScriptDocuments() end)',
        "local open = {}",
        "if ok then for _, doc in docs do",
        "\tlocal fine, script = pcall(function() return doc:GetScript() end)",
        "\tif fine and script then table.insert(open, script.Name) end",
        "end end",
        'table.insert(out, "TABS " .. table.concat(open, ","))',
        "local streaming = {}",
        "for _, name in { " + ", ".join('"%s"' % n for n in STREAMING) + " } do",
        "	local fine, value = pcall(function() return (workspace :: any)[name] end)",
        '	local text = if fine then string.gsub(tostring(value), "^Enum%.%w+%.", "") else "?"',
        '	table.insert(streaming, name .. "=" .. text)',
        "end",
        'table.insert(out, "STREAMING " .. table.concat(streaming, ","))',
        'return table.concat(out, "\\n")',
    ]
    same, differs, missing = 0, [], []
    with Studio() as s:
        state = s.state()
        reply = s.run("\n".join(lines))
        found: dict[str, tuple[int, int]] = {}
        for line in reply.splitlines():
            words = line.strip().split(" ")
            if words[0] == "ATTRIBUTES":
                print("Workspace's attributes: " + (" ".join(words[1:]) or "none"))
            elif words[0] == "TABS":
                print("script tabs open in the editor: " + (" ".join(words[1:]) or "none"))
            elif words[0] == "STREAMING":
                # What decides how much of the map a client holds (wiki/systems/rendering.md, Streaming): no installer
                # sets these, so a place keeps whatever it was made with, and a drift from the decided values shows here.
                print("Workspace's streaming: " + " ".join(words[1:]).replace(",", ", "))
            elif len(words) == 2 and words[1] == "missing":
                missing.append(words[0])
            elif len(words) == 3 and words[1].isdigit():
                found[words[0]] = (int(words[1]), int(words[2]))
        for path, source in rows:
            if path in missing:
                continue
            if path not in found:
                print("no answer for " + path)
                continue
            length, h = found[path]
            if length == len(source.encode("utf-8")) and h == text_hash(source):
                same += 1
            else:
                differs.append((path, source))
        print("%d of %d scripts match the files; %d differ, %d missing (%s)"
              % (same, len(rows), len(differs), len(missing), "play mode" if "Play" in state else "edit mode"))
        for path in missing:
            print("  missing  " + path)
        for path, source in differs:
            print("  differs  " + path)
            if "--diff" in argv:
                theirs = ""
                at = 1
                while True:
                    piece = s.run(install.FIND + "\nreturn string.sub(find(%r).Source, %d, %d)" % (path, at, at + CHUNK - 1))
                    theirs += piece
                    if len(piece.encode("utf-8")) < CHUNK:
                        break
                    at += CHUNK
                shown = 0
                for line in difflib.unified_diff(theirs.splitlines(), source.splitlines(), "the place", "the files",
                                                 lineterm="", n=0):
                    if line.startswith(("-", "+")) and not line.startswith(("---", "+++")):
                        print("      " + line[:200])
                        shown += 1
                        if shown >= 60:
                            print("      (more)")
                            break
        if "--put-map" in argv:
            if "Play" in state:
                raise SystemExit("the place is in play mode: nothing was put in")
            put = [(path, source) for path, source in differs if path in MAP_PATHS]
            for path, source in put:
                code = "\n".join([
                    install.FIND,
                    "local inst = find(%r)" % path,
                    "inst.Source = " + install.long_string(source),
                    "return #inst.Source .. ' characters'",
                ])
                print("  put      " + path + ": " + s.run(code).strip()[-40:])
            if not put:
                print("  none of the map's scripts differs")
            differs = [(path, source) for path, source in differs if path not in MAP_PATHS]
    return 0 if not differs and not missing else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.exit(main(sys.argv[1:]))
