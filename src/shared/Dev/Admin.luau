--!strict
-- Spec: wiki/systems/architecture.md (Admin commands)
-- Who may use the admin commands (switching sharks, growing, a hunter now, spawning, infinite boost, the moves): in
-- Studio, anyone; in a live server, the experience's owner, when a user owns it (the developer, who asked on
-- 2026-11-12 to "press buttons to switch sharks and do the other admin stuff", on a phone). The server decides with
-- this for every admin event; the client only uses it to show the panel.

local RunService = game:GetService("RunService")

local Admin = {}

function Admin.allowed(player: Player): boolean
	if RunService:IsStudio() then
		return true
	end
	return game.CreatorType == Enum.CreatorType.User and game.CreatorId ~= 0 and player.UserId == game.CreatorId
end

return Admin
