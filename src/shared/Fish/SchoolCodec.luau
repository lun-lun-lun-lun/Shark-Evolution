--!strict
-- Spec: wiki/systems/fish-simulation.md (Records)
-- Packs calm-school records into one buffer for the trip to clients, 42 bytes each, and unpacks them, checking the
-- size before reading anything. The server keeps the unpacked records too, so the rounding can't make the server
-- and its clients put a fish in different places.
--
--   0 u16 id          4 u32 seed         16 f32 × 3 centre    32 u16 rise, 1/64 stud     38 u32 alive mask
--   2 u8 species      8 f64 spawn time   28 u16 radius X,     34 u16 yaw, 2π/65536
--   3 u8 count                           30 u16 radius Z,     36 i16 speed, 1/64 stud/s
--                                           1/16 stud

local FishConfig = require(script.Parent.FishConfig)
local CalmSchool = require(script.Parent.CalmSchool)

local SchoolCodec = {}

local SIZE = 42
SchoolCodec.RECORD_SIZE = SIZE

local TWO_PI = 2 * math.pi

local function u16(value: number, step: number): number
	return math.clamp(math.floor(value / step + 0.5), 0, 65535)
end

function SchoolCodec.encode(records: { CalmSchool.Record }): buffer
	local b = buffer.create(#records * SIZE)
	for k, r in records do
		local o = (k - 1) * SIZE
		buffer.writeu16(b, o, r.id)
		buffer.writeu8(b, o + 2, FishConfig.INDEX[r.species])
		buffer.writeu8(b, o + 3, r.count)
		buffer.writeu32(b, o + 4, r.seed)
		buffer.writef64(b, o + 8, r.spawnTime)
		buffer.writef32(b, o + 16, r.center.X)
		buffer.writef32(b, o + 20, r.center.Y)
		buffer.writef32(b, o + 24, r.center.Z)
		buffer.writeu16(b, o + 28, u16(r.radiusX, 1 / 16))
		buffer.writeu16(b, o + 30, u16(r.radiusZ, 1 / 16))
		buffer.writeu16(b, o + 32, u16(r.rise, 1 / 64))
		buffer.writeu16(b, o + 34, math.floor((r.yaw % TWO_PI) / TWO_PI * 65536 + 0.5) % 65536)
		buffer.writei16(b, o + 36, math.clamp(math.floor(r.speed * 64 + 0.5), -32768, 32767))
		buffer.writeu32(b, o + 38, r.alive)
	end
	return b
end

-- The records in b, or none if b isn't a whole number of records within FishConfig.MAX_SCHOOLS. A record naming an
-- unknown species or an impossible count is skipped.
function SchoolCodec.decode(b: buffer): { CalmSchool.Record }
	local records: { CalmSchool.Record } = {}
	local length = buffer.len(b)
	if length % SIZE ~= 0 or length > FishConfig.MAX_SCHOOLS * SIZE then
		return records
	end
	for o = 0, length - SIZE, SIZE do
		local species = FishConfig.ORDER[buffer.readu8(b, o + 2)]
		local count = buffer.readu8(b, o + 3)
		local spawnTime = buffer.readf64(b, o + 8)
		local center = Vector3.new(buffer.readf32(b, o + 16), buffer.readf32(b, o + 20), buffer.readf32(b, o + 24))
		if species and count >= 1 and count <= FishConfig.MAX_COUNT and spawnTime == spawnTime and center == center then
			table.insert(records, {
				id = buffer.readu16(b, o),
				species = species,
				count = count,
				seed = buffer.readu32(b, o + 4),
				spawnTime = spawnTime,
				center = center,
				radiusX = buffer.readu16(b, o + 28) / 16,
				radiusZ = buffer.readu16(b, o + 30) / 16,
				rise = buffer.readu16(b, o + 32) / 64,
				yaw = buffer.readu16(b, o + 34) * TWO_PI / 65536,
				speed = buffer.readi16(b, o + 36) / 64,
				alive = buffer.readu32(b, o + 38),
			})
		end
	end
	return records
end

return SchoolCodec
