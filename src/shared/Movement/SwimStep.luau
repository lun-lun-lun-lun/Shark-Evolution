--!strict
-- Spec: wiki/systems/shark-movement.md
-- The swim step: a shark's next state from its state, the player's input and the frame's length. It's pure: it reads
-- and writes no Instances, keeps nothing between calls and leaves `state` and `input` untouched, writing only `out`.
-- So the client, the Lune specs and, one day, Server Authority's simulation all get the same answer. SharkController
-- is the thin adapter: it feeds in the measured position and writes the result into the movers.

local MovementConfig = require(script.Parent.MovementConfig)
local Rogue = require(script.Parent.Parent.Water.Rogue)
local Swell = require(script.Parent.Parent.Water.Swell)
local WaterConfig = require(script.Parent.Parent.Water.WaterConfig)

local C = MovementConfig

-- See SwimStep.step: how many top speeds' worth of rise the swell's hold is kept clear of before the waves are skipped.
-- A step's rise is never more than twice the top speed (the speed along the nose plus all the slip there can be).
local DEEP_RISES = 2.5

export type Stats = {
	length: number,
	baseLength: number, -- the length it spawned at
	cruiseSpeed: number,
	swimSpeed: number,
	boostSpeed: number,
	dashSpeed: number,
	maxSpeed: number,
	turnRate: number,
	airPitchRate: number,
	airRollRate: number,
	leapMinRise: number,
	skimDepth: number,
	landTurnRate: number,
	hopInterval: number, -- seconds between hops on land
	hopHeight: number, -- studs
	hopReach: number, -- studs ahead per hop at full stick
	halfHeight: number, -- the physics body's, studs: how high its middle rests over the ground
}

export type State = {
	position: Vector3,
	velocity: Vector3, -- the swim velocity: speed along the nose, plus slip
	drive: Vector3, -- what the body moves at: the velocity, except while turning round it holds its depth
	forward: Vector3, -- unit: where the nose points
	up: Vector3, -- unit and square to forward: where the back points
	spinPitch: number, -- in the air, radians a second, nose up positive
	spinRoll: number, -- in the air, radians a second, rolling right positive
	spinHeld: number, -- in the air, seconds a spin has been held one way: positive right, negative left
	flip: number, -- a turn round under water in progress: 1 over the top, -1 under, 0 none
	airborne: boolean,
	onLand: boolean, -- out of the water since it touched land: the engine moves it (gravity, collisions), hopping,
	-- falling or lying there, until it's back in the water
	touching: boolean, -- on land and touching the ground now
	kick: Vector3, -- on land, this step's hop or jump: what to add to the body's velocity, studs a second
	jumped: boolean, -- on land, this step's kick is a jump (a Boost press), not a hop
	rise: number, -- on land, how fast this step's hop or jump rises, studs a second (0: none): the kick's own
	jumpWanted: number, -- on land, seconds left of a Boost press waiting to jump as it touches down
	hop: number, -- on land, seconds since its last hop or jump began
	meter: number, -- the boost meter, 0 to 1
	boosting: boolean,
	boostHeld: boolean, -- the Boost button at the last step, to catch a press
	sinceBoost: number, -- seconds since boosting stopped
	surge: number, -- a speed ring's surge this step: its top speed times this (1: none)
}

export type Input = {
	move: Vector2, -- the Move action: x to the right, y forward (up on the stick), length at most 1
	aimLook: Vector3, -- the camera's look and right vectors: under water, Move is relative to them
	aimRight: Vector3,
	boost: boolean, -- the Boost action
	time: number, -- server time, for the swell
	ground: number?, -- the top of the ground under the shark, if the controller found it (LAND_REACH)
	touching: boolean?, -- whether the body touches the ground (the controller's look under its belly); if nil, the
	-- ground's top within LAND_CONTACT lengths of the belly of a body lying level
	velocity: Vector3?, -- on land, how the body is really moving (the engine moves it there)
	gravity: number?, -- the engine's, studs/s² (workspace.Gravity), for hops and jumps on land; 196.2 if nil
	pull: Vector3?, -- what a creature in its jaws wants, studs a second (eating-and-bites, The tug)
	pullShare: number?, -- that creature's share of the tug, 0 to 1
	surge: number?, -- a speed ring's surge (SpeedRings.surge): in the water it's sent at least its top speed times this,
	-- and its top speed is this times as high; nil or 1: none
}

local SwimStep = {}

local function ease(rate: number, dt: number): number
	return 1 - math.exp(-rate * dt)
end

-- Turns v by angle radians about a unit axis (Rodrigues' formula).
local function rotate(v: Vector3, axis: Vector3, angle: number): Vector3
	local c = math.cos(angle)
	return v * c + axis:Cross(v) * math.sin(angle) + axis * (axis:Dot(v) * (1 - c))
end

local function finite(v: Vector3): boolean
	local s = v.X + v.Y + v.Z
	return s == s and s ~= math.huge and s ~= -math.huge
end

-- The body has grown or shrunk to `length`: its numbers, in place. Where it reaches goes by the length it is now, and how
-- it moves (speeds, turning, hops) by a length between that and its base (GROWTH_MOVE_SHARE, growth.md). The owner's client
-- calls this every step while its body eases to a new length, so its speed moves as smoothly as its size.
function SwimStep.resize(stats: Stats, length: number)
	local base = stats.baseLength
	local moving = base * (length / base) ^ C.GROWTH_MOVE_SHARE
	local scale = moving / C.REFERENCE_LENGTH
	local speed = scale ^ C.SPEED_SIZE_EXPONENT
	local turn = scale ^ C.TURN_SIZE_EXPONENT
	stats.length = length
	stats.cruiseSpeed = C.CRUISE_SPEED * speed
	stats.swimSpeed = C.SWIM_SPEED * speed
	stats.boostSpeed = C.BOOST_SPEED * speed
	stats.dashSpeed = C.DASH_SPEED * speed
	stats.maxSpeed = C.DASH_SPEED * speed
	stats.turnRate = C.TURN_RATE * turn
	stats.airPitchRate = C.AIR_PITCH_RATE * turn
	stats.airRollRate = C.AIR_ROLL_RATE * turn
	stats.leapMinRise = C.LEAP_MIN_RISE * speed
	stats.skimDepth = C.SKIM_DEPTH * length
	stats.landTurnRate = C.LAND_TURN_RATE * turn
	stats.hopInterval = C.LAND_HOP_INTERVAL * scale ^ C.LAND_HOP_SIZE_EXPONENT
	stats.hopHeight = C.LAND_HOP_HEIGHT * moving
	stats.hopReach = C.LAND_HOP_REACH * moving
	stats.halfHeight = 0.5 * C.BODY_WIDTH * length
end

-- A shark's numbers, from the reference shark's in MovementConfig, `length` long now and `baseLength` when it spawned
-- (`length` if nil).
function SwimStep.stats(length: number, baseLength: number?): Stats
	local stats: Stats = {
		length = length,
		baseLength = baseLength or length,
		cruiseSpeed = 0,
		swimSpeed = 0,
		boostSpeed = 0,
		dashSpeed = 0,
		maxSpeed = 0,
		turnRate = 0,
		airPitchRate = 0,
		airRollRate = 0,
		leapMinRise = 0,
		skimDepth = 0,
		landTurnRate = 0,
		hopInterval = 0,
		hopHeight = 0,
		hopReach = 0,
		halfHeight = 0,
	}
	SwimStep.resize(stats, length)
	return stats
end

-- A shark at rest at cframe, with a full boost meter.
function SwimStep.newState(cframe: CFrame): State
	return {
		position = cframe.Position,
		velocity = Vector3.zero,
		drive = Vector3.zero,
		forward = cframe.LookVector,
		up = cframe.UpVector,
		spinPitch = 0,
		spinRoll = 0,
		spinHeld = 0,
		flip = 0,
		airborne = false,
		onLand = false,
		touching = false,
		kick = Vector3.zero,
		jumped = false,
		rise = 0,
		jumpWanted = 0,
		hop = math.huge,
		meter = 1,
		boosting = false,
		boostHeld = false,
		sinceBoost = C.BOOST_REFILL_DELAY,
		surge = 1,
	}
end

-- Gameplay's sea surface at world (x, z) and server time t (decision D15).
function SwimStep.surfaceY(x: number, z: number, t: number): number
	return WaterConfig.SEA_LEVEL_Y + Swell.height(x, z, t)
end

-- The lowest the sea's surface can be anywhere at any time, whatever the swell and the rogue waves do (a stud to
-- spare): nothing under it is out of the water, so nothing under it needs the waves worked out to know that.
function SwimStep.surfaceFloor(): number
	return WaterConfig.SEA_LEVEL_Y - Swell.amplitudeSum() - 2 * Rogue.amplitude() - 1
end

-- The shark's orientation as a CFrame at position, for the movers and the camera.
function SwimStep.frame(state: State, position: Vector3): CFrame
	local f = state.forward
	local u = state.up
	return CFrame.fromMatrix(position, f:Cross(u), u, -f)
end

function SwimStep.step(state: State, input: Input, stats: Stats, dt: number, out: State): State
	dt = math.clamp(dt, 0, C.MAX_DT)
	local p = state.position
	local v = if finite(state.velocity) then state.velocity else Vector3.zero
	local f = state.forward
	local u = state.up

	-- The stick, with its dead zone taken out so a light push still turns gently.
	local move = input.move
	local push = move.Magnitude
	if push < C.STICK_DEADZONE then
		push = 0
	else
		move /= push
		push = math.min((push - C.STICK_DEADZONE) / (1 - C.STICK_DEADZONE), 1)
		move *= push
	end

	-- A speed ring's surge raises the top speed, and in the water sends it at least that fast (shark-movement.md, Speed
	-- rings).
	local surge = math.max(input.surge or 1, 1)
	local top = stats.maxSpeed * surge

	-- On land: out of the water and touching the ground, or still out of it after touching it (hopping). Back in the
	-- water it swims once it's LAND_WET under the swell.
	-- The surface only matters near it. Deeper than the lowest it can be (surfaceFloor) by the swell's hold (skimDepth)
	-- and by more than the fastest rise could cover before that hold lets go (DEEP_RISES top speeds over SKIM_RATE),
	-- the shark is in the water, off the land and out of the hold's reach whatever the waves are doing, so the lowest
	-- the surface can be stands in for it and the step comes out the same without working the waves out. Not while
	-- something drags it: a tug's speed isn't the shark's.
	local floor = SwimStep.surfaceFloor()
	local surface = if input.pull == nil
			and p.Y < floor - stats.skimDepth - DEEP_RISES * top / C.SKIM_RATE - C.LAND_WET * stats.length
		then floor
		else SwimStep.surfaceY(p.X, p.Z, input.time)
	local ground = input.ground
	local touching = if input.touching ~= nil
		then input.touching
		else ground ~= nil and p.Y - stats.halfHeight - ground <= C.LAND_CONTACT * stats.length
	local wet = if state.onLand then C.LAND_WET * stats.length else 0
	local onLand = p.Y > surface - wet and (state.onLand or touching)
	touching = onLand and touching

	-- In the water or out of it, against the swell. Rising means the body really rising (its drive), which while
	-- turning round isn't the swim velocity; leaving the water, it takes that real motion into the air. With its belly
	-- clear of the swell it's in the air whatever it's doing (2026-11-13: held at the surface by a tug, a shark had swum
	-- on above it; the user: "I remember biting an enemy before (a swimmer, i think) and it started swimming while in
	-- the air").
	local airborne = false
	local moved = if finite(state.drive) then state.drive else v
	if not onLand then
		if state.airborne then
			airborne = p.Y > surface
		else
			airborne = p.Y > surface and (moved.Y > 0 or p.Y - stats.halfHeight > surface)
			if airborne then
				v = moved
			end
		end
	end

	-- The boost meter: a press dashes, holding keeps boosting while the meter lasts. Nothing changes in the air.
	local meter = state.meter
	local boosting = state.boosting and input.boost and not onLand
	local dash = false
	if input.boost and not airborne and not onLand then
		if not state.boostHeld and meter > 0 then
			boosting = true
			if meter >= C.BOOST_DASH_COST then
				meter -= C.BOOST_DASH_COST
				dash = true
			end
		end
		if boosting then
			meter -= C.BOOST_DRAIN * dt
			if meter <= 0 then
				meter = 0
				boosting = false
			end
		end
	end
	local sinceBoost = 0
	if not boosting then
		sinceBoost = state.sinceBoost + dt
		if sinceBoost >= C.BOOST_REFILL_DELAY then
			meter = math.min(meter + C.BOOST_REFILL * dt, 1)
		end
	end

	local spinPitch = 0
	local spinRoll = 0
	local spinHeld = 0
	local flip = 0
	local hop = state.hop + dt
	local kick = Vector3.zero
	local jumped = false
	local rising = 0
	local jumpWanted = 0
	local drive: Vector3? = nil
	if onLand then
		-- On land the engine moves the body (its gravity, collisions and grip: the controller lets go of it there), so
		-- the velocity is the body's own. The step holds it belly down, turned along the ground towards the stick's
		-- way relative to the camera's heading (a soft hold, which the engine can tip it against), and kicks: a hop
		-- while the stick's pushed, a jump on a Boost press. The wiggle is the look's.
		v = if input.velocity and finite(input.velocity) then input.velocity else v
		local level = Vector3.new(f.X, 0, f.Z)
		if level.Magnitude < 1e-3 then
			level = Vector3.new(u.X, 0, u.Z) -- landed nose down or up: its back points the way it was going
		end
		level = if level.Magnitude > 1e-3 then level.Unit else Vector3.new(0, 0, -1)
		local settle = ease(C.LAND_LEVEL_RATE, dt)
		f = f:Lerp(level, settle)
		f = if f.Magnitude > 1e-3 then f.Unit else level
		-- Its back turns up about its own length. Blending straight towards up would stick on its back, where the way up goes
		-- through nothing: a shark that landed exactly there stayed upside down for about 2 s, until rounding tipped it.
		local upright = Vector3.yAxis - f * f.Y
		if upright.Magnitude > 1e-3 then
			upright = upright.Unit
			u -= f * u:Dot(f)
			u = if u.Magnitude > 1e-3 then u.Unit else upright
			u = rotate(u, f, math.atan2(u:Cross(upright):Dot(f), u:Dot(upright)) * settle)
		end
		local look = Vector3.new(input.aimLook.X, 0, input.aimLook.Z)
		local right = Vector3.new(input.aimRight.X, 0, input.aimRight.Z)
		local want = look * move.Y + right * move.X
		local facing = 1
		if push > 0 and want.Magnitude > 1e-6 then
			want = want.Unit
			local flat = Vector3.new(f.X, 0, f.Z)
			local angle = math.atan2(flat:Cross(want).Y, flat:Dot(want))
			local turn = math.clamp(angle, -stats.landTurnRate * dt, stats.landTurnRate * dt)
			f = rotate(f, Vector3.yAxis, turn)
			u = rotate(u, Vector3.yAxis, turn)
			facing = math.cos(angle - turn)
		end
		-- Kicks, from the ground, under the engine's gravity: a jump on a Boost press (the user, 2026-11-13: "make the
		-- boost button, when on land, do a jump"), straight up or on the stick's way; or a hop every hopInterval while
		-- the stick is pushed its way. Each sets how fast it's rising and adds its way on.
		local g = input.gravity or 196.2
		local ahead = Vector3.new(f.X, 0, f.Z)
		ahead = if ahead.Magnitude > 1e-3 then ahead.Unit else Vector3.new(0, 0, -1)
		-- a press is kept a moment (LAND_JUMP_BUFFER), so one made mid-hop jumps as it touches down
		jumpWanted = if input.boost and not state.boostHeld
			then C.LAND_JUMP_BUFFER
			else math.max(state.jumpWanted - dt, 0)
		local pressed = jumpWanted > 0
		local wants = push > 0 and facing >= math.cos(math.rad(C.LAND_HOP_FACING))
		if touching and pressed and meter >= C.BOOST_DASH_COST then
			jumpWanted = 0
			meter -= C.BOOST_DASH_COST
			sinceBoost = 0 -- as a dash does, it holds off the refill
			local height = math.max(C.LAND_JUMP_HEIGHT * stats.length, C.LAND_JUMP_MIN)
			local rise = math.sqrt(2 * g * height)
			local airTime = 2 * rise / g
			local on = if push > 0 and want.Magnitude > 1e-6 then want else ahead
			kick = on * (C.LAND_JUMP_REACH * stats.length * push / airTime) + Vector3.new(0, rise - math.min(v.Y, 0), 0)
			jumped = true
			rising = rise
			hop = 0
		elseif touching and v.Y <= 1 and hop >= stats.hopInterval and wants then
			local rise = math.sqrt(2 * g * stats.hopHeight)
			local airTime = 2 * rise / g
			kick = ahead * (stats.hopReach * push / airTime) + Vector3.new(0, rise - math.min(v.Y, 0), 0)
			rising = rise
			hop = 0
		end
	elseif not airborne then
		-- Which way to swim: the stick's direction relative to the camera, which carries the camera's pitch.
		-- Boosting, it turns much quicker towards the stick (MovementConfig: BOOST_TURN_FACTOR, BOOST_TURN_RESPONSE).
		local turnRate = stats.turnRate * (if boosting then C.BOOST_TURN_FACTOR else 1)
		local response = if boosting then C.BOOST_TURN_RESPONSE else C.TURN_RESPONSE
		local want = input.aimLook * move.Y + input.aimRight * move.X
		if push > 0 and want.Magnitude > 1e-6 then
			want = want.Unit
		else
			-- Stick let go: hold the heading, with the nose easing back to level.
			local flat = Vector3.new(f.X, 0, f.Z)
			want = if flat.Magnitude > 0.05 then f:Lerp(flat.Unit, ease(C.LEVEL_RATE, dt)).Unit else f
		end
		-- Dragged by what's in its jaws: the nose goes the way it's dragged, as far as that thing outweighs the shark, but
		-- never past DRAG_NOSE_MAX, so the stick still turns it, slower (DRAG_TURN).
		local dragged = false
		local pull, share = input.pull, input.pullShare or 0
		if pull and share > 0 and pull.Magnitude > 1e-3 then
			local nose = math.min(share, C.DRAG_NOSE_MAX)
			local mixed = want * (1 - nose) + pull.Unit * nose
			want = if mixed.Magnitude > 1e-6 then mixed.Unit else want
			turnRate *= C.DRAG_TURN
			dragged = true
		end
		-- The angle from atan2, not acos: vectors are single precision, and acos of a dot just under 1 rounds to 0,
		-- which stalls small turns.
		local axis = f:Cross(want)
		local sine = axis.Magnitude
		local cosine = f:Dot(want)
		if sine > 1e-6 or cosine < 0 then
			local angle = math.atan2(sine, cosine)
			-- A turn round keeps its way (over or under) until it's within FLIP_END of done and the velocity, which lags
			-- the nose in a fast turn, has caught up to within FLIP_SETTLE of its speed; or until the stick is let go.
			local settled = math.abs(v.Y - want.Y * v.Magnitude) <= C.FLIP_SETTLE * math.max(v.Magnitude, 1)
			flip = if push > 0 and not dragged and (angle > math.rad(C.FLIP_END) or not settled) then state.flip else 0
			if push > 0 and not dragged and angle > math.rad(C.FLIP_ANGLE) then
				-- Turning round: under, or over the top, through a half loop in its own pitch plane, not round to a
				-- side. Down unless the wanted way is clearly above (FLIP_LEVEL); the roll upright below then makes it
				-- a split-S. About right = forward × up, a positive turn lifts the nose.
				if flip == 0 then
					flip = if want:Dot(u) > C.FLIP_LEVEL then 1 else -1
				end
				axis = f:Cross(u) * flip
			else
				axis = if sine > 1e-6 then axis / sine else u
			end
			local turn = if push > 0 or dragged then math.min(angle * ease(response, dt), turnRate * dt) else angle
			f = rotate(f, axis, turn)
			u = rotate(u, axis, turn)
		end

		-- Roll back upright, except pointing straight up or down, where upright means nothing.
		local upGoal = Vector3.yAxis - f * f.Y
		if upGoal.Magnitude > 0.15 then
			upGoal = upGoal.Unit
			local roll = math.atan2(u:Cross(upGoal):Dot(f), u:Dot(upGoal))
			u = rotate(u, f, roll * ease(C.UPRIGHT_RATE, dt))
		end

		-- Speed along the nose eases to the goal; sideways slip dies away.
		local goal = if boosting
			then stats.boostSpeed
			else stats.cruiseSpeed + (stats.swimSpeed - stats.cruiseSpeed) * push
		local along = v:Dot(f)
		local slip = v - f * along
		if dash then
			along = math.max(along, stats.dashSpeed)
		end
		if surge > 1 then
			along = math.max(along, top)
		end
		along += (goal - along) * ease(if along < goal then C.ACCEL else C.DECEL, dt)
		v = f * along + slip * math.exp(-C.GRIP * dt)

		-- Turning round, it holds its depth: the half loop's fall (or rise) is cancelled, the body moving up or down
		-- only as fast as it will once it faces the wanted way, while its speed carries on along the nose. So it comes
		-- out of a dive, or an up-and-over, at the depth it went in. The climb is the swim speed's, taken before the
		-- surface's hold below, which can be far bigger.
		local body = v
		if flip ~= 0 then
			body = Vector3.new(v.X, v.Y + (want.Y * v.Magnitude - v.Y) * C.FLIP_HOLD, v.Z)
		end

		-- Too slow to leap: hold just under the swell, riding it: the swim velocity, and the body too while it's
		-- turning round, so holding its depth can never lift it out of the water.
		local limit = (surface - stats.skimDepth - p.Y) * C.SKIM_RATE
		if v.Y < stats.leapMinRise and v.Y > limit then
			v = Vector3.new(v.X, limit, v.Z)
		end
		if body.Y < stats.leapMinRise and body.Y > limit then
			body = Vector3.new(body.X, limit, body.Z)
		end
		if flip ~= 0 then
			drive = body
		end
	else
		-- Like a Rocket League car in the air: the stick spins the shark about its own axes. Up flips it forward
		-- (nose down), right rolls it right. A spin held one way winds up, SPIN_BUILD times the roll rate faster each
		-- second up to SPIN_MAX times it, until it's let go or turned the other way.
		if move.X ~= 0 and (state.spinHeld == 0 or (move.X > 0) == (state.spinHeld > 0)) then
			spinHeld = state.spinHeld + (if move.X > 0 then dt else -dt)
		end
		local windUp = math.min(1 + C.SPIN_BUILD * math.abs(spinHeld), C.SPIN_MAX)
		local k = ease(C.AIR_SPIN_RESPONSE, dt)
		spinPitch = state.spinPitch + (-move.Y * stats.airPitchRate - state.spinPitch) * k
		spinRoll = state.spinRoll + (move.X * stats.airRollRate * windUp - state.spinRoll) * k
		local right = f:Cross(u)
		f = rotate(f, right, spinPitch * dt)
		u = rotate(u, right, spinPitch * dt)
		u = rotate(u, f, spinRoll * dt)
		v -= Vector3.new(0, C.AIR_GRAVITY * dt, 0)
	end

	local speed = v.Magnitude
	if speed > top then
		v *= top / speed
	end
	local driven: Vector3 = drive or v
	-- The tug: what the body moves at is what each of the two wants, by their shares. Under water only, and held under the
	-- swell, so being dragged can't lift it out of the water on its own.
	local pull = input.pull
	if pull and not airborne and not onLand then
		local share = input.pullShare or 0
		driven = driven * (1 - share) + pull * share
		local limit = (surface - stats.skimDepth - p.Y) * C.SKIM_RATE
		if driven.Y > limit and v.Y < stats.leapMinRise then
			driven = Vector3.new(driven.X, limit, driven.Z)
		end
	end
	if driven.Magnitude > top then
		driven = driven.Unit * top
	end

	-- Keep the frame unit and square against rounding.
	f = f.Unit
	u -= f * u:Dot(f)
	if u.Magnitude < 1e-3 then
		u = f:Cross(if math.abs(f.X) < 0.9 then Vector3.xAxis else Vector3.zAxis)
	end
	u = u.Unit

	out.position = p + driven * dt
	out.velocity = v
	out.drive = driven
	out.forward = f
	out.up = u
	out.spinPitch = spinPitch
	out.spinRoll = spinRoll
	out.spinHeld = spinHeld
	out.flip = flip
	out.airborne = airborne
	out.onLand = onLand
	out.touching = touching
	out.kick = kick
	out.jumped = jumped
	out.rise = rising
	out.jumpWanted = jumpWanted
	out.hop = if onLand then hop else math.huge
	out.meter = meter
	out.boosting = boosting
	out.boostHeld = input.boost
	out.sinceBoost = sinceBoost
	out.surge = surge
	return out
end

return SwimStep
