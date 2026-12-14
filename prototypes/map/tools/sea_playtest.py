"""Plays a place with the game on the map and checks its sea (wiki/systems/water.md, The sea).

    python tools/sea_playtest.py [window]     default Test1

The sea is the sunlit tile sea by itself, with no button: the server bakes the wave field and sets Workspace's SeaKind
to "ride", and the client draws the tiles (the player's SeaDrawn says "tiles"). It checks that, the see-through sea at
the HUD's 20%, the opaque depth sheets under it, opaque at 0, a graphics change through every quality level leaving the
swell patch out of sight, the whitecaps' foam layer, where it's see-through by each tile vertex's alpha (near the camera
over the map, not past the map's edge, not from high up, and fading out where it ends), the ripple frames playing all
32 once warmed up and each staying for the same number of frames drawn, and the fallback a client that can't make the tiles uses: in Studio, Workspace's DevSeaPatch draws
the swell patch from the same waves. Photographs go to shots/sea/. Play mode only: nothing in the place changes.
Until 2026-11-12 this was sea_swap_playtest.py, for the sea swap.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

SHOTS = os.path.join(ROOT, "shots", "sea")

CLIENT_STATE = """
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local gui = player and player:FindFirstChild("PlayerGui")
local tiles = workspace:FindFirstChild("OceanTiles")
local placed = 0
local foamParts = 0
local foamPlaced = 0
-- The most see-through a placed tile is (the player's SeaTransparency makes them a little see-through themselves).
local tileTransparency = -1
if tiles then
	for _, part in tiles:GetChildren() do
		if string.find(part.Name, "^OceanFoam") then
			foamParts += 1
			if part.Position.Y > -1000 then
				foamPlaced += 1
			end
		elseif part.Position.Y > -1000 then
			placed += 1
			if string.find(part.Name, "^OceanTile") then
				tileTransparency = math.max(tileTransparency, part.Transparency)
			end
		end
	end
end
local surface = workspace:FindFirstChild("WaterSurface")
local hidden, parts, sheetsHidden = 0, 0, 0
-- Depth sheets showing, opaque and see-through: under a see-through tile sea, only the opaque ones.
local opaqueShown, clearShown = 0, 0
if surface then
	for _, part in surface:GetDescendants() do
		if part:IsA("BasePart") then
			parts += 1
			if part.LocalTransparencyModifier >= 1 then
				hidden += 1
				-- The depth sheets are away whenever the camera is under the surface, whichever sea is on.
				if string.find(part.Name, "Sheet") then
					sheetsHidden += 1
				end
			elseif string.find(part.Name, "Sheet") then
				if part.Transparency > 0 then
					clearShown += 1
				else
					opaqueShown += 1
				end
			end
		end
	end
end
-- The sea paint on the patch: a Texture shows whatever its part's LocalTransparencyModifier, so it's taken away.
local paints = 0
if surface then
	for _, d in surface:GetDescendants() do
		if d:IsA("Texture") and d.Name == "SeaPaint" then
			paints += 1
		end
	end
end
local override = game:GetService("MaterialService"):GetBaseMaterialOverride(Enum.Material.Salt)
return game:GetService("HttpService"):JSONEncode({
	kind = workspace:GetAttribute("SeaKind"),
	drawn = player and player:GetAttribute("SeaDrawn"),
	swapGui = gui ~= nil and gui:FindFirstChild("SeaSwap") ~= nil,
	tiles = tiles and (#tiles:GetChildren() - foamParts) or 0,
	placed = placed,
	foamParts = foamParts,
	foamPlaced = foamPlaced,
	surfaceParts = parts,
	surfaceHidden = hidden,
	sheetsHidden = sheetsHidden,
	opaqueShown = opaqueShown,
	clearShown = clearShown,
	tileTransparency = tileTransparency,
	sea = player and player:GetAttribute("SeaTransparency"),
	quality = player and player:GetAttribute("QualityNow"),
	paints = paints,
	override = override,
})
"""

# Holds the client to a frame rate, as tools/perf_playtest.py does: a loop that waits out the rest of each frame.
# Another id, or the player's SeaHold set to 0, lets it go.
HOLD_FPS = """
local RunService = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local id = %d
me:SetAttribute("SeaHold", id)
local period = 1 / %f
local last = os.clock()
local conn
conn = RunService.Heartbeat:Connect(function()
	if me:GetAttribute("SeaHold") ~= id then
		conn:Disconnect()
		return
	end
	local till = last + period
	while os.clock() < till do
	end
	last = os.clock()
end)
return "held"
"""

# How many frames drawn each ripple frame stays on the sea for, over 240 of them: the first and last, cut short by
# where the count began and ended, left out.
RIPPLE_HOLDS = """
local RunService = game:GetService("RunService")
local MaterialService = game:GetService("MaterialService")
local runs, shown, run = {}, nil, 0
for _ = 1, 240 do
	RunService.RenderStepped:Wait()
	local name = MaterialService:GetBaseMaterialOverride(Enum.Material.Salt)
	if name ~= shown then
		if shown ~= nil then
			table.insert(runs, run)
		end
		shown, run = name, 0
	end
	run += 1
end
table.remove(runs, 1)
return table.concat(runs, ",")
"""

# The ripple frame the sea wears, read FRAMES times a sixteenth of a second apart: how many different ones it plays.
FRAMES_PLAYED = """
local MaterialService = game:GetService("MaterialService")
local seen, count = {}, 0
for _ = 1, 24 do
	local name = MaterialService:GetBaseMaterialOverride(Enum.Material.Salt)
	if name ~= "" and not seen[name] then
		seen[name] = true
		count += 1
	end
	task.wait(1 / 16)
end
return tostring(count)
"""

# A camera over the sea for a photograph, held past the game's own each frame. The tiles and the patch follow the
# camera they find, so they follow this one.
ABOVE = """
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
RunService:BindToRenderStep("SeaShot", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(Vector3.new(0, 30, 120), Vector3.new(160, -6, -60))
end)
return "held"
"""
BELOW = """
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
RunService:BindToRenderStep("SeaShot", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(Vector3.new(0, -14, 120), Vector3.new(120, 6, -40))
end)
return "held"
"""
RELEASE = 'game:GetService("RunService"):UnbindFromRenderStep("SeaShot") return "released"'

# A camera held where it's given, looking where it's given, for the see-through checks.
HOLD = """
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
local at, toward = Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)
RunService:BindToRenderStep("SeaShot", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(at, toward)
end)
return "held"
"""

# How see-through the tiles' vertices are, from each vertex's alpha (wiki/systems/water.md, The sea): the least alpha
# of those inside the map (MapData.HALF less 60) within NEAR studs across from the camera, and of those more than 10
# past the map's edge within NEAR, the least of all within REACH studs of the camera, the most of those further than
# END, how far across from the camera the furthest drawn vertex is, and how many tiles lie wholly more than 3,100 studs
# from the camera. Only vertices on the screen count for alphas: a tile out of view isn't written again until it's back
# in it. A tile's mesh is its MeshContent's object; the foam layer's
# (OceanFoam) aren't the water's.
SEE_THROUGH = """
local near, reach, ending = %f, %f, %f
local half = require(game:GetService("ReplicatedStorage").Shared.Map.MapData).HALF
local view = workspace.CurrentCamera
local camera = view.CFrame.Position
local out = { inside = 2, outside = 2, close = 2, ending = -1, farthest = 0, vertices = 0, insideN = 0, outsideN = 0,
	endingN = 0, beyond = 0 }
for _, part in workspace.OceanTiles:GetChildren() do
	if not part:IsA("MeshPart") or part.Position.Y < -1000 or not part.Name:match("^OceanTile") then
		continue
	end
	local mesh = part.MeshContent.Object
	if mesh == nil then
		continue
	end
	local reachOut = part.Size.X
	local nearest = math.huge
	for _, v in mesh:GetVertices() do
		local p = mesh:GetPosition(v)
		if math.abs(p.X) > reachOut or math.abs(p.Z) > reachOut or math.abs(p.Y) > 60 or p == Vector3.zero then
			continue -- the bounds' triangle, whose middle corner is the tile's centre
		end
		local ids = mesh:GetVertexColors(v)
		if #ids == 0 then
			continue
		end
		local alpha = mesh:GetColorAlpha(ids[1])
		local x, z = part.Position.X + p.X, part.Position.Z + p.Z
		local across = math.sqrt((x - camera.X) ^ 2 + (z - camera.Z) ^ 2)
		local away = math.sqrt(across ^ 2 + (camera.Y - part.Position.Y) ^ 2)
		nearest = math.min(nearest, away)
		local _, onScreen = view:WorldToViewportPoint(Vector3.new(x, part.Position.Y + p.Y, z))
		if not onScreen then
			continue
		end
		out.vertices += 1
		out.farthest = math.max(out.farthest, across)
		local inside = math.min(half - math.abs(x), half - math.abs(z))
		if across < near and inside > 60 then
			out.inside = math.min(out.inside, alpha)
			out.insideN += 1
		elseif across < near and inside < -10 then
			out.outside = math.min(out.outside, alpha)
			out.outsideN += 1
		end
		if away < reach then
			out.close = math.min(out.close, alpha)
		end
		if away > ending then
			out.ending = math.max(out.ending, alpha)
			out.endingN += 1
		end
	end
	if nearest > 3100 and nearest < math.huge then
		out.beyond += 1
	end
end
return game:GetService("HttpService"):JSONEncode(out)
"""


def state(s: Studio) -> dict:
    text = s.run(CLIENT_STATE, "Client")
    return json.loads(text[text.find("{"):text.rfind("}") + 1])


def see_through(s: Studio, at, toward, near: float, reach: float, ending: float, settle: float = 2.5) -> dict:
    """Holds the camera at `at` looking at `toward`, waits `settle` seconds for the tiles in view to be written again
    (the furthest are written every 32 frames, or four times that while the sea is over its budget), and reads the
    alphas."""
    s.run(RELEASE, "Client")
    s.run(HOLD % (tuple(at) + tuple(toward)), "Client")
    time.sleep(settle)
    text = s.run(SEE_THROUGH % (near, reach, ending), "Client")
    return json.loads(text[text.find("{"):text.rfind("}") + 1])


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
        began = time.time()
        try:
            deadline = time.time() + 120
            first = {}
            while time.time() < deadline:
                try:
                    first = state(s)
                    if first.get("drawn") == "tiles" and first.get("placed", 0) > 0:
                        break
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(1)
            check("the sea is the sunlit tile sea by itself: the server's SeaKind ride, the tiles drawn, no swap button",
                  first.get("kind") == "ride" and first.get("drawn") == "tiles" and first.get("placed", 0) > 30
                  and not first.get("swapGui"), first)
            check("the HUD's sea transparency starts at 20%", abs((first.get("sea") or -1) - 0.2) < 1e-6, first)
            check("the tiles play the sunlit frames, with no lace on the water",
                  str(first.get("override") or "").startswith("OceanPlain"), first)

            # Over the sea: the depth sheets are only for a camera above the water.
            s.run(ABOVE, "Client")
            time.sleep(1.5)
            above = state(s)
            check("the swell patch and its frame are out of sight, the opaque depth sheets under the see-through tiles",
                  above.get("surfaceHidden") == above.get("surfaceParts") - above.get("opaqueShown", 0)
                  and above.get("clearShown") == 0 and above.get("opaqueShown", 0) > 0, above)
            check("the tiles are a little see-through themselves at 20% (their vertices say how much)",
                  abs(above.get("tileTransparency", -1) - 0.02) < 1e-3, above)
            s.shot(os.path.join(SHOTS, "1_sea_20_above.png"))
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("SeaTransparency", 0)', "Client")
            time.sleep(1)
            solid = state(s)
            check("SeaTransparency 0: opaque tiles and no sheets under them", solid.get("tileTransparency") == 0
                  and solid.get("opaqueShown") == 0 and solid.get("surfaceHidden") == solid.get("surfaceParts"), solid)
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("SeaTransparency", 0.2)', "Client")
            time.sleep(1.5)

            if above.get("foamParts", 0):
                # Whitecaps all the way see-through: no foam layer on the water. Over open sea, where there's foam.
                s.run('game:GetService("Players").LocalPlayer:SetAttribute("WhitecapTransparency", 1)', "Client")
                time.sleep(1.5)
                none = state(s)
                s.run('game:GetService("Players").LocalPlayer:SetAttribute("WhitecapTransparency", 0)', "Client")
                time.sleep(1.5)
                back_on = state(s)
                check("WhitecapTransparency 1 takes the foam layer away, 0 brings it back",
                      none.get("foamPlaced") == 0 and back_on.get("foamPlaced", 0) > 0,
                      "%s then %s" % (none.get("foamPlaced"), back_on.get("foamPlaced")))
            else:
                check("the foam layer is made (OceanConfig.FOAM_TEXTURE names its lace)", False, above)
            # A graphics change: every quality level, down and back up, crossing the water tiers' line (levels 1 and 2)
            # both ways, ending at the top, where the checks after it expect to be (level 0 has no foam layer). The
            # tiles stay the sea, and the swell patch, its frame and its paint stay out of sight: until 2026-11-13 a new
            # water tier showed them, a flat sea in the tiles' troughs (the user: "Changing graphics settings bugs out
            # the water").
            shown = []
            for level in (0, 1, 2, 3, 1, 3):
                s.run('workspace:SetAttribute("DevQuality", %d)' % level, "Server")
                time.sleep(1.2)
                q = state(s)
                if (q.get("quality") != level or q.get("drawn") != "tiles" or q.get("paints", 0) > 0
                        or q.get("surfaceHidden") != q.get("surfaceParts") - q.get("opaqueShown", 0)):
                    shown.append({k: q.get(k) for k in ("quality", "drawn", "surfaceParts", "surfaceHidden",
                                                         "opaqueShown", "paints")})
            s.run('workspace:SetAttribute("DevQuality", nil)', "Server")
            time.sleep(1.2)
            check("a graphics change, through every level down and up: the tiles stay the sea, the patch, its frame and "
                  "its paint out of sight", not shown, shown or "levels 0 1 2 3 1 3")

            # Where it's see-through, by each vertex's alpha (OceanConfig CLEAR_EDGE_FADE and on, 2026-11-13; the user:
            # "water looks weird when zoomed out"). Over the map near the camera it is; past the map's edge (the test
            # tank's ends at 400) it isn't, nor from high up (the tank showed through as a box), where the sea reaches
            # further than its 3,000 studs and fades out at its end instead of showing a straight edge against the sky.
            low = see_through(s, (0, 30, 120), (160, -6, -60), 150, 0, 1e9)
            check("near the camera over the map, the sea is see-through", low["insideN"] > 50 and low["inside"] < 0.9,
                  low)
            edge = see_through(s, (0, 30, -330), (0, -6, -600), 260, 0, 1e9)
            check("past the map's edge it isn't, with nothing under it to see",
                  edge["outsideN"] > 50 and edge["outside"] > 0.99, edge)
            high = see_through(s, (-200, 900, -170), (3000, 0, -170), 0, 2500, 0.95 * 6 * 900, settle=6)
            check("from 900 studs up it isn't either, and the sea reaches further than 3,000 studs",
                  high["close"] > 0.99 and high["beyond"] > 0, high)
            check("where the sea ends it fades out into what's behind it", high["endingN"] > 20 and high["ending"] < 0.25,
                  high)
            s.run(RELEASE, "Client")
            s.run(ABOVE, "Client")
            time.sleep(1.5)

            s.run(RELEASE, "Client")
            s.run(BELOW, "Client")
            time.sleep(1.5)
            s.shot(os.path.join(SHOTS, "2_sea_20_below.png"))
            s.run(RELEASE, "Client")

            # The ripple frames come in one at a time as they warm up (RIPPLE_WARM_STEP 0.75 s each, 24 s for all 32),
            # then the sea plays them all.
            wait = 30 - (time.time() - began)
            if wait > 0:
                time.sleep(wait)
            played = int(s.run(FRAMES_PLAYED, "Client").strip().split()[-1])
            check("once warmed up, the sea plays its ripple frames through (about 15 a second)", played >= 12,
                  "%d different frames in 1.5 s" % played)

            # Each ripple frame stays for the same whole number of frames drawn, whatever the frame rate: 4 of them at
            # 60 a second and 2 at 30 (RIPPLE_HZ 15). The sea takes a couple of seconds to find a new pace.
            for hold_id, (rate, want) in enumerate(((60, 4), (30, 2)), 1):
                s.run(HOLD_FPS % (hold_id, rate), "Client")
                time.sleep(7)
                holds = [int(v) for v in s.run(RIPPLE_HOLDS, "Client").strip().split()[-1].split(",")]
                check("held to %d frames a second, every ripple frame stays for %d of them" % (rate, want),
                      len(holds) >= 20 and all(h == want for h in holds), holds)
            s.run('game:GetService("Players").LocalPlayer:SetAttribute("SeaHold", 0)', "Client")
            time.sleep(0.5)

            # The fallback: a client that can't make the tiles draws the swell patch from the same waves.
            s.run('workspace:SetAttribute("DevSeaPatch", true)', "Server")
            time.sleep(2.5)
            s.run(ABOVE, "Client")
            time.sleep(1.5)
            patch = state(s)
            check("DevSeaPatch: the patch draws the sea (gameplay still on the field), the tiles away",
                  patch.get("kind") == "ride" and patch.get("drawn") == "patch" and patch.get("placed") == 0
                  and patch.get("surfaceHidden") == patch.get("sheetsHidden"), patch)
            s.shot(os.path.join(SHOTS, "3_patch_above.png"))
            s.run(RELEASE, "Client")
            s.run('workspace:SetAttribute("DevSeaPatch", nil)', "Server")
            time.sleep(2.5)
            again = state(s)
            check("DevSeaPatch off: the tiles are the sea again", again.get("drawn") == "tiles"
                  and again.get("placed", 0) > 30, again)

            # A live client lets the swell patch go once the tiles are the sea (Surface.freePatch): its skinned meshes
            # and bones aren't held for a sea it never draws. Studio keeps it, for DevSeaPatch, unless DevSeaFree asks.
            def bones() -> int:
                text = s.run('local f = workspace:FindFirstChild("WaterSurface") local n = 0 if f then '
                             'for _, d in f:GetDescendants() do if d:IsA("Bone") then n += 1 end end end return n', "Client")
                return int(text.strip().split()[-1])

            had = bones()
            s.run('workspace:SetAttribute("DevSeaFree", true)', "Server")
            time.sleep(2)
            freed = state(s)
            check("DevSeaFree: with the tiles the sea, the swell patch is let go, as a live client lets it",
                  had > 100 and bones() == 0 and freed.get("drawn") == "tiles" and freed.get("placed", 0) > 30,
                  "bones %d -> %d, %s" % (had, bones(), freed.get("drawn")))
            s.run('workspace:SetAttribute("DevSeaPatch", true)', "Server")
            time.sleep(2.5)
            back = state(s)
            check("and it's made again if the sea is handed back to it", bones() > 100 and back.get("drawn") == "patch",
                  "bones %d, %s" % (bones(), back.get("drawn")))
            s.run('workspace:SetAttribute("DevSeaPatch", nil)', "Server")
            time.sleep(2.5)
            last = state(s)
            check("and let go again when the tiles come back", bones() == 0 and last.get("drawn") == "tiles",
                  "bones %d, %s" % (bones(), last.get("drawn")))
            s.run('workspace:SetAttribute("DevSeaFree", nil)', "Server")

            console = s.console()
            errors = [line for line in console.splitlines()
                      if ("Stack Begin" in line or "attempt to" in line or "couldn't be made" in line)]
            check("no script errors in the output", not errors, errors[:4])
        finally:
            print(s.play(False), flush=True)
    print("\n%d passed, %d failed" % (passed, failed))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
