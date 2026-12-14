--!strict
-- Spec: wiki/systems/riders.md (Building the avatar)
-- Takes out of an avatar what Roblox builds into every character and nothing here reads, before it becomes a template
-- every client copies: riders (RiderService) and people (PeopleService).
--
-- An R15 avatar comes with a Vector3Value under every part and attachment (OriginalSize, OriginalPosition: what the
-- Humanoid rescales from when a body scale changes), the six body-scale NumberValues, a NoCollisionConstraint between
-- neighbouring limbs, a WrapTarget cage on every body part, and the HumanoidDescription it was built from with its
-- children. The game never changes a body scale (a rider is sized with Model:ScaleTo, which reads none of these), its
-- avatars collide with nothing, and a cage is only for layered clothing to wrap round. Without them the developer's
-- own avatar went from 229 instances to 109 as R15 and 57 to 46 as R6, and stood exactly as before, at rest and
-- scaled 1.7 times, with nothing put back by its Humanoid (Studio's play mode, 2026-11-14). Each template replicates
-- to every client, and every rider and person drawn is a copy of one, so that's about half the instances of every
-- avatar in the server, on the server and on each client.
--
-- A rider's template loses two things more (`posed`, since 2026-11-21): its Animator, and the BallSocketConstraints the
-- Avatar Joint Upgrade puts beside each joint to limit it when nothing poses it (14 on an R15). Every client's copy of
-- a rider already destroyed the one and switched the others off before it was drawn (RiderLooks), since the rider's
-- pose is written to its joints every frame and nothing plays on it; so the template carried 15 instances of every
-- player's avatar to every client only for each copy to be rid of them. People keep both: they play Roblox's own
-- animations through their Animator (PeopleLooks).

local AvatarTrim = {}

-- Trims `model`, a character as Players:CreateHumanoidModelFromDescriptionAsync made it. Returns how many instances
-- went. posed: true for an avatar that's only ever posed joint by joint by the game (a rider), whose Animator and
-- joint limits go too; left out, those stay.
function AvatarTrim.trim(model: Model, posed: boolean?): number
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		-- (before its scale values go: with this on, the Humanoid would rescale the body as each one went)
		pcall(function()
			humanoid.AutomaticScalingEnabled = false
		end)
	end
	-- cages stay on an avatar that wears layered clothing: the clothing wraps round them
	local layered = model:FindFirstChildWhichIsA("WrapLayer", true) ~= nil
	local gone = 0
	for _, d in model:GetDescendants() do
		if
			(d:IsA("Vector3Value") and (d.Name == "OriginalSize" or d.Name == "OriginalPosition"))
			or (d:IsA("StringValue") and d.Name == "AvatarPartScaleType")
			or d:IsA("NoCollisionConstraint")
			or d:IsA("HumanoidDescription")
			or (d:IsA("NumberValue") and d.Parent == humanoid)
			or (not layered and d:IsA("WrapTarget"))
			or (posed and (d:IsA("BallSocketConstraint") or d:IsA("Animator")))
		then
			-- (a description's children go with it: counted as they're met, where they've not gone already)
			if d.Parent then
				gone += 1 + #d:GetDescendants()
				d:Destroy()
			end
		end
	end
	return gone
end

return AvatarTrim
