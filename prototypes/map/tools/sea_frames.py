"""Gives the open Studio place the ripple frames the sea plays (wiki/systems/water.md, The sea).

    python tools/sea_frames.py          OceanPlain01 to 32, copies of the place's own WaterTop frames with no colour
                                        map, which the sunlit tile sea plays (a place that has them keeps them); and
                                        clears the old sea swap's attributes, SeaSwap and SeaKind, which nothing reads
                                        now (the server sets SeaKind itself as it starts)
    python tools/sea_frames.py check    changes nothing: says what the place has

A place with the frames has the sunlit sea; one without has the swell. Edit mode only; it saves and publishes nothing,
though in a place with Team Create on (Test1) every change is saved to the cloud within moments. The sea's scripts
come from install.py (or game.py), which this doesn't run. The tiles are EditableMeshes, so a published game also needs
its Mesh and Image APIs setting on (Game Settings, Security), or every client draws the swell patch shaped by the same
waves. Until 2026-11-12 this was sea_swap.py, which also made the swap's OceanRipple frames; places keep those, unused.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studio import Studio  # noqa: E402

READ = """
local frames = game:GetService("MaterialService"):FindFirstChild("WaterFlipbook")
if not frames then
	return "the place has no MaterialService.WaterFlipbook"
end
local tops, plain, ripple = 0, 0, 0
for _, variant in frames:GetChildren() do
	if string.match(variant.Name, "^WaterTop%d+$") then
		tops += 1
	elseif string.match(variant.Name, "^OceanPlain%d+$") then
		plain += 1
	elseif string.match(variant.Name, "^OceanRipple%d+$") then
		ripple += 1
	end
end
return ("%d WaterTop frames, %d OceanPlain (the sea's), %d OceanRipple (the old swap's, unused); SeaSwap %s, SeaKind %s")
	:format(tops, plain, ripple, tostring(workspace:GetAttribute("SeaSwap")), tostring(workspace:GetAttribute("SeaKind")))
"""

MAKE = """
local frames = game:GetService("MaterialService"):FindFirstChild("WaterFlipbook")
if not frames then
	return "the place has no MaterialService.WaterFlipbook"
end
local made, kept = 0, 0
for _, variant in frames:GetChildren() do
	local index = string.match(variant.Name, "^WaterTop(%d+)$")
	if index then
		if frames:FindFirstChild("OceanPlain" .. index) then
			kept += 1
		else
			local copy = variant:Clone()
			copy.Name = "OceanPlain" .. index
			copy.ColorMap = ""
			copy.Parent = frames
			made += 1
		end
	end
end
workspace:SetAttribute("SeaSwap", nil)
workspace:SetAttribute("SeaKind", nil)
return ("the sea's frames: %d made, %d there already; the old swap's attributes cleared"):format(made, kept)
"""


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else "make"
    if command not in ("make", "check"):
        raise SystemExit(__doc__)
    with Studio() as s:
        if command == "make" and "Mode: Edit" not in s.state():
            raise SystemExit("Studio isn't in edit mode: stop the playtest first")
        print(s.run(MAKE if command == "make" else READ).strip())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main()
