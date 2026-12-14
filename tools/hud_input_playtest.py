"""The HUD's behaviour in Studio's play mode with real input: Studio's MCP moves Roblox's own mouse and presses its keys
(user_mouse_input, user_keyboard_input), so presses go through Roblox's real input dispatch, Esc opens Roblox's real
menu, and nothing is called straight. It checks the things offline can only model (wiki/systems/ui.md, What closes
what): a tap on an item inside an open window leaves it open, a tap on a hotbar slot over one does too, cash's +
shows the shop and doesn't toggle it, the confirm is modal, a hold opens a card and a tap away closes it, and Esc,
opening Roblox's menu, closes the HUD's window.

    SE_STUDIO_NAME=HudLocal python tools/hud_input_playtest.py

Run it on a local copy (`lune run tools/place_local.luau ... --map`) or a place with the game's scripts installed. It
plays, checks, and stops play. Nothing is saved or published. The state is read from the HUD's instances (a Client
execute_luau can't require the HUD's modules).
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from playtest import check, results  # noqa: E402
from studio import Studio, script_errors  # noqa: E402

ROOT = "LocalPlayer.PlayerGui.Hud.Safe.Root"

READ = """
local gui = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("Hud")
local root = gui and gui:FindFirstChild("Root", true)
local out = { hud = root ~= nil }
if root then
	local win = root:FindFirstChild("Window")
	out.window = win ~= nil and win.Visible
	local title = win and win:FindFirstChild("Header") and win.Header:FindFirstChild("Title")
	out.title = title and title.Text or ""
	local picked = win and win:FindFirstChild("Picked", true)
	local name = picked and picked:FindFirstChild("Name")
	out.picked = name and name.Text or nil
	local confirm = root:FindFirstChild("Confirm")
	out.confirm = confirm ~= nil and confirm.Interactable ~= false
	local yes = confirm and confirm:FindFirstChild("Yes", true)
	out.yes = yes and yes.Text or nil
	local card = root:FindFirstChild("Card")
	out.card = card ~= nil and card.Interactable ~= false
	local cash = root:FindFirstChild("Cash")
	local amount = cash and cash:FindFirstChild("Amount")
	out.cash = amount and amount.Text or nil
	local lifted = {}
	local bar = root:FindFirstChild("Hotbar")
	for _, d in (bar and bar:GetDescendants() or {}) do
		if d:IsA("Frame") and d.Name == "Box" and d.Position.Y.Offset < -1 then
			table.insert(lifted, d.Parent.Name)
		end
	end
	out.lifted = lifted
end
out.menu = game:GetService("GuiService").MenuIsOpen

return game:GetService("HttpService"):JSONEncode(out)
"""


class Player:
    def __init__(self, s: Studio):
        self.s = s

    def read(self) -> dict:
        text = self.s.run(READ, "Client")
        start = text.find("{")
        return json.loads(text[start:text.rfind("}") + 1]) if start >= 0 else {}

    def mouse(self, actions: list[dict]):
        self.s.call("user_mouse_input", {"actions": actions, "datamodel_type": "Client"})

    # The mouse comes to rest on what it clicks a moment before the click, as a hand's does: moved and clicked in the
    # same instant, Roblox can hear the move after the press began, which reads as a press that slid.
    def click(self, path: str, settle: float = 0.8):
        self.mouse([{"action": "moveTo", "instance_path": ROOT + "." + path},
                    {"action": "wait", "wait_time_ms": 150},
                    {"action": "mouseButtonClick", "mouse_button": "left"}])
        time.sleep(settle)

    def hold(self, path: str, ms: int = 700, settle: float = 0.6):
        self.mouse([{"action": "moveTo", "instance_path": ROOT + "." + path},
                    {"action": "wait", "wait_time_ms": 150},
                    {"action": "mouseButtonDown", "mouse_button": "left"},
                    {"action": "wait", "wait_time_ms": ms},
                    {"action": "mouseButtonUp", "mouse_button": "left"}])
        time.sleep(settle)

    def click_at(self, x: float, y: float, settle: float = 0.8):
        self.mouse([{"action": "moveTo", "x": x, "y": y}, {"action": "mouseButtonClick", "mouse_button": "left"}])
        time.sleep(settle)

    def key(self, code: str, settle: float = 0.8):
        self.s.call("user_keyboard_input", {"actions": [{"action": "keyPress", "key_code": code}],
                                            "datamodel_type": "Client"})
        time.sleep(settle)


def main(argv: list[str]):
    with Studio() as s:
        p = Player(s)
        print(s.play(True))
        time.sleep(8)
        r = {}
        for _ in range(30):
            r = p.read()
            if r.get("hud"):
                break
            time.sleep(1)
        check("the HUD is up", r.get("hud") is True, json.dumps(r)[:200])
        # Over the top right of the game view, in Roblox's own UI, lie two things that take the clicks there (the
        # window's X on a short screen) though little or nothing of them shows: the Rojo plugin's notifications (Studio
        # only: a player has no Rojo) and Roblox's Performance Stats bar, 222 x 42 under the top bar (on in this Studio;
        # a player sees it only by turning it on in Roblox's settings). Both go for the test.
        print(s.run('local core = game:GetService("CoreGui") local out = {} '
                    'local rojo = core:FindFirstChild("RojoNotifications") '
                    'if rojo then rojo.Enabled = false table.insert(out, "Rojo notifications off") end '
                    'local stats = core:FindFirstChild("PerformanceStats", true) '
                    'if stats and stats:IsA("GuiObject") then stats.Visible = false table.insert(out, "Performance Stats off") end '
                    'return table.concat(out, ", ")', "Client"))
        try:
            p.click("Backpack")
            r = p.read()
            check("a click on the Backpack opens it", r.get("window") and r.get("title") == "Backpack", json.dumps(r))
            chat = s.run('local ok, on = pcall(function() return game:GetService("StarterGui"):GetCore("ChatActive") end) '
                         'return tostring(ok and on)', "Client")
            check("Roblox's chat steps aside while the window is open over it", "false" in chat, chat)
            p.click("Window.Body.Items.Grid.chum")
            r = p.read()
            check("a click on an item inside the open backpack (where chat was) picks it and leaves the window open",
                  r.get("window") and r.get("picked") == "Chum Bucket", json.dumps(r))
            p.click("Hotbar.Slot7.Box")
            r = p.read()
            check("a click on an empty slot with the backpack open leaves it open", r.get("window") is True,
                  json.dumps(r))
            p.click("Hotbar.Slot2.Box")
            r = p.read()
            check("a click on a hotbar slot over the open window uses it and leaves the window open",
                  r.get("window") is True and r.get("lifted") == ["Slot2"], json.dumps(r))
            p.click("Cash")
            r = p.read()
            check("cash's + over the backpack shows the shop", r.get("window") and r.get("title") == "Shop", json.dumps(r))
            p.click("Cash")
            r = p.read()
            check("cash's + again leaves the shop open", r.get("window") and r.get("title") == "Shop", json.dumps(r))
            cash = r.get("cash")
            p.click("Window.Body.Cards.chum.Price")
            r = p.read()
            check("a click on a price asks first, naming the price", r.get("confirm") and r.get("yes") == "buy $120",
                  json.dumps(r))
            p.click("Window.Body.Cards.flare.Price")
            r = p.read()
            check("with the confirm up, a click on another price behind it only cancels the confirm",
                  not r.get("confirm") and r.get("window") and r.get("title") == "Shop" and r.get("cash") == cash,
                  json.dumps(r))
            p.key("Escape", settle=1.2)
            r = p.read()
            check("Esc opens Roblox's menu and the HUD's window closes with it",
                  r.get("menu") is True and not r.get("window"), json.dumps(r))
            p.key("Escape", settle=1.0)
            r = p.read()
            check("Esc again closes Roblox's menu, the window still closed", not r.get("menu") and not r.get("window"),
                  json.dumps(r))
            chat = s.run('local ok, on = pcall(function() return game:GetService("StarterGui"):GetCore("ChatActive") end) '
                         'return tostring(ok and on)', "Client")
            check("Roblox's chat is back once the window has closed", "true" in chat, chat)
            p.hold("Hotbar.Slot2.Box", 750)
            r = p.read()
            check("holding a slot opens its card", r.get("card") is True, json.dumps(r))
            p.click("Hotbar.Slot5.Box")
            r = p.read()
            check("a click elsewhere closes the card (and uses that slot)", not r.get("card") and r.get("lifted") == ["Slot5"],
                  json.dumps(r))
            p.click("Backpack")
            p.click("Window.Header.Close", settle=1.0)
            r = p.read()
            check("the window's X closes it", not r.get("window"), json.dumps(r))
        finally:
            errors = [e for e in script_errors(s.console()) if "Hud" in e]
            check("no HUD script errors", not errors, "; ".join(errors)[:500])
            print(s.play(False))
    failed = [n for n, ok, _ in results if not ok]
    print("%d passed, %d failed" % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    main(sys.argv)
