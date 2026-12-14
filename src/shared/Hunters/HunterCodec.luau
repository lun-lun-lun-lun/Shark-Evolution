--!strict
--!native
-- Spec: wiki/systems/networking.md (Channel 2: the state stream), wiki/systems/hunters.md (Network)
-- Packs every hunter's state into one buffer, encoded once per server step and sent to every player over an
-- UnreliableRemoteEvent, and unpacks it, checking the size before reading anything. A 10-byte header, then the
-- stream's 10-byte record per hunter, little-endian:
--
--   header  0 u16 sequence   2 f64 server time
--   record  0 u16 id: the kind's number in HunterConfig.ORDER in the top 4 bits, a slot (1-4095) in the low 12
--           2 u16 x, 4 u16 y, 6 u16 z: round((v - MAP_MIN) × 8), 1/8-stud steps
--           8 u8 yaw, 256 steps a turn (0 faces -Z)   9 u8 pitch, 256 steps from -90° to +90°

local HunterConfig = require(script.Parent.HunterConfig)

local HunterCodec = {}

local HEADER = 10
local SIZE = 10
HunterCodec.HEADER_SIZE = HEADER
HunterCodec.RECORD_SIZE = SIZE

-- The corner positions count from. The map spans ±3,072 studs across and reaches 2,432 down, inside the 8,192 studs
-- a u16 at 1/8 stud covers from here.
local MAP_MIN = -4096
local STEPS = 8 -- per stud
local SLOTS = 4096 -- ids per kind
local TWO_PI = 2 * math.pi
HunterCodec.SLOTS = SLOTS

export type Hunter = {
	id: number,
	kind: string,
	position: Vector3,
	forward: Vector3, -- a unit vector
}

export type Snapshot = {
	sequence: number,
	time: number,
	count: number,
	id: { number },
	kind: { string },
	position: { Vector3 },
	forward: { Vector3 },
}

-- The id for slot `slot` (1 to SLOTS - 1) of kind `kind`.
function HunterCodec.id(kind: string, slot: number): number
	return (HunterConfig.INDEX[kind] or 0) * SLOTS + slot
end

local function u16(value: number): number
	return math.clamp(math.floor((value - MAP_MIN) * STEPS + 0.5), 0, 65535)
end

-- The buffer for the first `count` hunters at server time `time`, packet number `sequence` (wraps at 65,536).
function HunterCodec.encode(sequence: number, time: number, hunters: { Hunter }, count: number): buffer
	local b = buffer.create(HEADER + count * SIZE)
	buffer.writeu16(b, 0, sequence % 65536)
	buffer.writef64(b, 2, time)
	for k = 1, count do
		local h = hunters[k]
		local o = HEADER + (k - 1) * SIZE
		local p, f = h.position, h.forward
		buffer.writeu16(b, o, h.id)
		buffer.writeu16(b, o + 2, u16(p.X))
		buffer.writeu16(b, o + 4, u16(p.Y))
		buffer.writeu16(b, o + 6, u16(p.Z))
		local yaw = math.atan2(-f.X, -f.Z)
		local pitch = math.asin(math.clamp(f.Y, -1, 1))
		buffer.writeu8(b, o + 8, math.floor((yaw % TWO_PI) / TWO_PI * 256 + 0.5) % 256)
		buffer.writeu8(b, o + 9, math.clamp(math.floor((pitch / math.pi + 0.5) * 255 + 0.5), 0, 255))
	end
	return b
end

-- A fresh snapshot to decode into, with room for every hunter the server can have.
function HunterCodec.newSnapshot(): Snapshot
	local n = HunterConfig.MAX_TOTAL
	return {
		sequence = 0,
		time = 0,
		count = 0,
		id = table.create(n, 0),
		kind = table.create(n, ""),
		position = table.create(n, Vector3.zero),
		forward = table.create(n, Vector3.new(0, 0, -1)),
	}
end

-- Unpacks b into `into`. False, leaving `into` alone, if b isn't a header plus a whole number of records within
-- MAX_TOTAL, or its time isn't a finite number. A record of an unknown kind is skipped.
function HunterCodec.decode(b: buffer, into: Snapshot): boolean
	local length = buffer.len(b)
	if length < HEADER or (length - HEADER) % SIZE ~= 0 or (length - HEADER) / SIZE > HunterConfig.MAX_TOTAL then
		return false
	end
	local time = buffer.readf64(b, 2)
	if time ~= time or time == math.huge or time == -math.huge then
		return false
	end
	into.sequence = buffer.readu16(b, 0)
	into.time = time
	local count = 0
	for o = HEADER, length - SIZE, SIZE do
		local id = buffer.readu16(b, o)
		local name = HunterConfig.ORDER[id // SLOTS]
		if not name then
			continue
		end
		count += 1
		into.id[count] = id
		into.kind[count] = name
		into.position[count] = Vector3.new(
			buffer.readu16(b, o + 2) / STEPS + MAP_MIN,
			buffer.readu16(b, o + 4) / STEPS + MAP_MIN,
			buffer.readu16(b, o + 6) / STEPS + MAP_MIN
		)
		local yaw = buffer.readu8(b, o + 8) * TWO_PI / 256
		local pitch = (buffer.readu8(b, o + 9) / 255 - 0.5) * math.pi
		local level = math.cos(pitch)
		into.forward[count] = Vector3.new(-math.sin(yaw) * level, math.sin(pitch), -math.cos(yaw) * level)
	end
	into.count = count
	return true
end

return HunterCodec
