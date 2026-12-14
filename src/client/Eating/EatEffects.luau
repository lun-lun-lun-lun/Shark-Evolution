--!strict
-- Spec: wiki/systems/eating-and-bites.md (Eat effect), wiki/systems/ui.md (World markers)
-- What eating looks like: a quick burst of red cubes, each with Roblox's own stud on its faces, that fade within about a
-- second (never realistic blood), a far bigger one when a chunk comes off, spurts while the teeth are in, toasts on the
-- HUD's alert line, and a red glow round the screen's edges when the shark is hit. The glow is the HUD mockup's
-- (.hurtflash, ui.md), sized with the HUD. Everything comes from a small pool; nothing is made per eat.
-- No words rise from the bite (the user, 2026-11-13: "No more unnecessary subtitles or 'quip' text ever. I notice it
-- when im eating fish"): the popups ("+1.7%", "needs S", "too big", "a whole hoop", "hit by a barracuda") went.
--
-- What it costs follows the quality level (Quality.now.gore): the share of each burst's cubes that's thrown, and of the
-- pool that's made. A burst nobody could see isn't thrown at all. A frame with cubes flying looks only at those, keeps
-- where each one is itself (nothing is read back from the engine), and writes a cube's fade only when it moves a step.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Probe =
	require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Perf"):WaitForChild("Probe"))

local Theme = require(script.Parent.Parent:WaitForChild("Hud"):WaitForChild("Theme"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))

local EatEffects = {}

local BITS = 120 -- pooled blood bits, with every one thrown (Quality's `gore` share of them otherwise)
local BITS_PER_EAT = 6
local BIT_LIFE = 0.8 -- seconds
local BIT_SPEED = 1.6 -- the burst's speed, in prey lengths a second
local BIT_DRAG = 3 -- a second: how fast a cube slows
-- However small the prey, its burst moves as if it were this long, or cubes this big would sit on top of each other.
local MOTION_MIN = 4
-- A cube's faces show Roblox's own stud, a surface of a Plastic part, which never scales: one stud to a stud of size. A side
-- from STUD_SIDE[1] to STUD_SIDE[2] shows just the one on each face; under that it's cut off, and over it the next one shows.
-- So that's the range for most of them (the user: "not all the same orientation and size", "one stud on each face
-- preferably"). Big prey also throws BIG_SHARE of whole cubes up to BIG_PER_SIZE of its `size` long and BIG_MAX studs, which
-- show several, tiled exactly.
local STUD_SIDE = { 0.85, 1.25 }
local BIG_SHARE = 0.3
local BIG_PER_SIZE = 0.25
local BIG_MAX = 4
-- Each spins about its own axis at SPIN radians a second (slowest, fastest).
local SPIN = { 1.5, 7 }
-- A chunk coming off: GORE_BITS cubes, most of them along the way it's thrown, at up to GORE_SPEED sizes a second, for up to
-- GORE_LIFE seconds.
local GORE_BITS = 28
local GORE_SPEED = 3
local GORE_LIFE = 1.15
-- Teeth in it: SPURT_BITS cubes at a time.
local SPURT_BITS = 2
-- A cube fades out as the square of its age, in steps, its Transparency written only as it comes to the next: the ramp
-- was a write a cube a frame, and a see-through cube from its first frame. FADE_STEPS by quality level: 16 at the two
-- top levels, each a sixteenth, finer than the ramp's own last frames were at 30 a second (a twelfth), so it reads as
-- the ramp did; 6 at the two lowest, where a cube is solid for the first two fifths of its life.
local FADE_STEPS: { [number]: number } = { [0] = 6, [1] = 6, [2] = 16, [3] = 16 }
-- A burst nobody could see isn't thrown (rendering: what can't be on screen isn't animated). Within SEEN_NEAR studs of
-- the camera, by quality level, it always is: the camera can swing round to it before it's gone. Further off it's
-- thrown only if some of it could be in view, taking its cubes to get BURST_REACH of the size they move by from its
-- middle; and at the low levels only if its biggest cube is more than SPECK of its distance across (a few pixels on a
-- phone, through the sea's haze).
local SEEN_NEAR = { [0] = 80, [1] = 120, [2] = 200, [3] = 300 }
local SPECK = { [0] = 0.006, [1] = 0.004, [2] = 0, [3] = 0 }
local BURST_REACH = 2.5
local FLASH_LIFE = 0.7 -- the mockup's .hurtflash: in by 0.15 of its time, then out
local FLASH_REDUCED = 0.3 -- with reduce motion it shows this long, without fading
local FLASH_BAND = 110 -- mockup pixels: the glow's reach in from the edge (a 90 px blur on a 20 px spread)

-- The water eats any green in a red and turns it brown (testing-and-performance), so these have next to none.
local RED = Color3.fromRGB(205, 8, 28)
local RED_DARK = Color3.fromRGB(140, 0, 18)
local RED_BRIGHT = Color3.fromRGB(255, 22, 34)
local DANGER = Color3.fromRGB(255, 77, 94) -- the hurt glow, rgba(255, 77, 94, 0.55) in the mockup

type Bit = {
	part: Part,
	on: boolean, -- flying (its part is in the folder, and it's in `flying`)
	frame: CFrame, -- where it is: kept here, so a frame never asks the engine
	velocity: Vector3,
	born: number,
	life: number,
	axis: Vector3, -- what it spins about, and how fast
	spin: number,
	shade: number, -- the fade step its Transparency was last written at, 0 for solid
}

local folder: Folder
-- The pool: `ring` of them at this quality level, thrown in turn. Those past it (the level fell while they flew) go as
-- they land.
local bits: { Bit } = {}
local ring = 0
local nextBit = 1
-- The bits flying, 1 to `flyingCount`, in no order: a frame looks at these and no others.
local flying: { Bit } = {}
local flyingCount = 0
local fadeSteps = 16 -- FADE_STEPS at this quality level
local flash: { Frame } = {}
local flashBorn = -math.huge
local flashing = false
local rng = Random.new()
local moveParts: { BasePart } = {}
local moveCFrames: { CFrame } = {}

local function newBit(): Bit
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	-- Roblox only draws a part's surfaces on some materials, and not SmoothPlastic.
	part.Material = Enum.Material.Plastic
	part.TopSurface = Enum.SurfaceType.Studs
	part.BottomSurface = Enum.SurfaceType.Studs
	part.FrontSurface = Enum.SurfaceType.Studs
	part.BackSurface = Enum.SurfaceType.Studs
	part.LeftSurface = Enum.SurfaceType.Studs
	part.RightSurface = Enum.SurfaceType.Studs
	part.Color = RED
	return {
		part = part,
		on = false,
		frame = CFrame.identity,
		velocity = Vector3.zero,
		born = 0,
		life = BIT_LIFE,
		axis = Vector3.yAxis,
		spin = 0,
		shade = 0,
	}
end

-- Fits the pool to the quality level: Quality's `gore` share of BITS cubes. More are made as the level rises (here, not
-- in the middle of an eat); spare ones are destroyed as it falls, each once it has landed.
local function fit()
	ring = math.clamp(math.floor(BITS * Quality.now.gore + 0.5), 1, BITS)
	local steps = FADE_STEPS[Quality.pace] or 16
	if steps ~= fadeSteps then
		fadeSteps = steps
		-- a cube in the air is written afresh at its next frame: its step was counted in the old number
		for k = 1, flyingCount do
			flying[k].shade = -1
		end
	end
	for i = #bits + 1, ring do
		bits[i] = newBit()
	end
	for i = #bits, ring + 1, -1 do
		local spare = bits[i]
		if spare.on then
			break
		end
		spare.part:Destroy()
		bits[i] = nil
	end
	if nextBit > ring then
		nextBit = 1
	end
end

-- How many of `n` cubes are thrown at this quality level: Quality's `gore` share, and at least one.
local function share(n: number): number
	return math.max(1, math.floor(n * Quality.now.gore + 0.5))
end

-- Whether any of a burst at `position`, sized for `size`, could be seen (SEEN_NEAR, SPECK, above). The camera's view is
-- taken as the cone that holds all four of its corners, so it never says no to a burst that's on screen.
local function seen(position: Vector3, size: number): boolean
	local camera = workspace.CurrentCamera
	if not camera then
		return true
	end
	local level = Quality.pace
	local frame = camera.CFrame
	local offset = position - frame.Position
	local distance = offset.Magnitude
	local reach = BURST_REACH * math.max(size, MOTION_MIN) + BIG_MAX
	if distance <= (SEEN_NEAR[level] or math.huge) + reach then
		return true
	end
	if math.clamp(BIG_PER_SIZE * size, STUD_SIDE[2], BIG_MAX) < (SPECK[level] or 0) * distance then
		return false
	end
	local viewport = camera.ViewportSize
	local tanY = math.tan(math.rad(camera.FieldOfView) / 2)
	local tanX = tanY * (if viewport.X >= 2 and viewport.Y >= 2 then viewport.X / viewport.Y else 2.4)
	local widest = math.atan(math.sqrt(tanX * tanX + tanY * tanY))
	local off = math.acos(math.clamp(offset:Dot(frame.LookVector) / distance, -1, 1))
	return off <= widest + math.asin(reach / distance)
end

-- The next cube from the pool, placed: its own side and its own tumble, from `size`, what it's sized for; and a colour of
-- what's spilling, or one of the reds.
local function throwBit(position: Vector3, size: number, velocity: Vector3, life: number, colour: Color3?)
	local b = bits[nextBit]
	if not b then
		return -- not started yet
	end
	nextBit = nextBit % ring + 1
	local part = b.part
	local pick = rng:NextNumber()
	part.Color = colour or (if pick < 0.45 then RED elseif pick < 0.8 then RED_DARK else RED_BRIGHT)
	local most = math.min(math.floor(BIG_PER_SIZE * size), BIG_MAX)
	local s = if most >= 2 and rng:NextNumber() < BIG_SHARE
		then rng:NextInteger(2, most)
		else rng:NextNumber(STUD_SIDE[1], STUD_SIDE[2])
	b.born = os.clock()
	b.life = life
	b.velocity = velocity
	b.axis = rng:NextUnitVector()
	b.spin = rng:NextNumber(SPIN[1], SPIN[2])
	part.Size = Vector3.new(s, s, s)
	local frame = CFrame.fromAxisAngle(rng:NextUnitVector(), rng:NextNumber(0, 2 * math.pi)) + position
	b.frame = frame
	part.CFrame = frame
	if b.shade ~= 0 then
		b.shade = 0
		part.Transparency = 0
	end
	if not b.on then
		b.on = true
		part.Parent = folder
		flyingCount += 1
		flying[flyingCount] = b
	end
end

-- A burst of blocky blood at `position`, sized for prey `size` studs long, or whatever spills from it (`colour`).
function EatEffects.blood(position: Vector3, size: number, colour: Color3?)
	if not seen(position, size) then
		return
	end
	local moves = math.max(size, MOTION_MIN)
	for _ = 1, share(BITS_PER_EAT) do
		throwBit(
			position + rng:NextUnitVector() * (0.2 * moves),
			size,
			rng:NextUnitVector() * (BIT_SPEED * moves * rng:NextNumber(0.4, 1)),
			BIT_LIFE,
			colour
		)
	end
end

-- A little blood from a wound: one bit, not a burst.
function EatEffects.trickle(position: Vector3, size: number, colour: Color3?)
	if not seen(position, size) then
		return
	end
	local moves = math.max(size, 0.5 * MOTION_MIN)
	throwBit(
		position + rng:NextUnitVector() * (0.1 * moves),
		size,
		(rng:NextUnitVector() + Vector3.new(0, 0.4, 0)) * (0.4 * moves),
		BIT_LIFE,
		colour
	)
end

-- A chunk coming off, `size` being what it's sized for, most of it along `direction` (a unit vector).
function EatEffects.gore(position: Vector3, size: number, direction: Vector3, colour: Color3?)
	if not seen(position, size) then
		return
	end
	local moves = math.max(size, MOTION_MIN)
	for _ = 1, share(GORE_BITS) do
		throwBit(
			position + rng:NextUnitVector() * (0.15 * moves),
			size,
			(direction + rng:NextUnitVector() * 0.9) * (GORE_SPEED * moves * rng:NextNumber(0.25, 1)),
			rng:NextNumber(0.6, 1) * GORE_LIFE,
			colour
		)
	end
end

-- A spurt from where the teeth are in, thrown out along `direction` (a unit vector).
function EatEffects.spurt(position: Vector3, size: number, direction: Vector3, colour: Color3?)
	if not seen(position, size) then
		return
	end
	local moves = math.max(size, 0.5 * MOTION_MIN)
	for _ = 1, share(SPURT_BITS) do
		throwBit(
			position + rng:NextUnitVector() * (0.1 * moves),
			size,
			(direction + rng:NextUnitVector() * 0.7) * (1.6 * moves * rng:NextNumber(0.4, 1)),
			rng:NextNumber(0.45, 0.8),
			colour
		)
	end
end

-- Where toasts go: the HUD's alert line (init.client.luau sets it).
EatEffects.onToast = nil :: ((string) -> ())?

function EatEffects.toast(text: string)
	local hook = EatEffects.onToast
	if hook then
		hook(text)
	end
end

-- Called when your shark is hit, as the glow flashes (your rider flinches: RiderLooks).
EatEffects.onHurt = nil :: (() -> ())?

function EatEffects.hurt()
	local hook = EatEffects.onHurt
	if hook then
		hook()
	end
	flashBorn = os.clock()
	flashing = true
	local band = math.floor(FLASH_BAND * Theme.scale + 0.5)
	flash[1].Size = UDim2.new(0, band, 1, 0)
	flash[2].Size = UDim2.new(0, band, 1, 0)
	flash[3].Size = UDim2.new(1, 0, 0, band)
	flash[4].Size = UDim2.new(1, 0, 0, band)
	for _, f in flash do
		f.Visible = true
	end
end

local function update(dt: number)
	if flyingCount == 0 and not flashing then
		return
	end
	local now = os.clock()
	if flyingCount > 0 then
		-- every cube slows by the same share in a frame
		local slow = math.exp(-BIT_DRAG * dt)
		local moved = 0
		local landed = false
		table.clear(moveParts)
		table.clear(moveCFrames)
		-- from the last, so one that lands hands its place to one already looked at
		for k = flyingCount, 1, -1 do
			local b = flying[k]
			local age = now - b.born
			if age > b.life then
				b.part.Parent = nil
				b.on = false
				flying[k] = flying[flyingCount]
				flying[flyingCount] = nil
				flyingCount -= 1
				landed = true
				continue
			end
			local velocity = b.velocity * slow
			b.velocity = velocity
			local frame = (b.frame + velocity * dt) * CFrame.fromAxisAngle(b.axis, b.spin * dt)
			b.frame = frame
			moved += 1
			moveParts[moved] = b.part
			moveCFrames[moved] = frame
			local u = age / b.life
			local shade = math.floor(u * u * fadeSteps)
			if shade ~= b.shade then
				b.shade = shade
				b.part.Transparency = shade / fadeSteps
			end
		end
		if moved > 0 then
			workspace:BulkMoveTo(moveParts, moveCFrames, Enum.BulkMoveMode.FireCFrameChanged)
		end
		if landed and #bits > ring then
			fit()
		end
	end
	if flashing then
		local t = now - flashBorn
		local a
		if Theme.reduce then
			a = if t < FLASH_REDUCED then 1 else 0
		else
			local u = t / FLASH_LIFE
			a = if u < 0.15 then u / 0.15 elseif u < 1 then 1 - (u - 0.15) / 0.85 else 0
		end
		flashing = a > 0
		for _, f in flash do
			f.Visible = flashing
			f.BackgroundTransparency = 1 - a
		end
	end
end

function EatEffects.start()
	folder = Instance.new("Folder")
	folder.Name = "EatEffects"
	folder.Parent = workspace
	fit()
	Quality.onChange(function()
		fit()
	end)

	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

	-- the hurt glow: a band along each edge, coral fading inwards, as the mockup's inset shadow
	local screen = Instance.new("ScreenGui")
	screen.Name = "HurtFlash"
	screen.ResetOnSpawn = false
	screen.ScreenInsets = Enum.ScreenInsets.None
	screen.DisplayOrder = 5
	local fade = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.63),
		NumberSequenceKeypoint.new(0.18, 0.725),
		NumberSequenceKeypoint.new(0.41, 0.91),
		NumberSequenceKeypoint.new(1, 1),
	})
	for k, edge in { { 0, 0, 0 }, { 1, 0, 180 }, { 0, 0, 90 }, { 0, 1, 270 } } do
		local f = Instance.new("Frame")
		f.Name = "Edge" .. k
		f.AnchorPoint = Vector2.new(edge[1], edge[2])
		f.Position = UDim2.fromScale(edge[1], edge[2])
		f.BackgroundColor3 = DANGER
		f.BorderSizePixel = 0
		f.Visible = false
		local g = Instance.new("UIGradient")
		g.Rotation = edge[3]
		g.Transparency = fade
		g.Parent = f
		f.Parent = screen
		table.insert(flash, f)
	end
	screen.Parent = playerGui

	Probe.connect(RunService.PreRender, "EatEffects", update)
end

return EatEffects
