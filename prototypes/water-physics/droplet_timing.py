"""Times the thrown-water droplets in Studio's client: a separate copy of Droplets (in the playtest script VM, so the
game's own is left alone) throws a full pool over open water and steps it every frame. Writes
results/droplets.json. Play mode stops at the end.

    SE_STUDIO_NAME="Shark Playtest" python droplet_timing.py
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import studio as S  # noqa: E402

TIMING = """
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Droplets = require(Players.LocalPlayer.PlayerScripts:WaitForChild("MapClient").Water.Droplets)
Droplets.init()
local out = {}
for _, count in { 16, 32, 64 } do
	local times = {}
	local flying = {}
	for round = 1, 6 do
		-- Each throw of strength 1 at the reference size throws DROPLET_COUNT; repeat to reach the count.
		local thrown = 0
		while thrown < count do
			Droplets.throw(5000 + round, 0, 5000, 1, 1, 1, 0.5)
			thrown = Droplets.active()
			if thrown >= 64 then
				break
			end
		end
		local done = false
		local conn
		conn = RunService.Heartbeat:Connect(function(dt)
			local t0 = os.clock()
			Droplets.update(dt, workspace:GetServerTimeNow())
			if Droplets.active() > 0 then
				table.insert(times, (os.clock() - t0) * 1e6)
				table.insert(flying, Droplets.active())
			else
				done = true
				conn:Disconnect()
			end
		end)
		while not done do
			task.wait()
		end
	end
	table.sort(times)
	local sum = 0
	for _, n in flying do
		sum += n
	end
	table.insert(out, {
		thrown = count,
		frames = #times,
		meanFlying = sum / #flying,
		p50us = times[math.ceil(#times * 0.5)],
		p95us = times[math.ceil(#times * 0.95)],
	})
end
return game:GetService("HttpService"):JSONEncode(out)
"""

with S.Studio() as s:
    print(s.play(True), flush=True)
    try:
        time.sleep(8)
        text = s.run(TIMING, "Client", timeout=300)
        a, b = text.find("["), text.rfind("]")
        rows = json.loads(text[a:b + 1])
        for row in rows:
            row["perDropletNs"] = row["p50us"] * 1000 / max(row["meanFlying"], 1)
            print(row, flush=True)
        with open(os.path.join(HERE, "results", "droplets.json"), "w", encoding="utf-8") as f:
            json.dump({"date": time.strftime("%Y-%m-%d %H:%M"), "where": "Studio client, native code, PC",
                       "rows": rows}, f, indent=1)
    finally:
        print(s.play(False), flush=True)
