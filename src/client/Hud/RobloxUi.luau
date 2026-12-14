--!strict
-- Spec: wiki/systems/ui.md (Roblox's own UI)
-- Roblox's own UI beside the HUD. The player list goes: the depth meter swaps to the HUD's own player board (Tab, or a
-- tap on its bar), and Roblox's menu still lists everyone, to report or block them. Chat stays where Roblox puts it,
-- in the top left, at its own size, in the HUD's type and colours, and the HUD moves out of its way while it's open
-- (the user, 2026-11-08: "You can let the UI move with chat"): Hud asks chatBox where it is.

local GuiService = game:GetService("GuiService")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")

local Theme = require(script.Parent.Theme)

local RobloxUi = {}

local function style()
	local window = TextChatService:FindFirstChildOfClass("ChatWindowConfiguration")
	if window then
		pcall(function()
			window.HorizontalAlignment = Enum.HorizontalAlignment.Left
			window.VerticalAlignment = Enum.VerticalAlignment.Top
			window.WidthScale = 1
			window.HeightScale = 1
			window.BackgroundColor3 = Theme.C.c2
			window.BackgroundTransparency = 0.35
			window.FontFace = Theme.BODY
			window.TextColor3 = Theme.C.ink
			window.TextStrokeColor3 = Theme.C.stroke
			window.TextStrokeTransparency = 0.4
		end)
	end
	local bar = TextChatService:FindFirstChildOfClass("ChatInputBarConfiguration")
	if bar then
		pcall(function()
			bar.BackgroundColor3 = Theme.C.well
			bar.BackgroundTransparency = 0.3
			bar.FontFace = Theme.BODY
			bar.TextColor3 = Theme.C.ink
			bar.PlaceholderColor3 = Theme.C.inkDim
			bar.TextStrokeColor3 = Theme.C.stroke
			bar.TextStrokeTransparency = 0.6
		end)
	end
end

local function chatActive(): any
	return StarterGui:GetCore("ChatActive")
end

-- Chat's box on the screen while it's open, in AbsolutePosition pixels: its messages and its input bar together (the
-- window's decorative bevel isn't in them, so the HUD keeps a gap). Nil while it's closed. Roblox has no event for
-- the chat button opening and closing it, so the HUD asks (Hud's aimChat: at VALUE_HZ while it's open or the HUD is
-- moving for it, a third as often while it's shut): the window's size, which is 0 until it first opens, and then
-- GetCore's ChatActive. The size is asked first: GetCore, in its pcall, was most of what asking cost, a third of the
-- HUD's script time in a profile (2026-11-09), and a player who never opens chat is never asked it.
function RobloxUi.chatBox(): (Vector2?, Vector2?)
	local window = TextChatService:FindFirstChildOfClass("ChatWindowConfiguration")
	if not window or not window.Enabled then
		return nil, nil
	end
	local size = window.AbsoluteSize
	if size.X <= 0 or size.Y <= 0 then
		return nil, nil
	end
	local ok, active = pcall(chatActive)
	if ok and active == false then
		return nil, nil
	end
	local a = window.AbsolutePosition
	local b = a + size
	local bar = TextChatService:FindFirstChildOfClass("ChatInputBarConfiguration")
	if bar and bar.Enabled and bar.AbsoluteSize.Y > 0 then
		a = a:Min(bar.AbsolutePosition)
		b = b:Max(bar.AbsolutePosition + bar.AbsoluteSize)
	end
	return a, b
end

-- While a HUD window is open over Roblox's chat window, chat steps aside: its window takes every click on it, even
-- with no messages showing, so the window's corner under it couldn't be pressed (Studio, 2026-11-12: a click on the
-- backpack's first item went to chat). Chat closes as the window opens over it, as menus in many games close it, and
-- opens again as the window closes, if it was the HUD that closed it. The player can open it again meanwhile.
local hidChat = false
function RobloxUi.clearFor(a: Vector2?, b: Vector2?)
	if a and b then
		local ca, cb = RobloxUi.chatBox()
		if ca and cb and ca.X < b.X and cb.X > a.X and ca.Y < b.Y and cb.Y > a.Y then
			hidChat = pcall(function()
				StarterGui:SetCore("ChatActive", false)
			end)
		end
	elseif hidChat then
		hidChat = false
		local function open()
			pcall(function()
				StarterGui:SetCore("ChatActive", true)
			end)
		end
		if GuiService.MenuIsOpen then
			-- Roblox's menu (Esc closed the window) puts chat back as it was when the menu opened, closed, as the menu
			-- itself closes: chat opens again once it has
			GuiService.MenuClosed:Once(function()
				task.delay(0.1, open)
			end)
		else
			open()
		end
	end
end

function RobloxUi.start()
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false)
	end)
	-- A shark has no character: no health bar, no backpack of tools and no emotes for Roblox to keep ready every frame.
	for _, unused in { Enum.CoreGuiType.Health, Enum.CoreGuiType.Backpack, Enum.CoreGuiType.EmotesMenu } do
		pcall(function()
			StarterGui:SetCoreGuiEnabled(unused, false)
		end)
	end
	style()
	-- the chat's settings can arrive after the client starts
	TextChatService.ChildAdded:Connect(function(child)
		if child:IsA("ChatWindowConfiguration") or child:IsA("ChatInputBarConfiguration") then
			style()
		end
	end)
end

return RobloxUi
