--!strict
-- Spec: wiki/systems/swim-effects.md
-- What a swimming shark leaves in the water, on this client: a ribbon of fine streaks off the tip of each tail lobe,
-- pectoral fin and second dorsal fin (C.TRAIL_SKIP's fins, the first dorsal, leave none), bubbles of many sizes shed
-- by its tail at speed, a ring of bubbles with a burst of streaks and bubbles where a boost starts, bubbles from its
-- jaws as it bites, and its rider's breath. It hangs off the drawn shark, read from the swimming body after it
-- and its rider are posed (SharkLooks.afterRiders): a fin's tip is where the body last swam it.
--
-- Everything is the engine's: Trails and ParticleEmitters on Attachments under one anchored part, moved to the tips
-- each frame. Particles come from Emit, never Rate, whose particles the lowest graphics levels don't draw. Cosmetic
-- only: nothing here feeds back into the game. How many sharks have effects, which fins trail and how many bubbles
-- come are the quality level's (Quality's fxSharks, fxTrails, fxBubbles), and a shark that can't be on screen, or
-- is drawn at rest, has none.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SwimBody = require(Shared:WaitForChild("Swim"):WaitForChild("SwimBody"))
local SwimStep = require(Shared:WaitForChild("Movement"):WaitForChild("SwimStep"))
local Probe = require(Shared:WaitForChild("Perf"):WaitForChild("Probe"))
local Quality = require(script.Parent.Parent:WaitForChild("Quality"))
local C = require(script.Parent:WaitForChild("SwimFxConfig"))
local RiderLooks = require(script.Parent:WaitForChild("RiderLooks"))
local SharkLooks = require(script.Parent:WaitForChild("SharkLooks"))

local SwimFx = {}

local LOBE, PECTORAL = SwimBody.FIN_LOBE, SwimBody.FIN_PECTORAL
-- Seconds between looks for sharks that have gone.
local SWEEP_EVERY = 2
local BITES: { [string]: boolean } = {}
for _, name in C.BITE_MOVES do
	BITES[name] = true
end
-- In Studio, your own shark's effects are counted on the player for playtests (tools/swimfx_playtest.py), every
-- DEBUG_EVERY seconds: DebugFxRibbons (ribbons on), DebugFxStrength (0 to 3), DebugFxBursts, DebugFxBites and
-- DebugFxBreaths (how many there have been), and DebugFxTrails (the bones its ribbons come off, with commas between).
local studio = RunService:IsStudio()
local DEBUG_EVERY = 0.1
local debugAt = 0
local bursts, bites, breaths = 0, 0, 0

type Ribbon = {
	fin: number, -- its fin's place in the swimming body's fins
	rank: number, -- the fxTrails it shows from: 1 a tail lobe, 2 a pectoral fin, 3 the second dorsal fin
	width: number, -- in shark lengths
	a0: Attachment,
	a1: Attachment,
	trail: Trail,
	on: boolean,
	strength: number, -- the fade it wears now, 1 to 3
	last: Vector3, -- where its tip was last frame
}

type Fx = {
	body: any, -- the swimming body it was built on: a rebuilt shark's is another
	fitted: number, -- the shark's length its sizes were last set for
	ratio: number, -- its bubbles' size against the reference's
	ribbons: { Ribbon },
	trails: string, -- the bones its ribbons come off, by name with commas between, for playtests
	lobes: { number }, -- the tail lobes' fins: the tail's bubbles come from between their tips
	tail: Attachment,
	bands: { ParticleEmitter }, -- the tail's bubbles, a band of sizes each (C.BUBBLE_BANDS)
	room: { number }, -- how deep under the surface each band's bubbles need letting go, studs (C.BUBBLE_ROOM)
	sparks: ParticleEmitter,
	ringArms: { Attachment }, -- the points round a boost's ring, put in place a frame before they spray
	ringSprays: { ParticleEmitter },
	ringPending: number, -- bubbles the ring sprays at the next frame, once its points are where they were put (0: none)
	ringSpeed: number, -- how fast the ring's bubbles leave, studs a second
	puffs: ParticleEmitter,
	mouth: Attachment,
	breath: ParticleEmitter,
	chomp: ParticleEmitter,
	biting: boolean, -- a bite was playing last frame
	avatar: Model?, -- its rider's, when its head was last found
	head: BasePart?,
	strength: number, -- how strong its ribbons are now, 0 (none) to 3
	surfaceY: number, -- the sea's height over it, and when that's next worked out (os.clock)
	surfaceAt: number,
	owedBubbles: number, -- studs travelled since the last bubble and streak
	owedSparks: number,
	owedPuffs: number,
	boost: number, -- its boost last frame
	burstAt: number, -- os.clock() from which a boost may burst again
	breathAt: number, -- os.clock() of its rider's next breath
	quiet: boolean, -- every ribbon is off
	idleAt: number, -- os.clock() from which it has had no turn (its shark off screen, at rest or one too many); 0 while it has
}

local anchor: Part
local all: { [Model]: Fx } = {}
local sweepAt = 0
local random = Random.new()

local function fade(clear: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.05, clear),
		NumberSequenceKeypoint.new(0.4, clear + (1 - clear) * 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
end

-- A ribbon's look by strength: made once, worn by every ribbon.
local RIBBON_FADES = { fade(C.TRAIL_CLEAR[1]), fade(C.TRAIL_CLEAR[2]), fade(C.TRAIL_CLEAR[3]) }
local RIBBON_WIDTH = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.55),
	NumberSequenceKeypoint.new(0.12, 1),
	NumberSequenceKeypoint.new(1, 0.45),
})
local RIBBON_COLOUR = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(150, 222, 255))
local BUBBLE_COLOUR = ColorSequence.new(Color3.fromRGB(232, 248, 255))
local BUBBLE_FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.07, 0.1),
	NumberSequenceKeypoint.new(0.75, 0.3),
	NumberSequenceKeypoint.new(1, 1),
})
local BUBBLE_WOBBLE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.18),
	NumberSequenceKeypoint.new(0.3, -0.14),
	NumberSequenceKeypoint.new(0.65, 0.1),
	NumberSequenceKeypoint.new(1, 0),
})
local SPARK_FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.1),
	NumberSequenceKeypoint.new(0.6, 0.35),
	NumberSequenceKeypoint.new(1, 1),
})
local PUFF_FADE = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.45),
	NumberSequenceKeypoint.new(0.5, 0.65),
	NumberSequenceKeypoint.new(1, 1),
})

-- Each band's chance, smallest first, summed.
local BAND_ODDS: { number } = {}
do
	local total = 0
	for k, band in C.BUBBLE_BANDS do
		total += band.share
		BAND_ODDS[k] = total
	end
	for k in BAND_ODDS do
		BAND_ODDS[k] /= total
	end
end

-- A band by its chance.
local function pickBand(): number
	local roll = random:NextNumber()
	for k, odds in BAND_ODDS do
		if roll <= odds then
			return k
		end
	end
	return #BAND_ODDS
end

-- The bubbles' wobble: squeezed one way, then the other, less each time, as much as `amount` at first.
local function wobble(amount: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, amount),
		NumberSequenceKeypoint.new(0.14, -amount * 0.86),
		NumberSequenceKeypoint.new(0.3, amount * 0.74),
		NumberSequenceKeypoint.new(0.47, -amount * 0.63),
		NumberSequenceKeypoint.new(0.64, amount * 0.49),
		NumberSequenceKeypoint.new(0.82, -amount * 0.29),
		NumberSequenceKeypoint.new(1, 0),
	})
end

-- A bubble's size over its life: born at 0.6 of it, full soon after, a little bigger as it rises, `vary` of its own
-- either way.
local function bubbleSize(across: number, vary: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, across * 0.6, vary * 0.6),
		NumberSequenceKeypoint.new(0.18, across, vary),
		NumberSequenceKeypoint.new(1, across * 1.12, vary * 1.12),
	})
end

-- Emits `count` bubbles from the tail, `depth` studs under the surface, each from a band picked by its chance, or
-- the biggest smaller one with room there to rise most of its life under the water (fx.room): a big one let go near
-- the surface rose through it, cut flat by it from below (Studio, 2026-11-14). Nothing is changed on an emitter
-- between bubbles: what varies, varies within each emitter.
local function emitBubbles(fx: Fx, count: number, depth: number)
	local bands = fx.bands
	local room = fx.room
	for _ = 1, count do
		local k = pickBand()
		while k > 1 and depth < room[k] do
			k -= 1
		end
		bands[k]:Emit(1)
	end
end

local function attachment(name: string): Attachment
	local a = Instance.new("Attachment")
	a.Name = name
	a.Parent = anchor
	return a
end

-- The bubbles' texture and how it's laid out: the flipbook once it's uploaded (or, in Studio, Workspace's
-- DevBubbleFlip), the wobbling bubbles before it.
local function bubbleTexture(): (string, Enum.ParticleFlipbookLayout)
	local local_ = if studio then Workspace:GetAttribute("DevBubbleFlip") else nil
	if type(local_) == "string" and local_ ~= "" then
		return local_, Enum.ParticleFlipbookLayout.Grid8x8
	elseif C.TEXTURE_BUBBLE_FLIP ~= "" then
		return C.TEXTURE_BUBBLE_FLIP, Enum.ParticleFlipbookLayout.Grid8x8
	end
	return C.TEXTURE_BLOBS, Enum.ParticleFlipbookLayout.Grid2x2
end

-- A bubble emitter: the flipbook, each bubble starting at a frame of its own.
local function bubbleEmitter(parent: Attachment, name: string): ParticleEmitter
	local particles = Instance.new("ParticleEmitter")
	particles.Name = name
	local texture, layout = bubbleTexture()
	particles.Texture = texture
	particles.FlipbookLayout = layout
	particles.FlipbookMode = Enum.ParticleFlipbookMode.Loop
	particles.FlipbookStartRandom = true
	particles.Rate = 0
	particles.Enabled = false
	particles.LockedToPart = false
	particles.LightInfluence = 0
	particles.LightEmission = 0.6
	particles.Brightness = C.BUBBLE_BRIGHTNESS
	particles.Color = BUBBLE_COLOUR
	particles.Rotation = NumberRange.new(-25, 25)
	particles.RotSpeed = NumberRange.new(-30, 30)
	particles.Transparency = BUBBLE_FADE
	particles.Parent = parent
	return particles
end

local function emitter(parent: Attachment, name: string, texture: string): ParticleEmitter
	local particles = Instance.new("ParticleEmitter")
	particles.Name = name
	particles.Texture = texture
	particles.Rate = 0
	particles.Enabled = false
	particles.LockedToPart = false
	particles.LightInfluence = 0
	particles.LightEmission = 0.5
	particles.Brightness = C.BUBBLE_BRIGHTNESS
	particles.Color = BUBBLE_COLOUR
	particles.Parent = parent
	return particles
end

local function grown(from: number, to: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, from), NumberSequenceKeypoint.new(1, to) })
end

-- Sets every size, speed and time of a shark's effects for its length: widths go with its length, bubbles with
-- the length ratio to the power BUBBLE_GROWTH, speeds and times with the ratio's square root, as its swimming does.
local function fit(fx: Fx, length: number)
	local k = length / C.REFERENCE_LENGTH
	local size = k ^ C.BUBBLE_GROWTH
	local pace = math.sqrt(k)
	local slow = math.min(pace, 2.5)
	fx.fitted = length
	fx.ratio = size
	local life = math.min(C.TRAIL_LIFE * pace, C.TRAIL_LIFE_MAX)
	for _, ribbon in fx.ribbons do
		ribbon.trail.Lifetime = life
		ribbon.trail.MinLength = 0.02 * length
	end

	-- Each band at this length (C.BUBBLE_BANDS): sizes go with the length ratio to the power BUBBLE_GROWTH, speeds
	-- and rises with its square root, lives with that up to 2.5 times.
	for index, band in C.BUBBLE_BANDS do
		local particles = fx.bands[index]
		particles.Size = bubbleSize(band.across * size, band.vary * size)
		particles.Squash = wobble(band.wobble)
		particles.Speed = NumberRange.new(band.speed[1] * pace, band.speed[2] * pace)
		particles.SpreadAngle = Vector2.new(band.spread, band.spread)
		particles.Acceleration = Vector3.new(0, band.rise * pace, 0)
		particles.Drag = band.drag
		particles.Lifetime = NumberRange.new(band.life[1] * slow, band.life[2] * slow)
		particles.FlipbookFramerate = NumberRange.new(band.fps[1], band.fps[2])
		-- room to rise: half its biggest width, and BUBBLE_ROOM of its longest life at the speed it settles at (the
		-- engine's drag takes drag × ln 2 of a speed each second)
		local settles = band.rise * pace / (band.drag * math.log(2))
		fx.room[index] = 0.5 * (band.across + band.vary) * 1.12 * size + C.BUBBLE_ROOM * band.life[2] * slow * settles
	end

	local streak = C.SPARK_SIZE * size
	fx.sparks.Size = grown(streak, streak * 0.25)
	fx.sparks.Speed = NumberRange.new(C.SPARK_SPEED[1] * pace, C.SPARK_SPEED[2] * pace)
	fx.sparks.Lifetime = NumberRange.new(0.3 * slow, 0.65 * slow)

	-- The ring's bubbles leave its middle fast and slow as it spreads, from RING_START to RING_END wide over its
	-- life. The engine's drag halves a speed each 1/drag seconds, a decay of drag × ln 2 a second (c), so a bubble
	-- goes v0 / c × (1 - e^(-c × life)): v0 = spread × c / (1 - e^(-c × life)).
	local ringLife = (C.RING_LIFE[1] + C.RING_LIFE[2]) / 2 * slow
	local spread = (C.RING_END - C.RING_START) / 2 * length
	local decay = C.RING_DRAG * math.log(2)
	fx.ringSpeed = spread * decay / (1 - math.exp(-decay * ringLife))
	for _, spray in fx.ringSprays do
		spray.Size = bubbleSize(C.RING_SIZE * size, C.RING_VARY * size)
		spray.Speed = NumberRange.new(fx.ringSpeed * (1 - C.RING_SPREAD), fx.ringSpeed * (1 + C.RING_SPREAD))
		spray.Lifetime = NumberRange.new(C.RING_LIFE[1] * slow, C.RING_LIFE[2] * slow)
		spray.Acceleration = Vector3.new(0, 0.8 * pace, 0)
	end
	-- A bite's bubbles: small to medium, each its own size.
	fx.chomp.Size = bubbleSize(0.3 * size, 0.18 * size)
	fx.chomp.Speed = NumberRange.new(1.5 * pace, 5 * pace)
	fx.chomp.Acceleration = Vector3.new(0, 2.4 * pace, 0)
	fx.chomp.Lifetime = NumberRange.new(1 * slow, 2 * slow)

	fx.puffs.Size = grown(1.3 * size, 3 * size)
	fx.puffs.Lifetime = NumberRange.new(0.5 * slow, 0.9 * slow)
	fx.puffs.Speed = NumberRange.new(2 * pace, 7 * pace)

	-- A rider's breath is its own size, whatever it rides.
	fx.breath.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, C.BREATH_SIZE * 0.4, C.BREATH_SIZE * 0.1),
		NumberSequenceKeypoint.new(0.2, C.BREATH_SIZE, C.BREATH_SIZE * 0.4),
		NumberSequenceKeypoint.new(1, C.BREATH_SIZE * 1.2, C.BREATH_SIZE * 0.4),
	})
end

local function drop(model: Model)
	local fx = all[model]
	if not fx then
		return
	end
	all[model] = nil
	for _, ribbon in fx.ribbons do
		ribbon.trail:Destroy()
		ribbon.a0:Destroy()
		ribbon.a1:Destroy()
	end
	fx.tail:Destroy()
	for _, arm in fx.ringArms do
		arm:Destroy()
	end
	fx.mouth:Destroy()
end

local function build(model: Model, look: SharkLooks.Look): Fx
	drop(model)
	local body = look.body :: any
	local fins = body.fins
	-- A fin that carries another (a pectoral's root) trails nothing: its tip is the other's base.
	local carries: { [number]: boolean } = {}
	for _, fin in fins do
		if fin.parentFin > 0 then
			carries[fin.parentFin] = true
		end
	end
	local ribbons: { Ribbon } = {}
	local lobes: { number } = {}
	local trails: { string } = {}
	for index, fin in fins do
		local bone: string = body.names[fin.index]
		if carries[index] or C.TRAIL_SKIP[bone] then
			continue
		end
		table.insert(trails, bone)
		local isLobe = fin.kind == LOBE
		if isLobe then
			table.insert(lobes, index)
		end
		local a0, a1 = attachment("Tip"), attachment("TipInner")
		local trail = Instance.new("Trail")
		trail.Attachment0 = a0
		trail.Attachment1 = a1
		trail.Texture = C.TEXTURE_STREAKS
		-- The streaks run the ribbon's whole length, however long it is.
		trail.TextureMode = Enum.TextureMode.Stretch
		trail.TextureLength = 1
		trail.FaceCamera = true
		trail.LightEmission = 1
		trail.LightInfluence = 0
		trail.Brightness = C.TRAIL_BRIGHTNESS
		trail.Color = RIBBON_COLOUR
		trail.Transparency = RIBBON_FADES[1]
		trail.WidthScale = RIBBON_WIDTH
		trail.Enabled = false
		trail.Parent = anchor
		table.insert(ribbons, {
			fin = index,
			rank = if isLobe then 1 elseif fin.kind == PECTORAL then 2 else 3,
			width = if isLobe then C.TRAIL_WIDTH else C.TRAIL_WIDTH_FIN,
			a0 = a0,
			a1 = a1,
			trail = trail,
			on = false,
			strength = 1,
			last = Vector3.zero,
		})
	end

	local tail = attachment("Tail")
	local bands: { ParticleEmitter } = {}
	for k in C.BUBBLE_BANDS do
		local band = bubbleEmitter(tail, "Bubbles" .. k)
		band.EmissionDirection = Enum.NormalId.Front
		bands[k] = band
	end
	local sparks = emitter(tail, "Sparks", C.TEXTURE_SPARK)
	sparks.EmissionDirection = Enum.NormalId.Front
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.SpreadAngle = Vector2.new(24, 24)
	sparks.Drag = 3
	sparks.Transparency = SPARK_FADE
	sparks.LightEmission = 1
	sparks.Brightness = C.BURST_BRIGHTNESS

	-- The ring: RING_ARMS points round it, each spraying out from its middle. Emit puts its particles where its
	-- attachment is at the end of the frame, not where it was at the call (Studio, 2026-11-14: four Emits from one
	-- attachment moved between them came out together at its last place), so each point is an attachment of its own,
	-- put in place one frame and spraying the next. (A Disc emitter sprays along its own axis, not out from its rim:
	-- tried the same day.)
	local ringArms: { Attachment } = {}
	local ringSprays: { ParticleEmitter } = {}
	for k = 1, C.RING_ARMS do
		local arm = attachment("RingArm")
		local spray = bubbleEmitter(arm, "RingBubbles")
		spray.EmissionDirection = Enum.NormalId.Front
		spray.SpreadAngle = Vector2.new(C.RING_ARC, C.RING_ARC)
		spray.Drag = C.RING_DRAG
		spray.Squash = BUBBLE_WOBBLE
		spray.FlipbookFramerate = NumberRange.new(2, 6)
		ringArms[k], ringSprays[k] = arm, spray
	end

	local puffs = emitter(tail, "Puffs", C.TEXTURE_SPRAY)
	puffs.EmissionDirection = Enum.NormalId.Front
	puffs.SpreadAngle = Vector2.new(50, 50)
	puffs.Drag = 2.5
	puffs.Rotation = NumberRange.new(0, 360)
	puffs.RotSpeed = NumberRange.new(-40, 40)
	puffs.Transparency = PUFF_FADE
	puffs.LightEmission = 0.5
	puffs.Brightness = C.BURST_BRIGHTNESS

	local mouth = attachment("Mouth")
	local breath = bubbleEmitter(mouth, "Breath")
	breath.EmissionDirection = Enum.NormalId.Top
	breath.SpreadAngle = Vector2.new(28, 28)
	breath.Speed = NumberRange.new(1.5, 4)
	breath.Acceleration = Vector3.new(0, 3.5, 0)
	breath.Drag = 1.5
	breath.Lifetime = NumberRange.new(1.2, 2.2)
	breath.Squash = BUBBLE_WOBBLE
	breath.FlipbookFramerate = NumberRange.new(5, 8)

	local chomp = bubbleEmitter(mouth, "Chomp")
	chomp.EmissionDirection = Enum.NormalId.Top
	chomp.SpreadAngle = Vector2.new(80, 80)
	chomp.Drag = 2.2

	local now = os.clock()
	local fx: Fx = {
		body = body,
		fitted = 0,
		ratio = 1,
		ribbons = ribbons,
		trails = table.concat(trails, ","),
		lobes = lobes,
		tail = tail,
		bands = bands,
		room = {},
		sparks = sparks,
		ringArms = ringArms,
		ringSprays = ringSprays,
		ringPending = 0,
		ringSpeed = 1,
		puffs = puffs,
		mouth = mouth,
		breath = breath,
		chomp = chomp,
		biting = false,
		avatar = nil,
		head = nil,
		strength = 0,
		surfaceY = math.huge,
		surfaceAt = 0,
		owedBubbles = 0,
		owedSparks = 0,
		owedPuffs = 0,
		boost = look.boost,
		burstAt = now,
		breathAt = now + random:NextNumber(0.5, C.BREATH_EVERY[2]),
		quiet = true,
		idleAt = 0,
	}
	fit(fx, look.length)
	all[model] = fx
	return fx
end

-- Every ribbon off: what's drawn of them fades out by itself.
local function hush(fx: Fx)
	if fx.quiet then
		return
	end
	fx.quiet = true
	fx.strength = 0
	for _, ribbon in fx.ribbons do
		if ribbon.on then
			ribbon.on = false
			ribbon.trail.Enabled = false
		end
	end
end

-- How strong a shark's ribbons are at `speed`: none, faint, clear or bright, holding the one it has until the speed
-- is well clear of where it came on.
local function strengthAt(fx: Fx, speed: number, stats: any): number
	local from = C.TRAIL_FROM * stats.swimSpeed
	local dash = C.TRAIL_DASH * stats.swimSpeed
	local boost = math.max(C.TRAIL_BOOST * stats.boostSpeed, dash * 1.1)
	local has = fx.strength
	local back = C.TRAIL_BACK
	if speed >= boost or (has >= 3 and speed >= boost * back) then
		return 3
	elseif speed >= dash or (has >= 2 and speed >= dash * back) then
		return 2
	elseif speed >= from or (has >= 1 and speed >= from * back) then
		return 1
	end
	return 0
end

-- The rider's head, if the shark has a rider drawn.
local function headOf(fx: Fx, model: Model): BasePart?
	local rider = RiderLooks.riderOf(model)
	if not rider or not rider.shown then
		return nil
	end
	local avatar: Model = rider.avatar
	if fx.avatar ~= avatar then
		fx.avatar = avatar
		local head = avatar:FindFirstChild("Head")
		fx.head = if head and head:IsA("BasePart") then head else nil
	end
	return fx.head
end

-- A ring of bubbles across the shark's path at `centre` (its tail), going `velocity`: its points are put round it,
-- RING_START of the shark's length across, each facing out from its middle, and spray next frame (ringBubbles), as
-- many as the quality level's share of RING_BUBBLES, at least RING_LEAST.
local function ringOfBubbles(fx: Fx, centre: Vector3, velocity: Vector3, length: number, share: number)
	local along = if velocity.Magnitude > 1e-3 then velocity.Unit else Vector3.zAxis
	local side = along:Cross(Vector3.yAxis)
	side = if side.Magnitude > 1e-3 then side.Unit else Vector3.xAxis
	local up = side:Cross(along).Unit
	local radius = C.RING_START / 2 * length
	local turn = random:NextNumber(0, 2 * math.pi)
	local arms = fx.ringArms
	for k, arm in arms do
		local angle = turn + 2 * math.pi * (k - 1) / #arms
		local out = side * math.cos(angle) + up * math.sin(angle)
		local at = centre + out * radius
		arm.WorldCFrame = CFrame.lookAt(at, at + out, along)
	end
	fx.ringPending = math.max(C.RING_LEAST, math.round(C.RING_BUBBLES * share))
end

-- The ring's bubbles, the frame after its points were put in place: an even share from each.
local function ringBubbles(fx: Fx)
	local count = fx.ringPending
	fx.ringPending = 0
	local sprays = fx.ringSprays
	local each = count // #sprays
	local over = count % #sprays
	for k, spray in sprays do
		local n = each + (if k <= over then 1 else 0)
		if n > 0 then
			spray:Emit(n)
		end
	end
end

local function step(model: Model, fx: Fx, look: SharkLooks.Look, dt: number, clock: number, now: number, floor: number)
	if fx.ringPending > 0 then
		ringBubbles(fx)
	end
	local quality = Quality.now
	local length = look.length
	if math.abs(length - fx.fitted) > 0.08 * fx.fitted then
		fit(fx, length)
	end
	local fins = fx.body.fins
	local root = look.drawnRoot
	-- The sea over the shark: under the lowest it can be anywhere, everything is under water.
	local deep = root.Y + length < floor
	if not deep and clock >= fx.surfaceAt then
		fx.surfaceAt = clock + C.SURFACE_EVERY
		fx.surfaceY = SwimStep.surfaceY(root.X, root.Z, now)
	end
	local under = if deep then math.huge else fx.surfaceY - C.TRAIL_DEPTH
	local velocity = look.velocity
	local speed = velocity.Magnitude
	local strength = strengthAt(fx, speed, look.stats)
	fx.strength = strength
	fx.quiet = false

	-- The ribbons follow their tips: only on a frame the body swam, since a tip is where it last swam it.
	if look.swam > 0 then
		local jump = C.TRAIL_JUMP * length
		for _, ribbon in fx.ribbons do
			local fin = fins[ribbon.fin]
			local tip: Vector3, base: Vector3 = fin.tip, fin.head
			local on = strength > 0 and ribbon.rank <= quality.fxTrails and tip.Y < under
			if on then
				local moved = tip - ribbon.last
				if ribbon.on and moved.Magnitude > jump then
					ribbon.trail:Clear()
				end
				local along = base - tip
				local reach = along.Magnitude
				local inner = if reach > 1e-3 then tip + along * (ribbon.width * length / reach) else tip
				ribbon.a0.WorldPosition = tip
				ribbon.a1.WorldPosition = inner
				if ribbon.strength ~= strength then
					ribbon.strength = strength
					ribbon.trail.Transparency = RIBBON_FADES[strength]
				end
			end
			ribbon.last = tip
			if on ~= ribbon.on then
				ribbon.on = on
				ribbon.trail.Enabled = on
			end
		end
	end

	-- The tail: between its lobes' tips, facing back down the shark's path.
	local lobes = fx.lobes
	local tailAt: Vector3
	if #lobes >= 2 then
		tailAt = (fins[lobes[1]].tip + fins[lobes[2]].tip) * 0.5
	elseif #lobes == 1 then
		tailAt = fins[lobes[1]].tip
	else
		tailAt = root
	end
	local wet = tailAt.Y < under
	-- how far under the surface the tail is, for which bubbles have room to rise there
	local depth = if deep then math.huge else fx.surfaceY - tailAt.Y
	local stats = look.stats
	local swimming = wet and speed >= C.BUBBLE_FROM * stats.swimSpeed
	local boost = look.boost
	local burst = wet and boost >= C.BURST_AT and fx.boost < C.BURST_AT and clock >= fx.burstAt and speed > 1
	fx.boost = boost
	if swimming or burst then
		fx.tail.WorldCFrame = CFrame.lookAt(tailAt, tailAt - velocity)
	end
	local share = quality.fxBubbles
	if swimming then
		local travelled = speed * dt
		local ratio = fx.ratio
		fx.owedBubbles += travelled * share
		local spacing = C.BUBBLE_SPACING * ratio
		local count = math.min(fx.owedBubbles // spacing, C.BUBBLE_FRAME_MAX)
		if count > 0 then
			fx.owedBubbles -= count * spacing
			emitBubbles(fx, count, depth)
		end
		if strength >= 3 then
			fx.owedSparks += travelled * share
			spacing = C.SPARK_SPACING * length
			count = math.min(fx.owedSparks // spacing, 3)
			if count > 0 then
				fx.owedSparks -= count * spacing
				fx.sparks:Emit(count)
			end
			fx.owedPuffs += travelled * share
			if fx.owedPuffs >= C.PUFF_SPACING * length then
				fx.owedPuffs = 0
				fx.puffs:Emit(1)
			end
		end
	else
		fx.owedBubbles, fx.owedSparks, fx.owedPuffs = 0, 0, 0
	end
	if burst then
		fx.burstAt = clock + C.BURST_COOLDOWN
		if look.mine then
			bursts += 1
		end
		ringOfBubbles(fx, tailAt, velocity, length, share)
		if studio and look.mine then
			Players.LocalPlayer:SetAttribute("DebugFxRing", tailAt)
		end
		fx.sparks:Emit(math.max(1, math.round(C.BURST_SPARKS * share)))
		emitBubbles(fx, math.max(1, math.round(C.BURST_BUBBLES * share)), depth)
		fx.puffs:Emit(math.max(1, math.round(C.BURST_PUFFS * share)))
	end

	-- A bite lets bubbles go from the jaws.
	local biting = false
	for _, slot in fx.body.moves do
		if BITES[slot.name] then
			biting = true
			break
		end
	end
	if biting and not fx.biting then
		local jaws = SharkLooks.jaws(model)
		if jaws and jaws.Y < under then
			fx.mouth.WorldPosition = jaws
			fx.chomp:Emit(math.max(1, math.round(C.BITE_BUBBLES * share)))
			if look.mine then
				bites += 1
			end
		end
	end
	fx.biting = biting

	-- The rider's breath.
	if clock >= fx.breathAt then
		fx.breathAt = clock + random:NextNumber(C.BREATH_EVERY[1], C.BREATH_EVERY[2])
		local head = headOf(fx, model)
		if head then
			local at = head.Position
			if at.Y < under then
				fx.mouth.WorldPosition = at + head.CFrame.LookVector * (0.5 * head.Size.Z)
				fx.breath:Emit(random:NextInteger(C.BREATH_BUBBLES[1], C.BREATH_BUBBLES[2]))
				if look.mine then
					breaths += 1
				end
			end
		end
	end
end

-- How many sharks have effects now, how many of your own shark's ribbons are on, and how strong they are (0 to 3):
-- for playtests.
function SwimFx.stats(): (number, number, number)
	local sharks, ribbons, mine = 0, 0, 0
	local looks = SharkLooks.all()
	for model, fx in all do
		sharks += 1
		local look = looks[model]
		if look and look.mine then
			mine = fx.strength
			for _, ribbon in fx.ribbons do
				if ribbon.on then
					ribbons += 1
				end
			end
		end
	end
	return sharks, ribbons, mine
end

local function update(dt: number)
	local clock = os.clock()
	local now = Workspace:GetServerTimeNow()
	local floor = SwimStep.surfaceFloor()
	local most = Quality.now.fxSharks
	local looks = SharkLooks.all()
	for model, look in looks do
		local fx = all[model]
		-- Your own shark always; the others while they swim on screen, the biggest there first.
		if not look.live or not (look.mine or (look.seen and look.rank <= most)) then
			if fx then
				hush(fx)
				if fx.idleAt == 0 then
					fx.idleAt = clock
				end
			end
			continue
		end
		if fx == nil or fx.body ~= look.body then
			fx = build(model, look)
		end
		fx.idleAt = 0
		step(model, fx, look, dt, clock, now, floor)
	end
	if clock >= sweepAt then
		sweepAt = clock + SWEEP_EVERY
		for model, fx in all do
			-- its shark gone, or no turn for long enough that its last bubbles have burst: its trails and emitters go
			-- (until 2026-11-14 a shark that had ever left a trail kept its whole set, about 42 instances, while it was
			-- there: at the lowest quality level, one shark's in use and up to 19 kept)
			if looks[model] == nil or (fx.idleAt > 0 and clock - fx.idleAt >= C.IDLE_KEEP) then
				drop(model)
			end
		end
	end
	if studio and clock >= debugAt then
		debugAt = clock + DEBUG_EVERY
		local player = Players.LocalPlayer
		local _, ribbons, strength = SwimFx.stats()
		player:SetAttribute("DebugFxRibbons", ribbons)
		player:SetAttribute("DebugFxStrength", strength)
		player:SetAttribute("DebugFxBursts", bursts)
		player:SetAttribute("DebugFxBites", bites)
		player:SetAttribute("DebugFxBreaths", breaths)
		for model, fx in all do
			local look = looks[model]
			if look and look.mine then
				player:SetAttribute("DebugFxTrails", fx.trails)
			end
		end
	end
end

function SwimFx.start()
	-- In Studio, Workspace's DevSwimFx set to false leaves the effects out, to measure a frame with and without them.
	if studio and Workspace:GetAttribute("DevSwimFx") == false then
		return
	end
	-- A place whose engine has no Trails or ParticleEmitters (an emulator) goes without.
	local made = pcall(function()
		anchor = Instance.new("Part")
		anchor.Name = "SwimFx"
		anchor.Anchored = true
		anchor.CanCollide = false
		anchor.CanQuery = false
		anchor.CanTouch = false
		anchor.CastShadow = false
		anchor.Transparency = 1
		anchor.Size = Vector3.one
		anchor.CFrame = CFrame.identity
		local probe = Instance.new("Trail")
		probe.Parent = anchor
		probe:Destroy()
		local particles = Instance.new("ParticleEmitter")
		particles.Parent = anchor
		particles:Destroy()
		anchor.Parent = Workspace
	end)
	if not made then
		return
	end
	-- In Studio, trying a bubble flipbook (Workspace's DevBubbleFlip) rebuilds every shark's effects with it.
	if studio then
		Workspace:GetAttributeChangedSignal("DevBubbleFlip"):Connect(function()
			for model in all do
				drop(model)
			end
		end)
	end
	-- The map's water sheds a plain trail of bubbles behind a deep, fast shark: these stand in for it.
	Workspace:SetAttribute("SwimFx", true)
	SharkLooks.afterRiders = Probe.part("SwimFx", "SharkLooks", update)
end

return SwimFx
