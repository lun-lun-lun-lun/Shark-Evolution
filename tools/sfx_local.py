"""Plays the game's sound effects and music in Studio with NOTHING uploaded (AGENTS.md "Uploading to Roblox").

The banks that prototypes/sfx/build_banks.py writes go for the moment into Studio's own content folder, and Workspace's
SfxLocal attribute tells the game's sound player (src/client/Sfx) to play them from there, as rbxasset://sounds/...
None of it leaves this machine, and other players, or a phone, hear nothing until a bank is uploaded at the developer's
yes and its id written into src/shared/Sfx/SfxIds.luau.

    python tools/sfx_local.py on       copies the banks in and turns SfxLocal on (edit mode; save the place to keep it)
    python tools/sfx_local.py check    plays the place and checks every bank loads, is as long as it should be, and that
                                       a take played as a region starts where it should and stops at its end
    python tools/sfx_local.py play     the same, then stays in play mode so you can listen; stop play in Studio when done
    python tools/sfx_local.py off      takes the copies out and turns SfxLocal off

SE_STUDIO_NAME picks the Studio window (default SharkEvolution).
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from parts_local import content_textures  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

BANKS = os.path.join(ROOT, "prototypes", "sfx", "out", "banks")
MUSIC = os.path.join(ROOT, "prototypes", "music", "out", "game")  # prototypes/music/build_game.py; the music reads SfxLocal too

PROBE = r"""
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local wanted = HttpService:JSONDecode([==[%s]==])
local out = {}
for _, b in wanted do
	local s = Instance.new("Sound")
	s.SoundId = "rbxasset://sounds/" .. b.file
	s.Volume = 0
	s.Parent = SoundService
	local t0 = os.clock()
	while not s.IsLoaded and os.clock() - t0 < 8 do
		task.wait()
	end
	local r = { file = b.file, loaded = s.IsLoaded, loadMs = math.floor((os.clock() - t0) * 1000), length = s.TimeLength }
	if s.IsLoaded and b.length then
		s.PlaybackRegionsEnabled = true
		s.PlaybackRegion = NumberRange.new(b.at, b.at + b.length)
		s.TimePosition = b.at
		local p0 = os.clock()
		s:Play()
		task.wait()
		r.firstPos = s.TimePosition
		while s.IsPlaying and os.clock() - p0 < b.length + 2 do
			task.wait()
		end
		r.playedMs = math.floor((os.clock() - p0) * 1000)
		r.endPos = s.TimePosition
		r.stopped = not s.IsPlaying
	end
	s:Destroy()
	table.insert(out, r)
end
local voices = SoundService:FindFirstChild("SharkSfxVoices")
return HttpService:JSONEncode({ probes = out, counts = voices and voices:GetAttributes() or {} })
"""


def sounds_folder() -> str:
    return os.path.join(os.path.dirname(content_textures()), "sounds")


def banks() -> list[str]:
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(BANKS, "se_sfx_*.ogg")))
    if not files:
        raise SystemExit("no banks: run prototypes/sfx/build_banks.py first")
    return files


def music() -> list[str]:
    """The music's files, if prototypes/music/build_game.py has made them."""
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(MUSIC, "se_music_*.ogg")))


def regions() -> list[dict]:
    """One take from each bank, for the probe: the builder's banks.json says the same as SfxBank.luau."""
    data = json.load(open(os.path.join(BANKS, "banks.json"), encoding="utf-8"))
    picked: dict[str, dict] = {}
    for effect in data["effects"].values():
        bank = effect["bank"]
        if bank not in picked:
            take = effect["takes"][-1]
            picked[bank] = {"file": data["banks"][bank]["file"], "at": take["at"], "length": take["length"]}
    return list(picked.values())


def set_attribute(on: bool) -> None:
    with Studio() as s:
        print(s.run('workspace:SetAttribute("SfxLocal", %s) return "SfxLocal " .. tostring(workspace:GetAttribute("SfxLocal"))'
                    % ("true" if on else "nil")))


def main(argv: list[str]) -> None:
    mode = argv[0] if argv else "check"
    target = sounds_folder()
    if mode == "on":
        os.makedirs(target, exist_ok=True)
        for old in glob.glob(os.path.join(target, "se_sfx_*.ogg")) + glob.glob(os.path.join(target, "se_music_*.ogg")):
            os.remove(old)
        for name in banks():
            shutil.copyfile(os.path.join(BANKS, name), os.path.join(target, name))
        for name in music():
            shutil.copyfile(os.path.join(MUSIC, name), os.path.join(target, name))
        print("copied %d banks and %d music files into %s" % (len(banks()), len(music()), target))
        set_attribute(True)
    elif mode == "off":
        gone = glob.glob(os.path.join(target, "se_sfx_*.ogg")) + glob.glob(os.path.join(target, "se_music_*.ogg"))
        for old in gone:
            os.remove(old)
        print("removed %d banks from Studio's content folder" % len(gone))
        set_attribute(False)
    elif mode in ("check", "play"):
        with Studio() as s:
            print(s.play(True), flush=True)
            try:
                time.sleep(6)
                raw = s.run(PROBE % json.dumps(regions()), "Client")
                start = raw.find("{")
                result = json.loads(raw[start:]) if start >= 0 else {}
                bad = 0
                for r in result.get("probes", []):
                    ok = r.get("loaded") and (r.get("stopped", True))
                    bad += 0 if ok else 1
                    print("%-4s %-44s loaded %-5s in %4d ms  %6.2f s  first %s  played %s ms  ends %s" % (
                        "ok" if ok else "BAD", r["file"], r.get("loaded"), r.get("loadMs", -1), r.get("length", 0),
                        r.get("firstPos"), r.get("playedMs"), r.get("endPos")), flush=True)
                counts = result.get("counts", {})
                if counts:
                    print("effects played so far:", ", ".join("%s %s" % kv for kv in sorted(counts.items())))
                if mode == "play":
                    print("Ready: nothing was uploaded. Play in the Studio window, and stop play there when you're done.", flush=True)
                    while "Edit" not in s.state().split("Current Studio Mode:")[-1].splitlines()[0]:
                        time.sleep(5)
                print("script errors:", script_errors(s.console())[:8], flush=True)
                if bad:
                    raise SystemExit("%d banks failed" % bad)
            finally:
                print(s.play(False), flush=True)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
