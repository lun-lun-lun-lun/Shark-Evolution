"""Tries new fish colour maps in Roblox with NOTHING uploaded (AGENTS.md "Uploading to Roblox").

It plays the open place and gives each fish mesh in ReplicatedStorage.FishMeshes, in this client only, its colour map from disk: the map is put for
the moment in Studio's own content folder (removed afterwards), and the game's own FishLooks then draws from those meshes. It only works while a
model's UVs are the ones of its uploaded mesh, which a palette change leaves alone. None of it is saved or leaves this machine, and it lasts only as
long as the play session.

    python tools/fish_local.py shots sardine tuna ...    spawns each ahead of your shark and shoots it to tools/shots/fish/
    python tools/fish_local.py play sardine tuna ...     the same, then stays connected so you can swim among them and eat them yourself
    python tools/fish_local.py play                      every small fish whose colours were changed for the water (FISH below)

SE_STUDIO_NAME picks the Studio window, whose scripts have to be current (prototypes/map/tools/game.py). The jellyfish loses its SurfaceAppearance
here, so it shows the colour map but no glow, and other players would see none of it.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from eat_playtest import Driver, payload, wait_until  # noqa: E402
from parts_local import content_textures  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

MODELS = os.path.join(ROOT, "art", "models")
SHOTS = os.path.join(HERE, "shots", "fish")
FISH = ["shrimp-swarm", "hermit-crab", "jellyfish", "pufferfish", "reef-fish", "sardine", "tuna", "squid"]

APPLY = r"""
local RS = game:GetService("ReplicatedStorage")
local H = game:GetService("HttpService")
local maps = H:JSONDecode([==[%s]==])
local folder = RS:FindFirstChild("FishMeshes")
local done = {}
for name, texture in maps do
	local mesh = folder and folder:FindFirstChild(name)
	local part = mesh and (if mesh:IsA("BasePart") then mesh else mesh:FindFirstChildWhichIsA("BasePart", true))
	if part then
		-- A SurfaceAppearance (the jellyfish's, for its glow) would hide the part's own texture.
		for _, child in part:GetChildren() do
			if child:IsA("SurfaceAppearance") then
				child:Destroy()
			end
		end
		part.TextureContent = Content.fromUri("rbxasset://textures/" .. texture)
		-- FishLooks rebuilds its pools when a mesh comes or goes.
		mesh.Parent = nil
		mesh.Parent = folder
		table.insert(done, name)
	end
end
return H:JSONEncode({ done = done })
"""


def main(argv: list[str]):
    mode = argv[0] if argv else "shots"
    names = argv[1:] or FISH
    textures = content_textures()
    copied = []
    texture_of = {}
    for name in names:
        # Named for its contents: Studio keeps a texture by its path for a while.
        source = os.path.join(MODELS, name, "build", name + "_color.png")
        with open(source, "rb") as f:
            digest = hashlib.sha1(f.read()).hexdigest()[:10]
        texture_of[name] = "se_fish_%s_%s.png" % (name, digest)
        target = os.path.join(textures, texture_of[name])
        shutil.copyfile(source, target)
        copied.append(target)
    os.makedirs(SHOTS, exist_ok=True)
    try:
        with Studio() as s:
            d = Driver(s)
            print(s.play(True), flush=True)
            try:
                me = wait_until(lambda: (lambda m: m if m.get("Length") and m.get("EatClass") else None)(d.mine()), 40, 1)
                d.user_id = me["userId"]
                applied = payload(s.run(APPLY % json.dumps(texture_of), "Client")) or {}
                print("new colours on:", ", ".join(sorted(applied.get("done", []))), flush=True)
                time.sleep(0.5)
                for name in names:
                    d.spawn(name + " 1")
                    time.sleep(0.4)
                    if mode == "shots":
                        time.sleep(1)
                        print(s.shot(os.path.join(SHOTS, "local_%s.png" % name)), flush=True)
                        d.spawn("clear")
                        time.sleep(0.3)
                if mode == "play":
                    print("Ready: nothing was uploaded. Play in the Studio window, and stop play there when you're done.", flush=True)
                    while "Edit" not in s.state().split("Current Studio Mode:")[-1].splitlines()[0]:
                        time.sleep(5)
                print("script errors:", script_errors(s.console())[:6], flush=True)
            finally:
                print(s.play(False), flush=True)
    finally:
        for path in copied:
            if os.path.exists(path):
                os.remove(path)
        print("removed %d temporary textures from Studio's content folder" % len(copied), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv[1:])
