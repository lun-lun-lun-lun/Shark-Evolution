"""Plays the game in Studio and checks the HUD (wiki/systems/ui.md, HUD v2): it builds with every part, its windows
open from their keys and close again, the hotbar keys pick a slot, and no script errors on the way. Then it draws
the HUD on each screen in DEVICES (Studio's HudDevice attribute, Hud.luau) and checks every part sits inside the
safe area, clear of Roblox's buttons and of every other part, with its window inside the screen, and the player board
(Tab) too, filled with 19 stand-in players. Then, on the screens in CHAT, it opens a stand-in for Roblox's chat and
checks the menu rail and quest list move under it, or out to the left on touch screens. Screenshots go to
tools/shots/hud_*.png; a PASS/FAIL line per check, then play stops.

    SE_STUDIO_NAME=Place1 python tools/hud_playtest.py       the game on the test tank (game.py installed)
    python tools/hud_playtest.py keep                         stay in play mode afterwards
    python tools/hud_playtest.py devices                      only the screens (and chat on them)
    python tools/hud_playtest.py mockup                       only the mockup's two screens, for side by side shots
    python tools/hud_playtest.py chat                         only the HUD moving with chat

Keys go in through the HUD's InputActions (its "Hud" InputContext), as playtest.py does for swimming. The icons show
only if the sheet is uploaded or `python tools/hud_atlas.py local` has copied it into Studio's content folder.
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from playtest import check, results, Driver, wait_for_shark  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

# The HUD's InputContext sits under its Hud module, under Client (the game's place) or SharkClient (Place1).
CONTEXT = (
    '(function() for _, c in game:GetService("Players").LocalPlayer.PlayerScripts:GetChildren() do '
    'local h = c:FindFirstChild("Hud") local m = h and h:FindFirstChild("Hud") '
    'local x = m and m:FindFirstChild("Hud") if x then return x end end end)()'
)

READ = """
local gui = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Hud")
local out = { gui = gui ~= nil }
if gui then
	local root = gui:FindFirstChild("Root", true)
	out.parts = {}
	for _, c in (root and root:GetChildren() or {}) do
		if c:IsA("GuiObject") and c.Visible then
			table.insert(out.parts, c.Name)
		end
	end
	local win = root and root:FindFirstChild("Window")
	out.window = win and win.Visible or false
	local title = win and win:FindFirstChild("Header") and win.Header:FindFirstChild("Title")
	out.title = title and title.Text or ""
	local n = 0
	for _, d in gui:GetDescendants() do
		if d:IsA("GuiObject") then
			n += 1
		end
	end
	out.guiObjects = n
	local scale = root and root:FindFirstChildOfClass("UIScale")
	out.scale = scale and scale.Scale or 0
	local bar = root and root:FindFirstChild("Hotbar")
	local lifted = {}
	for _, d in (bar and bar:GetDescendants() or {}) do
		if d:IsA("Frame") and d.Name == "Box" and d.Position.Y.Offset < 0 then
			table.insert(lifted, d.Parent.Name)
		end
	end
	out.lifted = lifted
	-- text Roblox's Text Size setting could still resize (src/client/Hud/TextHold.luau)
	local loose, looseWhich = 0, ""
	-- the limit that holds a text object: its size on the screen, under every UIScale over it, rounded up
	local function holdLimit(t)
		local scale = 1
		local at = t
		while at do
			local own = at:FindFirstChildOfClass("UIScale")
			if own then local rest = own:GetAttribute("HoldAt"); scale *= if type(rest) == "number" then rest else own.Scale end
			at = at.Parent
		end
		return math.max(1, math.ceil(t.TextSize * scale - 1e-3))
	end
	for _, t in gui:GetDescendants() do
		if (t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox")) and not t.TextScaled then
			local c = t:FindFirstChildOfClass("UITextSizeConstraint")
			-- one out while a scale over it is on the move
			local ok = c ~= nil and math.abs(c.MaxTextSize - holdLimit(t)) <= 1
			if ok and t.RichText and string.find(t.Text, "<font[^>]*size") then ok = false end
			if not ok then
				loose += 1
				if looseWhich == "" then looseWhich = t:GetFullName():sub(-60) end
			end
		end
	end
	out.loose = loose
	out.looseWhich = looseWhich
end
return game:GetService("HttpService"):JSONEncode(out)
"""


# Studio's own overlays (the spawner, the dev label, the map explorer's label) cover parts of the HUD; the shots leave
# them out. They come back on the next Play.
HIDE_DEV = """
local pg = game:GetService("Players").LocalPlayer.PlayerGui
for _, name in { "Spawner", "DevPanel", "ExploreHud" } do
	local g = pg:FindFirstChild(name)
	if g and g:IsA("ScreenGui") then
		g.Enabled = false
	end
end
"""


# Screens to draw the HUD on, landscape, in points: "WxH safe=left,top,right,bottom bar=height,left", where the bar is
# Roblox's top bar (how far down it reaches, and where its free space starts; 164 on Studio's desktop, about 104 past
# the safe area on phones). The first two are the mockup's own screens and stand-ins for Roblox's buttons.
DEVICES = [
    ("mock-phone", "844x390 bar=50,84 touch"),
    ("mock-pc", "1280x720 bar=56,102"),
    ("iphone-se", "667x375 bar=58,104 touch"),
    ("iphone-14", "844x390 safe=47,0,47,21 bar=58,151 touch"),
    ("iphone-15-pro-max", "932x430 safe=59,0,59,21 bar=58,163 touch"),
    # the developer's, 2026-11-12; Roblox's buttons (its logo and the menu-and-chat pill) end 225 points in, as their
    # screenshot of 2026-11-14 shows (166 before, with no chat button): a window there reached under them
    ("iphone-16-pro-max", "956x440 safe=62,0,62,21 bar=58,225 touch"),
    ("android-small", "740x360 bar=58,104 touch"),
    ("android-20x9", "800x360 safe=32,0,0,0 bar=58,136 touch"),
    ("pixel-7", "915x412 safe=0,0,24,0 bar=58,104 touch"),
    ("ipad-mini", "1133x744 safe=0,24,0,20 bar=82,104 touch"),
    ("ipad", "1180x820 safe=0,24,0,20 bar=82,104 touch"),
    ("ipad-pro", "1366x1024 safe=0,24,0,20 bar=82,104 touch"),
    ("small-window", "1024x576 bar=58,164"),
    ("4x3", "1024x768 bar=58,164"),
    ("laptop", "1366x768 bar=58,164"),
    ("pc-1080", "1920x1080 bar=58,164"),
    ("pc-1440", "2560x1440 bar=58,164"),
    ("ultrawide", "2560x1080 bar=58,164"),
]

# Every part's box on the stand-in screen, in its pixels, and the smallest text drawn.
BOXES = """
local gui = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Hud")
local device = gui:FindFirstChild("Device")
local root = gui:FindFirstChild("Root", true)
local k = device:FindFirstChildOfClass("UIScale").Scale
local origin = device.AbsolutePosition
local function box(g)
	if not g or not g:IsA("GuiObject") or not g.Visible then return nil end
	local p = (g.AbsolutePosition - origin) / k
	local s = g.AbsoluteSize / k
	return { p.X, p.Y, s.X, s.Y }
end
local out = { boxes = {}, layout = root:FindFirstChildOfClass("UIScale").Scale, chipOutline = root:GetAttribute("ChipOutline") }
local safe = device:FindFirstChild("Safe")
out.safe = box(safe)
for name, g in {
	Settings = root:FindFirstChild("Settings"),
	Cash = root:FindFirstChild("Cash"),
	Menu = root:FindFirstChild("Menu"),
	Depth = root:FindFirstChild("Compass") and root.Compass:FindFirstChild("Depth"),
	Backpack = root:FindFirstChild("Backpack"),
	Quests = root:FindFirstChild("Quests"),
	Meter = root:FindFirstChild("DepthMeter"),
	Ring = root:FindFirstChild("Hotbar") and root.Hotbar:FindFirstChild("SizeRing") and root.Hotbar.SizeRing:FindFirstChild("Inner", true),
	Boost = root:FindFirstChild("Boost"),
	ShiftLock = root:FindFirstChild("ShiftLock"),
	Board = root:FindFirstChild("DepthMeter") and root.DepthMeter:FindFirstChild("Board"),
	Roblox1 = device:FindFirstChild("RobloxButton1"),
	Roblox2 = device:FindFirstChild("RobloxButton2"),
	Chat = device:FindFirstChild("Chat"),
} do
	out.boxes[name] = box(g)
end
-- each slot as it's drawn (a picked one raised), not the bar round them
for i = 1, 8 do
	local holder = root:FindFirstChild("Hotbar") and root.Hotbar:FindFirstChild("Slot" .. i)
	out.boxes["Slot" .. i] = holder and holder.Visible and box(holder:FindFirstChild("Box")) or nil
end
local smallest, which = 99, ""
for _, t in root:GetDescendants() do
	if t:IsA("TextLabel") and t.Text ~= "" then
		local shown = true
		local a = t
		while a and a ~= root do
			if a:IsA("GuiObject") and not a.Visible then shown = false break end
			a = a.Parent
		end
		if shown and t.TextTransparency < 1 then
			local line = if string.find(t.FontFace.Family, "Montserrat") then 1.219 else 1.364
			local px = t.TextSize / line * out.layout
			if px < smallest then smallest, which = px, t:GetFullName():sub(-40) .. " " .. t.Text end
		end
	end
end
out.smallest = smallest
out.which = which
-- text Roblox's Text Size setting could still resize (src/client/Hud/TextHold.luau)
local loose, looseWhich = 0, ""
-- the limit that holds a text object: its size on the screen, under every UIScale over it, rounded up (TextHold.limit)
local function holdLimit(t)
	local scale = 1
	local at = t
	while at do
		local own = at:FindFirstChildOfClass("UIScale")
		if own then local rest = own:GetAttribute("HoldAt"); scale *= if type(rest) == "number" then rest else own.Scale end
		at = at.Parent
	end
	return math.max(1, math.ceil(t.TextSize * scale - 1e-3))
end
for _, t in gui:GetDescendants() do
	if (t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox")) and not t.TextScaled then
		local c = t:FindFirstChildOfClass("UITextSizeConstraint")
		-- one out while a scale over it is on the move
		local ok = c ~= nil and math.abs(c.MaxTextSize - holdLimit(t)) <= 1
		if ok and t.RichText and string.find(t.Text, "<font[^>]*size") then ok = false end
		if not ok then
			loose += 1
			if looseWhich == "" then looseWhich = t:GetFullName():sub(-60) end
		end
	end
end
out.loose = loose
out.looseWhich = looseWhich
local n = 0
for _, g in gui:GetDescendants() do
	if g:IsA("GuiObject") and not g:IsDescendantOf(device) or (g:IsA("GuiObject") and g:IsDescendantOf(root)) then
		n += 1
	end
end
out.objects = n
return game:GetService("HttpService"):JSONEncode(out)
"""

WINDOW_BOX = """
local gui = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Hud")
local device = gui:FindFirstChild("Device")
local root = gui:FindFirstChild("Root", true)
local k = device:FindFirstChildOfClass("UIScale").Scale
local w = root:FindFirstChild("Window")
if not w then
	-- (the window is built as one opens, since 2026-11-21: none up is a failed check, not an error)
	return game:GetService("HttpService"):JSONEncode({ 0, 0, 0, 0, false })
end
local p = (w.AbsolutePosition - device.AbsolutePosition) / k
local s = w.AbsoluteSize / k
return game:GetService("HttpService"):JSONEncode({ p.X, p.Y, s.X, s.Y, w.Visible })
"""

# Pairs allowed to touch: none.
# Parts that lie over each other by design: the Backpack sits in the hotbar's first place (its BagSpace) since
# 2026-11-14 (the user: "Replace the first item slot with the backpack button").
TOUCHING: set = {frozenset(("Backpack", "Hotbar"))}


def overlap(a, b) -> float:
    x = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    y = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return min(x, y) if x > 0 and y > 0 else 0.0


def inside(a, area, slack=0.5) -> bool:
    return (a[0] >= area[0] - slack and a[1] >= area[1] - slack
            and a[0] + a[2] <= area[0] + area[2] + slack and a[1] + a[3] <= area[1] + area[3] + slack)


def json_of(text: str):
    start = min(i for i in (text.find("{"), text.find("["), len(text)) if i >= 0)
    end = max(text.rfind("}"), text.rfind("]"))
    return json.loads(text[start:end + 1])


def effect(d: Driver, command: str):
    """A DevEffectCommand (DevPanel), made new each time so it fires."""
    d.client('game:GetService("Players").LocalPlayer:SetAttribute("DevEffectCommand", %r)'
             % (command + " #" + str(time.time())))


def board(d: Driver, name: str, safe):
    """The player board with 20 players: inside the safe area and clear of every part but the depth meter it opens from.
    """
    effect(d, "ghosts 19")
    time.sleep(0.6)
    press(d, "Players")
    time.sleep(1.3)
    r = json_of(d.client(BOXES))
    boxes = {k: v for k, v in r["boxes"].items() if v}
    b = boxes.get("Board")
    clashes = [] if not b else [
        "%s %.0fpx" % (k, overlap(b, v)) for k, v in boxes.items()
        if k not in ("Board", "Meter") and overlap(b, v) > 0.5
    ]
    check("%s: the player board fits, clear of the rest" % name, bool(b) and inside(b, safe) and not clashes,
          "board %s safe %s %s" % ([round(x) for x in b] if b else None, [round(x) for x in safe], ", ".join(clashes)))
    d.shot("hud_device_" + name + "_board")
    press(d, "Players")
    time.sleep(1.1)
    effect(d, "ghosts 0")
    time.sleep(0.4)


# Screens to open a stand-in for Roblox's chat on (its box in the screen's points, as measured in Studio on 2026-11-08:
# 8 to 483 px across and 12 to 204 px under the 58 px bar; on phones and tablets a guess, as Roblox's mobile chat
# wasn't measured), and whether the rail should move under it ("down") or out to the left ("away").
CHAT = [
    ("mock-pc", "1280x720 bar=56,102 chat=8,68,475,192", "down"),
    ("small-window", "1024x576 bar=58,164 chat=8,70,475,192", "down"),
    ("laptop", "1366x768 bar=58,164 chat=8,70,475,192", "down"),
    ("pc-1080", "1920x1080 bar=58,164 chat=8,70,475,192", "down"),
    ("iphone-14", "844x390 safe=47,0,47,21 bar=58,151 touch chat=55,62,380,170", "away"),
    ("ipad", "1180x820 safe=0,24,0,20 bar=82,104 touch chat=8,90,475,300", "away"),
]


def chat(d: Driver):
    for name, spec, want in CHAT:
        d.client('workspace:SetAttribute("HudDevice", %r)' % spec)
        time.sleep(1.6)
        r = json_of(d.client(BOXES))
        boxes = {k: v for k, v in r["boxes"].items() if v}
        safe, c = r["safe"], boxes.get("Chat")
        quests = boxes.get("Quests")
        if not (c and quests):
            check("%s: chat's stand-in and the quest list draw" % name, False, str(sorted(boxes)))
            continue
        clashes = ["%s %.0fpx" % (k, overlap(c, v)) for k, v in boxes.items()
                   if k not in ("Chat", "Quests") and not k.startswith("Roblox") and overlap(c, v) > 0.5]
        check("%s: chat open, clear of the HUD's other parts" % name, not clashes, ", ".join(clashes))
        if want == "down":
            ok = quests[1] >= c[1] + c[3] and inside(quests, safe) and not clashes
            check("%s: chat open, the quest list moves under it" % name, ok,
                  "chat bottom %.0f, quests %s, %s" % (c[1] + c[3], [round(x) for x in quests], ", ".join(clashes)))
        else:
            # past the screen's left edge, not only the safe area's: a notch's inset is still screen
            gone = quests[0] + quests[2] <= 0.5
            check("%s: chat open, the quest list slides away" % name, gone, "quests %s" % [round(x) for x in quests])
        d.shot("hud_chat_" + name)
    d.client('workspace:SetAttribute("HudDevice", nil)')


def devices(d: Driver, which: list[tuple[str, str]]):
    for name, spec in which:
        d.client('workspace:SetAttribute("HudDevice", %r)' % spec)
        time.sleep(1.2)
        try:
            r = json_of(d.client(BOXES))
        except Exception as e:  # noqa: BLE001
            check("%s: the HUD draws" % name, False, str(e)[:300])
            continue
        boxes = {k: v for k, v in r["boxes"].items() if v}
        safe = r["safe"]
        hud = [k for k in boxes if not k.startswith("Roblox")]
        outside = [k for k in hud if not inside(boxes[k], safe)]
        check("%s: every part inside the safe area" % name, not outside,
              ", ".join("%s %s" % (k, [round(x) for x in boxes[k]]) for k in outside) + " safe %s" % [round(x) for x in safe])
        clashes = []
        keys = sorted(boxes)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                if frozenset((a, b)) in TOUCHING or (a.startswith("Roblox") and b.startswith("Roblox")):
                    continue
                o = overlap(boxes[a], boxes[b])
                if o > 0.5:
                    clashes.append("%s/%s %.0fpx" % (a, b, o))
        check("%s: no part overlaps another or Roblox's buttons" % name, not clashes, ", ".join(clashes))
        # the top row on the line of Roblox's buttons: each chip's outer edge (Settings', the Guide's and cash's outline
        # is the HUD's ChipOutline, 2 of the layout's pixels, outside their boxes; a bubble pill's edge is inside its
        # box, 0) at their top and bottom, Settings 8 px after them
        rb = boxes.get("Roblox2")
        if rb:
            o = (r.get("chipOutline") if r.get("chipOutline") is not None else 2) * r["layout"]
            row = {
                "Settings": [boxes["Settings"][1] - o, boxes["Settings"][1] + boxes["Settings"][3] + o],
                "Cash": [boxes["Cash"][1] - o, boxes["Cash"][1] + boxes["Cash"][3] + o],
            }
            off = [
                "%s %.1f..%.1f" % (k, v[0], v[1]) for k, v in row.items()
                if abs(v[0] - rb[1]) > 1 or abs(v[1] - (rb[1] + rb[3])) > 1
            ]
            gap = boxes["Settings"][0] - o - (rb[0] + rb[2])
            check("%s: top row on Roblox's buttons' line" % name, not off and abs(gap - 8) <= 1,
                  "Roblox %.1f..%.1f, %s, gap %.1f" % (rb[1], rb[1] + rb[3], ", ".join(off), gap))
        check("%s: smallest text %.1f px" % (name, r["smallest"]), r["smallest"] >= 6.8,
              "scale %.2f, %s" % (r["layout"], r["which"]))
        check("%s: no text Roblox's Text Size setting could resize" % name, r.get("loose") == 0,
              "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
        check("%s: %d GuiObjects" % (name, r["objects"]), r["objects"] <= BUDGET)
        d.shot("hud_device_" + name)
        press(d, "Backpack")
        time.sleep(0.9)
        w = json_of(d.client(WINDOW_BOX))
        check("%s: the backpack fits the screen" % name, bool(w[4]) and inside(w[:4], safe),
              "window %s safe %s" % ([round(x) for x in w[:4]], [round(x) for x in safe]))
        d.shot("hud_device_" + name + "_bag")
        press(d, "Backpack")
        time.sleep(0.6)
        board(d, name, safe)
    d.client('workspace:SetAttribute("HudDevice", nil)')


# GuiObjects the HUD may have with its windows closed (ui.md, Engine and budgets): 269 on phones, 290 on a PC and 306
# on touch tablets since 2026-11-21 (offline, in rur), when it stopped building what its bubbles hide and what only
# shows on demand (341, 374 and 390 before); 33 of them are the size ring's water columns. Drawn without the bubble
# sheets (tools/hud_check.py --sheets), as glass and metal, it has up to 336: FALLBACK_BUDGET holds that.
BUDGET = 330
FALLBACK_BUDGET = 360


def read(d: Driver) -> dict:
    text = d.client(READ)
    start = text.find("{")
    return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}


def press(d: Driver, action: str):
    d.client("local a = %s:FindFirstChild(%r) a:Fire(true) task.wait(0.05) a:Fire(false)" % (CONTEXT, action))


def main(argv: list[str]):
    keep = "keep" in argv
    with Studio() as s:
        d = Driver(s)
        print(s.play(True))
        time.sleep(6)
        try:
            first = wait_for_shark(d)
            check("the shark arrives", bool(first))
            time.sleep(2)
            d.client(HIDE_DEV)
            if "chat" in argv:
                chat(d)
            elif "devices" in argv or "mockup" in argv:
                devices(d, DEVICES[:2] if "mockup" in argv else DEVICES)
                if "devices" in argv:
                    chat(d)
            if "devices" in argv or "mockup" in argv or "chat" in argv:
                errors = [e for e in script_errors(s.console()) if "Hud" in e or "Ui." in e or "Spring" in e]
                check("no HUD script errors", not errors, "; ".join(errors)[:600])
                return
            r = read(d)
            want = {"Menu", "Backpack", "Quests", "DepthMeter", "Compass", "Hotbar"}
            have = set(r.get("parts", []))
            check("the HUD builds", r.get("gui") and want <= have, "visible: %s" % sorted(have))
            check("the HUD stays small", 0 < r.get("guiObjects", 0) <= BUDGET, "%s GuiObjects" % r.get("guiObjects"))
            check("the HUD scales to the screen", r.get("scale", 0) > 0.7, "UIScale %.2f" % r.get("scale", 0))
            check("no text Roblox's Text Size setting could resize", r.get("loose") == 0,
                  "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
            d.shot("hud_play")

            for action, title in (("Backpack", "Backpack"), ("Shop", "Shop"), ("Sell", "Sell"), ("Guide", "Backpack")):
                press(d, action)
                time.sleep(0.8)
                r = read(d)
                check("%s opens its window" % action, r.get("window") and r.get("title") == title,
                      "window %s, title %r" % (r.get("window"), r.get("title")))
                check("%s: none of its text could be resized either" % action, r.get("loose") == 0,
                      "%s loose, first %s" % (r.get("loose"), r.get("looseWhich")))
                d.shot("hud_" + action.lower())
            press(d, "Guide")
            time.sleep(0.9)
            r = read(d)
            check("the same key closes it", not r.get("window"), "window %s" % r.get("window"))

            press(d, "Slot3")
            time.sleep(0.4)
            r = read(d)
            check("a number key picks its slot", r.get("lifted") == ["Slot3"],
                  "lifted %s" % r.get("lifted"))
            press(d, "Quests")
            time.sleep(0.6)
            d.shot("hud_quests_folded")
            press(d, "Quests")
            time.sleep(0.4)
            devices(d, DEVICES)
            chat(d)

            errors = [e for e in script_errors(s.console()) if "Hud" in e or "Ui." in e or "Spring" in e]
            check("no HUD script errors", not errors, "; ".join(errors)[:600])
        finally:
            if not keep:
                print(s.play(False))
    print_summary()


def print_summary():
    failed = [n for n, ok, _ in results if not ok]
    print("%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
