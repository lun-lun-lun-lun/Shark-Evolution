"""Checks the shipped rogue waves in a place with the game on the map: that they're on, when the next ones come near
the spawn, what gameplay's height query costs with them (Studio client, native code), and that nothing errors over
20 s of play. Writes results/rogue-check.json. Play mode stops at the end.

    SE_STUDIO_NAME="Shark Playtest" python rogue_check.py
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import studio as S  # noqa: E402

CHECK = """
local Water = game:GetService("ReplicatedStorage").Shared.Water
local Rogue = require(Water.Rogue)
local Swell = require(Water.Swell)
local now = workspace:GetServerTimeNow()
local out = { on = Rogue.ON, next = {} }
local t = now
for _ = 1, 5 do
	local t0, x0, z0 = Rogue.nextNear(0, 420, t, 400, 30)
	if not t0 then
		break
	end
	table.insert(out.next, { inSeconds = t0 - now, x = x0, z = z0 })
	t = t0 + 0.01
end
local function per(n, f)
	local t0 = os.clock()
	for i = 1, n do
		f(i)
	end
	return (os.clock() - t0) / n * 1e9
end
out.heightOneSpotNs = per(40000, function(i) Swell.height(100 + i % 50, 200, now + i / 60) end)
out.heightMapNs = per(40000, function(i) Swell.height((i * 977) % 6000 - 3000, (i * 613) % 6000 - 3000, now + i / 600) end)
return game:GetService("HttpService"):JSONEncode(out)
"""

ERRORS = """
local out = {}
for _, e in game:GetService("LogService"):GetLogHistory() do
	if e.messageType == Enum.MessageType.MessageError and not string.find(e.message, "Assistant", 1, true) then
		table.insert(out, string.sub(e.message, 1, 300))
	end
end
return game:GetService("HttpService"):JSONEncode(out)
"""


def parse(text: str):
    a = min([i for i in (text.find("{"), text.find("[")) if i >= 0])
    return json.loads(text[a:])


with S.Studio() as s:
    print(s.play(True), flush=True)
    try:
        time.sleep(6)
        result = parse(s.run(CHECK, "Client").strip())
        time.sleep(20)
        result["clientErrors"] = parse(s.run(ERRORS, "Client").strip())
        result["serverErrors"] = parse(s.run(ERRORS, "Server").strip())
        result["date"] = time.strftime("%Y-%m-%d %H:%M")
        print(json.dumps(result, indent=1), flush=True)
        with open(os.path.join(HERE, "results", "rogue-check.json"), "w", encoding="utf-8") as f:
            json.dump(result, f, indent=1)
    finally:
        print(s.play(False), flush=True)
