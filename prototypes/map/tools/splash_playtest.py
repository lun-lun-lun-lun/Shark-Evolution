"""Plays a place with the game on the map and checks a splash on the tile sea (wiki/systems/water.md, Splashes and wakes).

    python tools/splash_playtest.py [window]     default Test1

Since 2026-11-24 a splash's foam is a mark in the water itself (OceanTiles.mark: tiles of the foam layer's pool that
stand on the water's own faces) and its mass is solid shapes made by code (Droplets: a crown, a bulge, a jet), where it
was a ring of lace and patches lying flat on the water and an upright card of spray. This throws splashes through
Studio's hooks (Workspace's DevSplash, DevSplashStyle, DevSplashStrength and DevSplashAge; the tiles' folder's MarkAge)
and checks: the mark is laid and no flat foam with it, the shapes stand and are the right way up, everything is given
back when the splash is over, a big shark's splash is a wide mark drawn by the tiles themselves with its heave on the
first level (Workspace's DevHeaveAge holds the heave at an age; the tiles' folder's NoHeave leaves it out), a splash
too far off for a mark falls back to the flat foam, a swimmer's wake is a ribbon on the sea's own tiles (a stand-in
swimmer, by the tiles' folder's WakeFrom and WakeTo), the shapes' pool is let go when idle and made again, and a real
shark dropped into the water leaves a mark. It reads what marks cost the sea's
script, and photographs a splash held at five ages from a chase camera and from above, and the shark's own.
Photographs go to shots/splash/. Play mode only: nothing in the place changes.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

SHOTS = os.path.join(ROOT, "shots", "splash")
PLAYER = 'game:GetService("Players").LocalPlayer'
TILES = 'workspace:FindFirstChild("OceanTiles")'

STATE = """
local player = game:GetService("Players").LocalPlayer
local tiles = workspace:FindFirstChild("OceanTiles")
local shapes = workspace:FindFirstChild("WaterShapes")
local foam = workspace:FindFirstChild("Foam")
local parts, standing, crowns, widest, tallest = 0, 0, 0, 0, 0
if shapes then
	for _, part in shapes:GetChildren() do
		parts += 1
		if part.LocalTransparencyModifier < 1 and part.Position.Y > -100 then
			standing += 1
			if part.Name == "SplashCrown" then
				crowns += 1
				widest = math.max(widest, part.Size.X)
				tallest = math.max(tallest, part.Size.Y)
			end
		end
	end
end
-- a mark's patches sit two studs over the sea (OceanConfig MARK_SORT_LIFT), the foam layer's one
local patches, patchesShown = 0, 0
if tiles then
	for _, part in tiles:GetChildren() do
		if string.find(part.Name, "^OceanFoam") and math.abs(part.Position.Y - 2) < 0.01 then
			patches += 1
			if part.LocalTransparencyModifier < 1 then
				patchesShown += 1
			end
		end
	end
end
-- flat foam on an anchor, within 90 studs of the spot being looked at: the shark's own comings and goings, far
-- from the camera, rightly leave some
local anchors = 0
if foam then
	for _, part in foam:GetChildren() do
		if part:IsA("BasePart") and part.Position.Y > -1000 then
			local dx, dz = part.Position.X - NEAR_X, part.Position.Z - NEAR_Z
			if dx * dx + dz * dz < 90 * 90 then
				anchors += 1
			end
		end
	end
end
local gui = player and player:FindFirstChild("PlayerGui")
return game:GetService("HttpService"):JSONEncode({
	drawn = player and player:GetAttribute("SeaDrawn"),
	quality = player and player:GetAttribute("QualityNow"),
	stats = tiles and tiles:GetAttribute("Stats") or "",
	shapes = shapes ~= nil,
	parts = parts,
	standing = standing,
	crowns = crowns,
	widest = widest,
	tallest = tallest,
	patches = patches,
	patchesShown = patchesShown,
	anchors = anchors,
})
"""

HUD_OFF = """
local gui = game:GetService("Players").LocalPlayer:FindFirstChild("PlayerGui")
if gui then
	for _, child in gui:GetChildren() do
		if child:IsA("ScreenGui") then
			child.Enabled = false
		end
	end
end
return "off"
"""

HOLD = """
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
pcall(function() RunService:UnbindFromRenderStep("SplashShot") end)
RunService:BindToRenderStep("SplashShot", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f))
end)
return "held"
"""
RELEASE = 'pcall(function() game:GetService("RunService"):UnbindFromRenderStep("SplashShot") end) return "released"'


def main() -> None:
    window = sys.argv[1] if len(sys.argv) > 1 else "Test1"
    os.makedirs(SHOTS, exist_ok=True)
    passed = failed = 0

    def check(name: str, ok: bool, detail="") -> None:
        nonlocal passed, failed
        passed += ok
        failed += not ok
        print("%s %s  (%s)" % ("PASS" if ok else "FAIL", name, detail), flush=True)

    with Studio(window) as s:
        print(s.play(True), flush=True)
        try:
            def state(near=(30.0, -30.0)) -> dict:
                text = s.run(STATE.replace("NEAR_X", "%f" % near[0]).replace("NEAR_Z", "%f" % near[1]), "Client")
                return json.loads(text[text.find("{"):text.rfind("}") + 1])

            def marks(st: dict) -> tuple[int, int]:
                m = re.search(r"marks (\d+)\+(\d+)", st.get("stats") or "")
                return (int(m.group(1)), int(m.group(2))) if m else (-1, -1)

            def cost(st: dict) -> float:
                m = re.search(r"ms ([0-9.]+)", st.get("stats") or "")
                return float(m.group(1)) if m else -1.0

            def heaved(st: dict) -> int:
                m = re.search(r"heaved (\d+)", st.get("stats") or "")
                return int(m.group(1)) if m else -1

            def hold(at, toward):
                s.run(HOLD % (tuple(at) + tuple(toward)), "Client")

            def throw(x: float, z: float, scale: float, style: int, age: float | None):
                held = ("%f" % age) if age is not None else "nil"
                s.run('workspace:SetAttribute("DevSplashAge", %s) %s:SetAttribute("MarkAge", %s) '
                      'workspace:SetAttribute("DevSplashStyle", %d) workspace:SetAttribute("DevSplashStrength", 0.85) '
                      'workspace:SetAttribute("DevSplash", Vector3.new(%f, %f, %f)) return "thrown"'
                      % (held, TILES, held, style, x, scale, z), "Client")

            def ages(age: float | None):
                held = ("%f" % age) if age is not None else "nil"
                s.run('workspace:SetAttribute("DevSplashAge", %s) %s:SetAttribute("MarkAge", %s) return "age"'
                      % (held, TILES, held if age is None else "%f" % (age * 1.6)), "Client")

            first = {}
            deadline = time.time() + 150
            while time.time() < deadline:
                try:
                    first = state()
                    if first.get("drawn") == "tiles" and "marks" in (first.get("stats") or ""):
                        break
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(1)
            check("the sea is the tile sea, and its readout counts marks", first.get("drawn") == "tiles"
                  and marks(first)[0] >= 0, first)
            s.run(HUD_OFF, "Client")
            # the shark out of the way, under the water, so only what the hooks throw splashes
            s.run('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(-60, -12, 80), '
                  'Vector3.new(-60, -12, -40)))' % PLAYER, "Client")
            time.sleep(2.5)

            x, z = 30.0, -30.0
            hold((x + 15, 9, z + 20), (x, 1, z))
            time.sleep(4)
            before = state()
            # (the shark's own arrival, before the tiles were the sea, can leave flat foam that takes six seconds to go)
            waited = time.time()
            while before.get("anchors") and time.time() - waited < 10:
                time.sleep(1)
                before = state()
            check("at rest there's no mark, no shape and no flat foam on the water",
                  marks(before) == (0, 0) and before.get("standing") == 0 and before.get("anchors") == 0, before)

            # One splash, held young: a mark in the water and a crown round a bulge.
            throw(x, z, 0.8, 2, 0.2)
            time.sleep(2.2)
            young = state()
            check("a splash near the camera lays a mark in the water", marks(young)[0] == 1 and young.get("patches", 0) >= 1
                  and young.get("patchesShown", 0) >= 1, young)
            check("and no flat foam with it", young.get("anchors") == 0, young)
            check("its mass is solid: a crown and a bulge standing, from a pool made by code",
                  young.get("shapes") and young.get("standing") == 2 and young.get("crowns") == 1
                  and young.get("parts", 0) >= 10, young)
            check("the crown is wider than it's tall", young.get("widest", 0) > young.get("tallest", 0) > 0.3, young)
            for view, at in (("chase", (x + 15, 9, z + 20)), ("above", (x + 3, 30, z + 7))):
                hold(at, (x, 1, z))
                for share in (0.08, 0.22, 0.4, 0.62, 0.85):
                    ages(share * 0.9 * 0.8 ** 0.5)
                    time.sleep(0.35)
                    s.shot(os.path.join(SHOTS, "held_%s_%.2f.png" % (view, share)))
            # Two more marks beside it, all held: what three cost.
            ages(0.3)
            throw(x + 24, z, 0.8, 3, 0.3)
            time.sleep(0.4)
            throw(x - 24, z, 0.8, 1, 0.3)
            time.sleep(4)
            three = state()
            check("three marks on the water", marks(three)[0] == 3, three.get("stats"))

            # Let go: the shapes sink, the marks thin away, and everything is the pool's again.
            ages(None)
            time.sleep(9)
            after = state()
            # (the same camera with them and without: the sea's own script time goes by the tiles in view)
            print("the sea's script: %.3f ms a frame with three marks (%d patches), %.3f with none, Studio on this PC"
                  % (cost(three), marks(three)[1], cost(after)), flush=True)
            check("when it's over, the marks' tiles and the shapes are given back",
                  marks(after) == (0, 0) and after.get("patches") == 0 and after.get("standing") == 0, after)

            # A big shark's flop: its foam is too wide for patches, so the tiles draw it with their own foam, and the
            # first level draws its heave (a dent that rebounds, and a ring running out). Held a second and a half in,
            # with the ring out over the tiles, for what the heave costs the sea's script.
            hold((x + 40, 16, z + 52), (x, 0, z))
            time.sleep(1.5)
            calm = state()
            s.run('workspace:SetAttribute("DevHeaveAge", 1.5) return "held"', "Client")
            throw(x, z, 3.0, 3, 0.3)
            time.sleep(4)
            big = state()
            check("a big shark's splash is a wide mark: the tiles' own foam, with no patches and no flat foam",
                  marks(big) == (1, 0) and big.get("anchors") == 0, big)
            check("and the first level's tiles draw its heave", heaved(big) > heaved(calm) + 50,
                  "%d tiles written with it" % (heaved(big) - heaved(calm)))
            s.run('%s:SetAttribute("NoHeave", true) return "off"' % TILES, "Client")
            time.sleep(4)
            flat = state()
            check("the tiles' NoHeave leaves it out", abs(heaved(flat) - heaved(state())) == 0, heaved(flat))
            print("the sea's script: %.3f ms a frame with a big heave on the water, %.3f with it left out, Studio on this PC"
                  % (cost(big), cost(flat)), flush=True)
            s.run('%s:SetAttribute("NoHeave", nil) workspace:SetAttribute("DevHeaveAge", nil) return "let go"' % TILES,
                  "Client")
            ages(None)
            time.sleep(11)
            gone = state()
            check("and it's all gone when it's over", marks(gone) == (0, 0) and gone.get("standing") == 0, gone)
            hold((x + 3, 30, z + 7), (x, 1, z))
            time.sleep(1)

            # A swimmer's wake: a stand-in crossing the surface at 60 studs a second leaves a ribbon of foam on the
            # sea's own tiles, which is gone when it has faded.
            s.run('%s:SetAttribute("WakeFrom", Vector3.new(%f, 5, %f)) %s:SetAttribute("WakeTo", Vector3.new(%f, 60, %f)) '
                  'return "off"' % (TILES, x - 40, z - 30, TILES, x + 40, z + 20), "Client")
            time.sleep(1.2)
            for i in range(3):
                s.shot(os.path.join(SHOTS, "wake_%d.png" % i))
            wake = state()
            laid = s.run('return tostring(%s:GetAttribute("WakeLaid"))' % TILES, "Client").strip().split()[-1]
            check("a swimmer's wake is a ribbon on the sea's own tiles", laid == "true" and marks(wake)[1] >= 2
                  and wake.get("patchesShown", 0) >= 1, "%s; %s" % (laid, wake.get("stats")))
            time.sleep(6)
            faded = state()
            check("and its tiles are given back when it has faded", marks(faded) == (0, 0) and faded.get("patches") == 0,
                  faded.get("stats"))

            # A splash too far off for a mark has the flat foam, as before.
            throw(x + 260, z - 200, 0.8, 2, None)
            time.sleep(1.5)
            far = state((x + 260, z - 200))
            check("a splash too far off for a mark falls back to foam on an anchor",
                  marks(far)[0] == 0 and far.get("anchors", 0) >= 1, far)
            time.sleep(7)

            # The shapes' pool is let go when idle and made again when the next splash asks.
            s.run('workspace:SetAttribute("DevShapeIdle", 2) return "set"', "Client")
            time.sleep(4)
            idle = state()
            check("idle, the shapes' pool is destroyed", not idle.get("shapes") and idle.get("parts") == 0, idle)
            s.run('workspace:SetAttribute("DevShapeIdle", nil) return "cleared"', "Client")
            throw(x, z, 0.8, 2, 0.2)
            time.sleep(2)
            again = state()
            check("and made again for the next splash", again.get("shapes") and again.get("standing") == 2, again)
            ages(None)
            time.sleep(1)

            # A real shark, dropped from the air by its own camera: a mark where it lands.
            s.run(RELEASE, "Client")
            s.run('%s:SetAttribute("DevTeleportCommand", CFrame.lookAt(Vector3.new(0, 22, -20), '
                  'Vector3.new(0, 22, -200)))' % PLAYER, "Client")
            landed = {}
            most = 0
            began = time.time()
            shot = 0
            while time.time() - began < 6:
                if shot < 8:
                    s.shot(os.path.join(SHOTS, "shark_%d.png" % shot))
                    shot += 1
                landed = state((0.0, -20.0))
                most = max(most, marks(landed)[0])
            check("a shark dropped into the water leaves a mark, not flat foam", most >= 1 and landed.get("anchors") == 0,
                  "%d marks at the most; %s" % (most, landed))

            console = s.console()
            errors = [line for line in console.splitlines()
                      if ("error" in line.lower() or "Stack Begin" in line) and "Failed to load" not in line]
            check("no script errors in the output", not errors, errors[:6])
        finally:
            print(s.play(False), flush=True)

    print("\n%d passed, %d failed" % (passed, failed))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
