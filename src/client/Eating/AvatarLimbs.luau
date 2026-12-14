--!strict
-- Spec: wiki/systems/people.md (Bitten), wiki/systems/sections-and-skeletons.md
-- Takes limbs and parts of limbs off a person: a Roblox avatar, R15 or R6. The server speaks one list for both
-- (Sections.HUMANOID: hand, forearm and upper arm of each arm, foot, shin and thigh of each leg, then the head and
-- body). On R15 each is a part of its own, hidden with whatever it wears. On R6 an arm or a leg is one part, so losing
-- part of it shortens that part from its far end, moving its joint so its top stays on its shoulder or hip; a limb in a
-- CharacterMesh can't shorten, and goes whole. Nothing here adds flesh or bones to a person: a limb simply comes away.
-- Everything is put back when the avatar goes back in its pool.

local AvatarLimbs = {}

type Limb = {
	part: BasePart,
	joint: Motor6D?,
	size: Vector3,
	c1: CFrame,
	meshed: boolean, -- wears a CharacterMesh: it can't shorten
}

export type State = {
	model: Model,
	rig: string,
	parts: { [number]: BasePart? }, -- R15: bit to part
	limbs: { [string]: Limb }, -- R6: by name
	worn: { [BasePart]: { BasePart } }, -- what's attached to each part
	mask: number,
}

-- The bits of each limb in Sections.HUMANOID, far end first.
local R15_BITS: { [number]: string } = {
	[1] = "LeftHand",
	[2] = "LeftLowerArm",
	[3] = "LeftUpperArm",
	[4] = "RightHand",
	[5] = "RightLowerArm",
	[6] = "RightUpperArm",
	[7] = "LeftFoot",
	[8] = "LeftLowerLeg",
	[9] = "LeftUpperLeg",
	[10] = "RightFoot",
	[11] = "RightLowerLeg",
	[12] = "RightUpperLeg",
}
local R6_LIMBS: { { name: string, joint: string, bits: { number } } } = {
	{ name = "Left Arm", joint = "Left Shoulder", bits = { 1, 2, 3 } },
	{ name = "Right Arm", joint = "Right Shoulder", bits = { 4, 5, 6 } },
	{ name = "Left Leg", joint = "Left Hip", bits = { 7, 8, 9 } },
	{ name = "Right Leg", joint = "Right Hip", bits = { 10, 11, 12 } },
}
-- How much of an R6 limb's length each part of it is, far end first.
local R6_SHARES = { 0.2, 0.35, 0.45 }

local function hide(state: State, part: BasePart, on: boolean)
	part.LocalTransparencyModifier = if on then 1 else 0
	local worn = state.worn[part]
	if worn then
		for _, handle in worn do
			handle.LocalTransparencyModifier = if on then 1 else 0
		end
	end
end

-- Readies a cloned avatar for losing limbs.
function AvatarLimbs.attach(model: Model): State
	local rig = model:GetAttribute("Rig")
	local state: State = {
		model = model,
		rig = if rig == "R6" then "R6" else "R15",
		parts = {},
		limbs = {},
		worn = {},
		mask = 0xFFFFFFFF,
	}
	for _, child in model:GetChildren() do
		if child:IsA("Accessory") then
			local handle = child:FindFirstChild("Handle")
			if handle and handle:IsA("BasePart") then
				for _, weld in handle:GetChildren() do
					if weld:IsA("Weld") and weld.Part1 then
						local on = weld.Part1 :: BasePart
						local list = state.worn[on] or {}
						state.worn[on] = list
						table.insert(list, handle)
					end
				end
			end
		end
	end
	if state.rig == "R15" then
		for bit, name in R15_BITS do
			local part = model:FindFirstChild(name)
			if part and part:IsA("BasePart") then
				state.parts[bit] = part
			end
		end
	else
		local meshed: { [string]: boolean } = {}
		for _, child in model:GetChildren() do
			if child:IsA("CharacterMesh") then
				meshed[child.BodyPart.Name] = true
			end
		end
		local torso = model:FindFirstChild("Torso")
		for _, entry in R6_LIMBS do
			local part = model:FindFirstChild(entry.name)
			if part and part:IsA("BasePart") then
				local joint = torso and torso:FindFirstChild(entry.joint)
				local motor = if joint and joint:IsA("Motor6D") then joint else nil
				state.limbs[entry.name] = {
					part = part,
					joint = motor,
					size = part.Size,
					c1 = if motor then motor.C1 else CFrame.identity,
					meshed = meshed[string.gsub(entry.name, " ", "")] == true,
				}
			end
		end
	end
	return state
end

local function has(mask: number, bit: number): boolean
	return bit32.extract(mask, bit - 1) == 1
end

-- Shows what `mask` says is still on. Returns nothing; a part that just came off is for the caller to fly into the
-- mouth (partFor).
function AvatarLimbs.setMask(state: State, mask: number)
	state.mask = mask
	if state.rig == "R15" then
		for bit, part in state.parts do
			if part then
				hide(state, part, not has(mask, bit))
			end
		end
		return
	end
	for _, entry in R6_LIMBS do
		local limb = state.limbs[entry.name]
		if not limb then
			continue
		end
		-- How much of the limb is left: its far parts have gone first, as the shares say.
		local kept = 0
		local whole = true
		for k, bit in entry.bits do
			if has(mask, bit) then
				kept += R6_SHARES[k]
			else
				whole = false
			end
		end
		if kept <= 1e-3 or (limb.meshed and not whole) then
			hide(state, limb.part, true)
			continue
		end
		hide(state, limb.part, false)
		local length = limb.size.Y * kept
		local d = limb.size.Y - length
		limb.part.Size = Vector3.new(limb.size.X, length, limb.size.Z)
		-- Its top stays where it was: the joint is d/2 lower in the shortened limb's frame.
		local joint = limb.joint
		if joint then
			joint.C1 = CFrame.new(0, -d / 2, 0) * limb.c1
		end
	end
end

-- The part that carries section `bit`, for drawing it coming away.
function AvatarLimbs.partFor(state: State, bit: number): BasePart?
	if state.rig == "R15" then
		return state.parts[bit]
	end
	for _, entry in R6_LIMBS do
		if table.find(entry.bits, bit) then
			local limb = state.limbs[entry.name]
			return if limb then limb.part else nil
		end
	end
	return nil
end

-- Puts everything back, for the pool.
function AvatarLimbs.restore(state: State)
	state.mask = 0xFFFFFFFF
	for _, part in state.parts do
		if part then
			hide(state, part, false)
		end
	end
	for _, limb in state.limbs do
		hide(state, limb.part, false)
		limb.part.Size = limb.size
		local joint = limb.joint
		if joint then
			joint.C1 = limb.c1
		end
	end
end

return AvatarLimbs
