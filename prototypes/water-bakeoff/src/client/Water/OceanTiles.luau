--!strict
--!native
-- Spec: wiki/systems/water.md (FFT tile water, The sea)
-- Draws the sea as a pool of small EditableMesh tiles, each 9 × 9 vertices, laid out as a quadtree round the camera:
-- the finest tiles have a vertex every CELL studs, and each level out doubles that, to DRAW_DISTANCE. Every vertex
-- reads the wave field (OceanField) at its own grid point, so nothing is interpolated.
--
-- Levels meet without cracks or pops because a vertex's detail follows a number that only depends on where it rests
-- and where the camera is, its level of detail: whole for most of a level's reach, then rising over the last
-- MORPH_BAND of it. A vertex past its tile's own level slides onto the grid point the coarser level keeps and takes
-- the coarser field's value there, so by the time tiles of two levels touch, the finer one's edge has become the
-- coarser one's. Two tiles that share a point work it out the same way, whatever their levels.
--
-- And from the same moment (since 2026-11-21): every level has a turn, the frame its tiles are written on, and the
-- sea's clock and the camera's place at that turn are what that level goes by until its next: the time its level of
-- the field is read at, by every tile, and where the camera is for that level's reach, in the picking of tiles and
-- in each vertex's level of detail alike. A level out has its turn half as often (OceanConfig LEVEL_GAP_BY_QUALITY),
-- and the nearest levels, up to LEVEL_NEST, share their turns: a level's turn is every nearer level's too. So a
-- fine tile's edge takes the coarse field and the coarse level's camera exactly as its coarse neighbour last did,
-- and two tiles that share a point give it one place however long ago the coarser was written, where each used to
-- go by the frame it was written on, which left hairline gaps between levels written on different frames. The
-- levels beyond LEVEL_NEST share their turns among themselves, on frames the near ones' far levels don't have, so
-- no frame carries the whole sea: where a near tile's vertices slide towards the first of them, further than 230
-- studs off at the shortest reach, the two can stand a stud or so apart for the one frame between the far group's
-- turn and the near group's next, as tiles of any two levels did all the time before. A level of the field is
-- blended only when a tile that reads it is written after its turn. All of it while the tiles are within their
-- script budget: over it they're written as they were before, each level on frames of its own (see OceanTiles.step).
--
-- Out of the camera's view a tile is neither written nor drawn (viewPass): each has a box of bounds far wider than
-- itself (see buildTemplate), so the engine can't cull it, and without this it drew nine tenths of the sea whichever
-- way the camera looked. The pass runs in the render step, after everything that sets the camera, so a tile is shown,
-- and written if it's stale, before the frame it could first be seen in.
--
-- Sunlit (OceanTiles.setRide, where the place has the plain ripple frames): the water plays the ripple frames with
-- no lace on them, so nothing pale lies over its glints, and its colour takes the light through the waves: a vertex
-- the chop has pushed sideways, on a wave's upper flank, is paler, and more so seen along the sun's light. Where
-- the config names a foam lace, the foam near the camera is a second layer of tiles lying just over the nearest
-- ones, wearing the lace and faded in and out by each vertex's alpha. Each of its vertices' UVs is where the vertex
-- rests on the sea, not where the waves have carried it, so the lace rides the water and stretches with it. Beyond
-- the layer's reach, with no lace, or with the camera under the surface, where the water hides the layer, foam is
-- the vertices' own colour. Not sunlit, the lace is the ripple frames' colour map, fixed in the world.
--
-- Far off (OceanConfig DETAIL_LEVELS, MACRO_*, FAR_RIPPLE_*, since 2026-11-13): a vertex keeps less of its waves'
-- own detail the coarser it's drawn, patches of smooth noise that don't repeat vary the sea, and tiles from
-- FAR_RIPPLE_LEVEL out wear one ripple frame, still and larger, so from high up the sea neither flickers nor
-- shows the field's repeat.
--
-- See-through (OceanTiles.setTransparency, the player's settings since 2026-11-12): each vertex's alpha is the water's
-- with its whitecap laid over it, as see-through as the settings say seen from straight above and nearly opaque at a
-- glance, as water mirrors the sky there; the foam layer shows as much as the whitecaps' setting leaves of it.
--
-- A set of ripple frames is warmed up the first time it is shown (see warmBegin): the engine makes a material
-- ready only once something drawn wears it, which took a phone about 0.7 s a frame, and until then the frame is
-- drawn with no ripples at all.
--
-- The pool is the size the quality level uses (OceanConfig POOL_BY_QUALITY, makeTiles and on): it grows a few tiles
-- a frame when the level rises, and the spare ones are destroyed once the level has been lower for a while.
--
-- Client-side decoration: nothing here decides the game. Gameplay's surface while this sea is on is the same wave
-- field, through Swell.height.

local AssetService = game:GetService("AssetService")
local Lighting = game:GetService("Lighting")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local OceanField = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Water"):WaitForChild("OceanField"))

local QUADS = 8
local SIDE = QUADS + 1
local POINTS = SIDE * SIDE
local FOAM_STEPS = 8
local FIELDS = OceanField.FIELDS
local PARKED = CFrame.new(0, -20000, 0)

type Foam = {
	part: MeshPart,
	mesh: EditableMesh,
	-- Out of sight by its LocalTransparencyModifier: waiting in the pool, or over a tile the camera can't see.
	hidden: boolean,
}

-- A mark's share of one water tile (see Marks, below): a foam tile whose vertices rest evenly over a rectangle of
-- that tile's square.
type MarkPatch = {
	foam: Foam,
	-- The step of the mark's colour its part wears (markShades).
	shade: number,
	-- Its water tile's key, and that tile's corner on the sea.
	key: number,
	originX: number,
	originZ: number,
	x0: number,
	z0: number,
	x1: number,
	z1: number,
	-- Whether a shore stills the sea anywhere on its water tile, as that tile counts it.
	still: boolean,
}

-- A point of a wake (see Wakes, below): where its middle rests on the sea, which way is across it and how far its
-- foam reaches either side, when it was laid and how long it lasts, how strong it is, and how much of that this
-- one keeps (a number of its own, so the strip is uneven along its length).
type WakeStation = {
	x: number,
	z: number,
	sideX: number,
	sideZ: number,
	half: number,
	born: number,
	life: number,
	strength: number,
	keep: number,
}

-- A wake's share of one water tile: a foam tile whose vertices are a ribbon four across along up to WAKE_ROOM
-- of the wake's stations, in the order they were laid.
type WakePatch = {
	foam: Foam,
	key: number,
	originX: number,
	originZ: number,
	still: boolean,
	stations: { WakeStation },
}

-- One swimmer's wake: its patches, oldest first, the one its newest stations go on, its newest station (which
-- follows the swimmer until it is far enough from the one before to be left behind), and when it was last added to.
type WakeTrail = {
	patches: { WakePatch },
	current: WakePatch?,
	head: WakeStation?,
	last: WakeStation?,
	seen: number,
}

-- Foam something left on the water: where, how far it spreads (studs), when it was laid (the sea's clock) and how
-- long it lasts, how long it takes to spread and how long its bright edge shows (seconds), how strong it is (0 to
-- 1), a number of its own for its outline, and its patches.
type Mark = {
	x: number,
	z: number,
	radius: number,
	born: number,
	life: number,
	spread: number,
	front: number,
	strength: number,
	seed: number,
	patches: { MarkPatch },
	-- A wide mark has no patches: the tiles draw it with their own foam (see Marks).
	wide: boolean,
	-- What it is this step (stepMarks), for markShown: how far it has spread, how much of its bright edge and of
	-- its middle is left, the threshold it thins by, its age as a share of its life, the most it covers, and the
	-- scales of its outline's and its thinning's noise.
	reachNow: number,
	frontNow: number,
	bodyNow: number,
	thinNow: number,
	uNow: number,
	mostNow: number,
	lobe: number,
	grain: number,
}

type Tile = {
	part: MeshPart,
	mesh: EditableMesh,
	-- What its foam layer's UVs were last written for: whether any vertex could have slid, where its level's camera
	-- was (its height over the sea for y) and the first level's reach.
	uvSlid: boolean,
	uvX: number,
	uvY: number,
	uvZ: number,
	uvReach: number,
	-- The foam layer's tile over this one, while it has foam near the camera.
	foam: Foam?,
	-- The colour step each vertex was last given, so a tile whose colours haven't changed skips the write.
	shades: { number },
	-- The same for its alpha, while the sea is see-through.
	clears: { number },
	-- Its vertices' slopes as last written, along x and z, once it's been a far tile (Studio's measure, stats.farTurn).
	slopes: { number }?,
	-- The heave each vertex was given when the tile was last written, in studs, and whether it was given any: a
	-- mark on the tile stands on the heaved water by these.
	heave: { number }?,
	heaved: boolean,
	level: number,
	ix: number,
	iz: number,
	key: number,
	-- Its square on the sea, kept while it leaves: the middle, and half its width.
	cx: number,
	cz: number,
	half: number,
	-- Whether a shore stills the sea anywhere near it: found once, as it's placed.
	still: boolean,
	-- The selection pass that last wanted this tile, and the frame it was last written (0: not since it was placed).
	seen: number,
	written: number,
	-- Whether any of it can be on screen (viewPass), and whether its LocalTransparencyModifier has it out of sight:
	-- out of view, or waiting in the pool.
	inView: boolean,
	hidden: boolean,
}

local OceanTiles = {}

local config: { [string]: any }
local field: OceanField.Field
local folder: Folder

local tiles: { Tile } = {}
local byKey: { [number]: Tile } = {}
local free: { Tile } = {}
-- Tiles let go last frame: parked this frame, once what replaces them has had a frame to show.
local leaving: { Tile } = {}
-- The ids every water tile's mesh shares: each is a copy of one template, and a copy keeps its ids.
local tileIds = { vertex = {} :: { number }, colour = {} :: { number }, normal = {} :: { number } }

-- The pool (OceanConfig POOL_BY_QUALITY and on): how many water and foam tiles the quality level wants made, whether
-- the mesh budget has said no to more, whether more are being made now (grow, in a thread of its own, as the creates
-- may yield), when the level last asked for fewer (os.clock), and how many have ever been made, for their names.
local pool = {
	want = 0,
	foamWant = 0,
	full = false,
	foamFull = false,
	growing = false,
	lowerSince = 0,
	named = 0,
	foamNamed = 0,
	-- The quality level as an index, 1 to 4 (OceanTiles.setQuality; 0 until anything has said), and the reach and
	-- the foam layer's levels it asks for: more of either waits for the pool to have grown.
	quality = 0,
	reach = 0,
	foamLevels = 2,
	-- The first level's reach as the quality level has it now (reachBase), and how much of it a pool short of tiles
	-- leaves (`squeeze`, and the frame it last changed): see reach0.
	reachBase = 0,
	squeeze = 1,
	squeezedAt = 0,
	-- The tiles' pace (see turnAt): the nearest level has its turn every `slow` frames, 1 to 4, by how the script time
	-- a frame (smoothed, in milliseconds) stands to the quality level's budget; and whether the levels share their
	-- turns, as they do at a `slow` of 1.
	slow = 1,
	smoothed = 0,
	budget = 2,
	exact = false,
}

-- How much of the sea a point keeps near land (Swell.calm), or nil where there's no land to still it.
local calm: ((x: number, z: number) -> number)? = nil
-- Whether the tiles are the sea being drawn: off, they wait out of sight and nothing here runs.
local shown = false
-- The ripple frames: one MaterialVariant each, switched for every tile at once through the base material.
local ripples = {
	material = Enum.Material.Salt :: Enum.Material,
	names = {} :: { string },
	-- The same frames with no colour map, for the water under the riding foam layer.
	plain = {} :: { string },
	shown = 0,
	-- The beat (OceanTiles.step): how many frames have gone by, each held for `hold` of the frames drawn, of which
	-- the one showing has had `held`; `pace` is the seconds a drawn frame takes, smoothed, and `clock` when the last
	-- one was.
	beat = 0,
	hold = 4,
	held = 0,
	pace = 1 / 60,
	clock = 0,
}
-- Warming a set of frames up: the set, when it began, and one small part wearing each frame, held in the camera's
-- view. A set that has been through it plays whole.
local warm = {
	set = nil :: { string }?,
	from = 0,
	parts = {} :: { BasePart },
	offsets = {} :: { CFrame },
	frames = {} :: { CFrame },
	done = {} :: { [{ string }]: boolean },
}

-- Sunlit (see the top of the file): possible where the place has the plain ripple frames, and on when asked for.
local rideAble = false
local ride = false
-- The light through the waves: the sun's direction (nothing at night), the camera's height over the sea, and the
-- config's numbers as the vertex loop wants them.
local sunX, sunY, sunZ = 0, 0, 0
local viewHeight = 0
local sunHeight = 1
local sunShift = 0
local sunReach2 = 1
local sunBase = 0
local sunToward = 0
local sunAway = 0
-- The foam layer, where the config names a lace for it.
local foamAble = false
local foams: { Foam } = {}
local foamFree: { Foam } = {}
local foamIds =
	{ vertex = {} :: { number }, colour = {} :: { number }, normal = {} :: { number }, uv = {} :: { number } }
-- Tiles of levels under this carry the foam layer, out to foamRange studs, fading over its last third.
local foamLevels = 2
local foamRange = 0
local foamLift = 0.15
-- A vertex's alpha is nothing up to foamEdge of cover and foamMost from 1 / foamSteep more.
local foamEdge = 0.1
local foamSteep = 2
local foamMost = 0.9
local foamOver = 1
local crestFrom = 0
local crestSpan = 1
local crestStrength = 0.9
local uvScale = 1 / 32
-- Which side of the surface the camera is on (with OceanConfig FOAM_SIDE_HYSTERESIS, as the water's own crossing
-- has), and how much of the foam layer that leaves: 1 over the sea, 0 under it, where the water hides the layer,
-- eased between over FOAM_SIDE_FADE seconds. layerNow is that times the whitecaps' setting, and foamOverNow how
-- much of the vertices' own foam the layer stands in for now.
local layerSide = 1
local layerNow = 1
local foamOverNow = 1
-- How far the camera travels, at the finest level and doubling a level, before a tile whose vertices are sliding
-- has its foam layer's UVs worked out again (OceanConfig FOAM_UV_TRAVEL).
local uvTravel = 0
-- See-through (OceanTiles.setTransparency): how see-through the water is and its whitecaps over it, 0 to 1, whether
-- the water is at all (then its tiles are a little see-through themselves and each vertex has its own alpha), and
-- each vertex's alpha by its step, CLEAR_STEPS of the view's angle times FOAM_STEPS of its foam.
local seaClear = 0
local capClear = 0
local clearOn = false
local clearSteps = 8
local fresnelPower = 5
local clearPalette: { number } = {}
-- Where there's nothing under the sea to see, it isn't see-through (OceanConfig CLEAR_EDGE_FADE and on): inside the
-- map's box (setClearArea) up to clearEdge studs from its edge, within clearNear studs across from the camera, out
-- to clearFar, and as much as the camera's height leaves (clearHigh, this frame's).
local clearArea = false
local clearX0, clearZ0, clearX1, clearZ1 = 0, 0, 0, 0
local clearEdge = 48
local clearNear = 600
local clearFar = 1000
local clearHighFrom = 250
local clearHighTo = 700
local clearHigh = 1
-- How much of the foam layer shows, and how far its parts sit over their tiles' (FOAM_SORT_LIFT).
local layerShow = 1
local sortLift = 0
-- Marks (see Marks, below): those on the water, oldest first, how many foam tiles they hold and may hold at the
-- quality level, and OceanConfig's MARK_* numbers. markHold is an age every mark is drawn at, for Studio's pictures.
local marks: { Mark } = {}
local markHeld = 0
local markMost = 0
local markSet = {
	tiles = 4,
	margin = 1.4,
	lift = 0.1,
	sortLift = 2,
	fadeFrom = 0.48,
	fadeTo = 0.66,
	join = 0.8,
	cover = 0.95,
	-- A mark this many studs in radius or more is drawn by the tiles' own foam (MARK_WIDE), where the quality level
	-- has it (MARK_WIDE_BY_QUALITY); `wides` is how many such are on the water.
	wideFrom = 14,
	wideAble = false,
	wides = 0,
	-- Wakes (see Wakes): each swimmer's, by whatever names it, and four ids and UVs at a time for a station's
	-- vertices.
	trails = {} :: { [any]: WakeTrail },
	ids4 = { 0, 0, 0, 0 },
	uv4 = { Vector2.zero, Vector2.zero, Vector2.zero, Vector2.zero },
}
-- Stations a wake's patch has room for: the foam tile's nine columns are two strips of four with one between, each
-- strip nine stations long, the second starting with the station the first ended on. And where a strip's four
-- vertices stand across the wake, as shares of its half width: its two edges, and the two the foam lies between.
local WAKE_ROOM = 17
local WAKE_ACROSS = { -1, -0.45, 0.45, 1 }
local markHold: number? = nil
-- Heave (OceanTiles.setHeave, since 2026-11-24): what a splash does to the water's shape, a dent that rebounds and a
-- ring that runs out from it (the water's Ripples, a closed form of the splash and the clock), added to the first
-- level's vertices: the user, of the sea, "the water movement doesnt seem to react to big impacts". Only the first
-- level draws it, whole where its vertices are their own and less as they slide (by the share of the coarser level
-- they have taken on), nothing from the second level out: a ring is a few of the first level's cells long and
-- would be noise on coarser ones, and so two tiles that share a vertex give it one heave whatever their levels,
-- from the first level's own turn alone. `heave.now` says whether any heave is on the water this step and the box
-- round all of it; a tile outside the box pays nothing. Drawn only: the game's own surface (Swell.height) hasn't it.
-- (One table, as the marks' numbers are: a Luau function holds 200 locals at the most, and this module has them.)
local heave = {
	sample = nil :: ((x: number, z: number, time: number) -> (number, number, number))?,
	box = nil :: ((time: number) -> (number, number, number, number))?,
	-- whether the quality level draws it, and how much of its height (OceanConfig HEAVE_BY_QUALITY, HEAVE_GAIN)
	able = false,
	gain = 1,
	now = false,
	x0 = 0,
	z0 = 0,
	x1 = 0,
	z1 = 0,
}
-- A young mark is thick foam, white between the lace's threads too, and thins to the layer's own colour there:
-- MARK_SHADES steps from MARK_FRESH_COLOUR to FOAM_LAYER_COLOUR, each patch's part wearing the step its mark is at.
local MARK_SHADES = 12
local markShades: { Color3 } = {}
-- Every level's UVs for a tile none of whose vertices has slid: the same for every such tile.
local levelUvs: { { Vector2 } } = {}

local levels = 0
local cell = 8
local seaY = 0
-- The first level's reach and where its vertices start to slide, in studs; each level out doubles both. It's the
-- quality level's reach (reachBase) times `squeeze`, which shrinks while the pool runs short of tiles (OceanTiles.step):
-- a phone's mesh budget can hold fewer tiles than a level's reach needs, and a shorter reach needs fewer.
local reach0 = 0
local band = 0.3
-- How far the sea is drawn this frame: OceanConfig DRAW_DISTANCE, or further from a camera high over it
-- (DRAW_PER_HEIGHT).
local drawNow = 3000
-- The share of that over which a see-through sea fades out at its far end (OceanConfig SEA_END_FADE).
local endFade = 0
local tileStuds: { number } = {}
local power: { number } = {}
local mipSize: { number } = {}
local palette: { Color3 } = {}
local heightSteps = 32
local heightRange = 1
-- The patches (OceanConfig MACRO_*): a table of smooth noise NOISE a side, its two scales (per stud) and mix, and how
-- far they move a vertex's colour, its foam and how much of its waves' detail it keeps.
local NOISE = 64
local noise: { number } = table.create(NOISE * NOISE, 0)
local macroA = 1 / 1100
local macroB = 1 / 420
local macroMix = 0.6
local macroDetail = 0
local patchShift = 0
local patchFoam = 0
-- How much of its waves' detail a vertex keeps by its level of detail (OceanConfig DETAIL_LEVELS, DETAIL_LEAST), and
-- the light it eases to: the sea's average push, found once from the field.
local detailFrom = 1
local detailSpan = 1
local detailLeast = 1
local pushMean = -1
-- Tiles of farLevel and out wear one still ripple frame, larger (OceanConfig FAR_RIPPLE_*): its names, sunlit and
-- not, each made the first time a tile wears it.
local farLevel = math.huge
local farRipple: string? = nil
local farPlain: string? = nil

local positions: { Vector3 } = table.create(POINTS, Vector3.zero)
local lifted: { Vector3 } = table.create(POINTS, Vector3.zero)
local alphas: { number } = table.create(POINTS, 0)
local clearAlphas: { number } = table.create(POINTS, 1)
local uvs: { Vector2 } = table.create(POINTS, Vector2.zero)
local restXs: { number } = table.create(POINTS, 0)
local restZs: { number } = table.create(POINTS, 0)
local normals: { Vector3 } = table.create(POINTS, Vector3.yAxis)
local colours: { Color3 } = table.create(POINTS, Color3.new())
local moveParts: { BasePart } = {}
local moveFrames: { CFrame } = {}

local wantLevel: { number } = {}
local wantX: { number } = {}
local wantZ: { number } = {}
local wantCount = 0
-- The wanted tiles nothing is in place for yet, by their place in the lists above.
local needed: { number } = {}

-- For the script governor's step back (step): how many tiles each level has in view this step, and the smoothed
-- time of the loop that writes them, apart from the rest of the step.
local viewCount: { number } = { 0, 0, 0, 0, 0, 0, 0, 0 }
local wrote = 0
local frame = 0
-- A level's tiles are all written on the same frame, its turn (see the top of the file). Within the script budget
-- the nearest level has a turn every frame, and level L every gaps[L + 1] of them: 1, then OceanConfig
-- LEVEL_GAP_BY_QUALITY's number for the quality level, doubling a level; which of those, and what happens over the
-- budget, is OceanTiles.step's to say. turnAt is the frame of each level's last turn, turnTime the sea's
-- clock then, and turnX, turnZ and turnH where the camera was (its height over the sea, and turnH2 that squared);
-- tableTime is the time each level of the field's `now` holds. turnAll makes the next step a turn for every level:
-- the first, the first after the sea was hidden, and after any change of the levels' reach.
local gaps: { number } = {}
local turnAt: { number } = {}
local turnTime: { number } = {}
local turnX: { number } = {}
local turnZ: { number } = {}
local turnH: { number } = {}
local turnH2: { number } = {}
local tableTime: { number } = {}
local turnAll = true

-- The camera's view this frame, for telling which tiles any of it could show (viewPass, and OceanTiles.step for a
-- tile it places): its four sides as planes through the camera, each as what sees wants of it, how far a vertex
-- can stand from where it rests (sideways, and up or down), the camera itself, and the pass's own script time
-- since the last step, in seconds, which the step counts into its budget.
local viewNx: { number } = { 0, 0, 0, 0 }
local viewNz: { number } = { 0, 0, 0, 0 }
local viewBase: { number } = { 0, 0, 0, 0 }
local viewSpread: { number } = { 0, 0, 0, 0 }
local viewSide = 0
local viewUp = 0
-- With them: the game's frame probe (its Shared.Perf.Probe), where the game is installed beside the water, which
-- times the view pass under its own name; and which side of the surface the camera is on (`above`, see layerSide)
-- with the sea's clock at the last step.
local view = { camera = nil :: Camera?, bound = false, spent = 0, probe = nil :: any, above = true, clock = 0 }

-- Only Studio reads how far the far tiles' slopes turn between writes (stats.farTurn, for its measure of their
-- flicker), so only there does each far tile keep its last slopes: two numbers a vertex, 2.6 KB a tile, about half a
-- MB of a client's heap once every tile has been a far one. Studio also gets the tiles' numbers once a second, in
-- the folder's Stats attribute, for the playtests.
local measuring = RunService:IsStudio()

local stats = {
	tiles = 0,
	inView = 0,
	written = 0,
	vertices = 0,
	milliseconds = 0,
	starved = 0,
	squeeze = 1,
	slow = 1,
	foam = 0,
	-- Marks on the water (OceanTiles.mark), and tiles written with a splash's heave since the sea started.
	marks = 0,
	heaved = 0,
	-- The pool's tiles, how many of them wait, and the foam layer's; the ripple frames the sea has, and how many of
	-- them it plays (fewer while they warm up).
	pool = 0,
	free = 0,
	foamPool = 0,
	frames = 0,
	playing = 0,
	-- How much of the foam layer the camera's side of the surface leaves, 0 to 1.
	layer = 1,
	-- Since the sea started: points of the field blended, sets of foam UVs written, tiles written by the view pass
	-- as they came into view, tiles and foam tiles made, and destroyed.
	blended = 0,
	uvWrites = 0,
	revealed = 0,
	made = 0,
	freed = 0,
	-- Far tiles' (level 2 and out) colour steps changed, summed over every vertex written, and those vertices: how
	-- much they jump each time they're written, which a camera high over the sea sees as flicker (Studio's measure).
	farJump = 0,
	farVertices = 0,
	-- And their slopes' change (along x and z, summed), each time they're written: how much far lighting jumps.
	farTurn = 0,
}
-- Studio's once-a-second line (see `measuring`): frames since the last, and what they added up to.
local tally = { frames = 0, written = 0, most = 0, blended = 0, uvWrites = 0, revealed = 0, at = 0 }

local function buildPalette()
	heightSteps = config.COLOUR_STEPS
	heightRange = config.COLOUR_RANGE * field.sigma
	table.clear(palette)
	-- Sunlit, the water has a ramp of its own: the swell's bright blue (OceanConfig.RIDE_RAMP).
	local ramp: { Color3 } = if ride then config.RIDE_RAMP else config.COLOUR_RAMP
	local stops: { number } = config.COLOUR_STOPS
	patchShift = config.PATCH_SHIFT * (heightSteps - 1)
	patchFoam = config.PATCH_FOAM
	for h = 0, heightSteps - 1 do
		local t = h / (heightSteps - 1)
		local water: Color3 = ramp[#ramp]
		for stop = 1, #ramp - 1 do
			if t <= stops[stop + 1] then
				local share = (t - stops[stop]) / (stops[stop + 1] - stops[stop])
				water = ramp[stop]:Lerp(ramp[stop + 1], math.clamp(share, 0, 1))
				break
			end
		end
		-- The whitecap's foam laid over the water, each as see-through as the settings say: where the water is
		-- clear, its colour is mostly the foam's even where the foam is thin.
		local foamColour: Color3 = config.FOAM_COLOUR
		local waterOpacity = 1 - seaClear
		for f = 0, FOAM_STEPS - 1 do
			local foam = (f / (FOAM_STEPS - 1)) ^ 0.8 * (1 - capClear)
			local opacity = foam + waterOpacity * (1 - foam)
			local under = waterOpacity * (1 - foam)
			palette[h * FOAM_STEPS + f + 1] = if opacity > 1e-4
				then Color3.new(
					(foamColour.R * foam + water.R * under) / opacity,
					(foamColour.G * foam + water.G * under) / opacity,
					(foamColour.B * foam + water.B * under) / opacity
				)
				else water
		end
	end
	-- Each vertex's alpha, by how nearly straight down it's seen and its foam, over the part's own (see OceanConfig).
	local partOpacity = 1 - config.CLEAR_PART_TRANSPARENCY
	for k = 0, clearSteps - 1 do
		local clearness = k / (clearSteps - 1)
		for f = 0, FOAM_STEPS - 1 do
			local foam = (f / (FOAM_STEPS - 1)) ^ 0.8 * (1 - capClear)
			local opacity = foam + (1 - seaClear) * (1 - foam)
			clearPalette[k * FOAM_STEPS + f + 1] = math.min(1, (1 - (1 - opacity) * clearness) / partOpacity)
		end
	end
end

-- Smooth noise over the sea, −1 to 1: the table's four values round (x, z), in table cells, eased between.
local function valueNoise(x: number, z: number): number
	local ix, iz = x // 1, z // 1
	local fx, fz = x - ix, z - iz
	fx = fx * fx * (3 - 2 * fx)
	fz = fz * fz * (3 - 2 * fz)
	local x0 = ix % NOISE
	local x1 = (x0 + 1) % NOISE
	local z0 = (iz % NOISE) * NOISE
	local z1 = ((iz + 1) % NOISE) * NOISE
	local a = noise[z0 + x0 + 1]
	local b = noise[z0 + x1 + 1]
	local top = a + (b - a) * fx
	local c = noise[z1 + x0 + 1]
	return top + (c + (noise[z1 + x1 + 1] - c) * fx - top) * fz
end

-- A still frame for far tiles, larger: a copy of the first of a set, which shares its images. "" where the place
-- hasn't the set.
local function farName(names: { string }, name: string): string
	local frames = MaterialService:FindFirstChild("WaterFlipbook")
	local first = if frames and names[1] then frames:FindFirstChild(names[1]) else nil
	if not frames or not first or not first:IsA("MaterialVariant") then
		return ""
	end
	local made = frames:FindFirstChild(name)
	if not made or not made:IsA("MaterialVariant") then
		made = first:Clone()
	end
	local variant = made :: MaterialVariant
	variant.Name = name
	variant.StudsPerTile = config.RIPPLE_STUDS * (config.FAR_RIPPLE_SCALE or 1)
	variant.Parent = frames
	return name
end

-- The still ripple frame a tile of `level` wears, or "" for the frames the whole sea plays (FAR_RIPPLE_LEVEL). Each
-- set's is made the first time a tile wears it, so the sunlit sea never makes the other set's.
local function rippleFor(level: number): string
	if level < farLevel then
		return ""
	end
	if ride then
		local plain = farPlain
		if plain == nil then
			local made = farName(ripples.plain, config.RIPPLE_PLAIN_PREFIX .. "Far")
			farPlain = made
			return made
		end
		return plain
	end
	local ripple = farRipple
	if ripple == nil then
		local made = farName(ripples.names, config.RIPPLE_PREFIX .. "Far")
		farRipple = made
		return made
	end
	return ripple
end

-- The mesh every tile is a copy of: a 9 × 9 grid with its diagonals alternating, so a tile whose odd vertices have
-- slid onto the even ones is the coarser grid, and one triangle of no area whose corners claim a box far wider and
-- deeper than the tile. The engine's distance culling at low graphics levels goes by a mesh's bounds, so the box
-- keeps a far tile drawn; the box is also what lets a tile's vertices move anywhere inside it and still be drawn.
-- Made blank, it can still grow, and a client's mesh budget is charged 10 MiB for it whatever it holds, so whoever
-- makes it destroys it as soon as one fixed-size copy exists.
local function buildTemplate(
	half: number,
	depth: number,
	colour: Color3,
	alpha: number
): (EditableMesh, { number }, { number }, { number }, { number })
	local mesh = AssetService:CreateEditableMesh()
	if mesh == nil then
		error("no room left for an EditableMesh")
	end
	local vertexIds: { number } = table.create(POINTS, 0)
	local colourIds: { number } = table.create(POINTS, 0)
	local normalIds: { number } = table.create(POINTS, 0)
	local uvIds: { number } = table.create(POINTS, 0)
	local built, problem = pcall(function()
		local white = colour
		for j = 0, QUADS do
			for i = 0, QUADS do
				local n = j * SIDE + i + 1
				vertexIds[n] = mesh:AddVertex(Vector3.new((i - QUADS / 2) * cell, 0, (j - QUADS / 2) * cell))
				colourIds[n] = mesh:AddColor(white, alpha)
				normalIds[n] = mesh:AddNormal(Vector3.yAxis)
				-- A material ignores these. Riding, they are rewritten for each tile's level (see the top of the file).
				uvIds[n] = mesh:AddUV(Vector2.new(i * cell * uvScale, -j * cell * uvScale))
			end
		end
		local function triangle(a: number, b: number, c: number)
			local face = mesh:AddTriangle(vertexIds[a], vertexIds[b], vertexIds[c])
			mesh:SetFaceColors(face, { colourIds[a], colourIds[b], colourIds[c] })
			mesh:SetFaceNormals(face, { normalIds[a], normalIds[b], normalIds[c] })
			mesh:SetFaceUVs(face, { uvIds[a], uvIds[b], uvIds[c] })
		end
		for j = 0, QUADS - 1 do
			for i = 0, QUADS - 1 do
				local a = j * SIDE + i + 1
				local b = a + 1
				local c = a + SIDE
				local d = c + 1
				-- The quad that's left when a 2 × 2 block slides together is its far corner's: give it the diagonal
				-- the coarser grid would, and alternate the rest.
				local forward
				if i % 2 == 1 and j % 2 == 1 then
					forward = ((i - 1) / 2 + (j - 1) / 2) % 2 == 0
				else
					forward = (i + j) % 2 == 0
				end
				if forward then
					triangle(a, c, d)
					triangle(a, d, b)
				else
					triangle(a, c, b)
					triangle(b, c, d)
				end
			end
		end
		local corner = mesh:AddVertex(Vector3.new(-half, -depth, -half))
		local opposite = mesh:AddVertex(Vector3.new(half, depth, half))
		local middle = mesh:AddVertex(Vector3.zero)
		local boundsColour = mesh:AddColor(white, alpha)
		local boundsUv = mesh:AddUV(Vector2.zero)
		local boundsNormal = mesh:AddNormal(Vector3.yAxis)
		local boundsFace = mesh:AddTriangle(corner, middle, opposite)
		mesh:SetFaceColors(boundsFace, { boundsColour, boundsColour, boundsColour })
		mesh:SetFaceNormals(boundsFace, { boundsNormal, boundsNormal, boundsNormal })
		mesh:SetFaceUVs(boundsFace, { boundsUv, boundsUv, boundsUv })
	end)
	if not built then
		mesh:Destroy()
		error(problem, 0)
	end
	return mesh, vertexIds, colourIds, normalIds, uvIds
end

-- A part drawing `mesh`, set up as every part of the sea is: out of sight until the view pass shows it. Box
-- collision makes the part in 0.03 ms where the default took 4. If the part can't be made the mesh goes too.
local function newPart(mesh: EditableMesh, name: string): MeshPart
	local made, result = pcall(function(): MeshPart
		return AssetService:CreateMeshPartAsync(Content.fromObject(mesh), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
	end)
	if not made then
		mesh:Destroy()
		error(result, 0)
	end
	local part = result :: MeshPart
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.DoubleSided = true
	part.LocalTransparencyModifier = 1
	part.CFrame = PARKED
	return part
end

-- One tile: a fixed-size copy of `source`, which keeps its ids, as a copy of a copy does (Studio, 2026-11-21). A
-- client's memory budget holds only about eight meshes made blank, which can still grow, and hundreds of fixed-size
-- ones (Studio, 2026-11-11). Nothing when the budget says no.
local function newTile(source: EditableMesh): Tile?
	local mesh = AssetService:CreateEditableMeshAsync(Content.fromObject(source), { FixedSize = true })
	if mesh == nil then
		return nil
	end
	pool.named += 1
	local part = newPart(mesh, "OceanTile" .. pool.named)
	part.Material = (Enum.Material :: any)[config.MATERIAL]
	part.Color = Color3.new(1, 1, 1)
	part.Transparency = if clearOn then config.CLEAR_PART_TRANSPARENCY else 0
	part.Parent = folder
	return {
		part = part,
		mesh = mesh,
		uvSlid = false,
		uvX = 0,
		uvY = 0,
		uvZ = 0,
		uvReach = 0,
		foam = nil,
		shades = table.create(POINTS, -1),
		clears = table.create(POINTS, -1),
		slopes = nil,
		heave = nil,
		heaved = false,
		level = -1,
		ix = 0,
		iz = 0,
		key = -1,
		cx = 0,
		cz = 0,
		half = 0,
		still = false,
		seen = 0,
		written = 0,
		inView = false,
		hidden = true,
	}
end

-- One tile of the foam layer: a matt part wearing the lace on the mesh's UVs, with the layer's colour in the lace's
-- clear pools, as thin foam lies between the threads of thick foam. Each vertex's alpha fades it in and out, so its
-- edge is as soft as the water's own colours.
--
-- From 2026-11-11 to the phone test of 2026-11-12 this was a decal on an invisible part, which keeps the pools
-- clear but takes nothing from its vertices: it showed by standing over the water or lying under it, vertex by
-- vertex. Its edge was then a line across triangles, which jumped as each vertex crossed over, and whole tiles of
-- it came and went; in play the foam turned and shifted in straight-edged pieces.
local function newFoam(source: EditableMesh): Foam?
	local mesh = AssetService:CreateEditableMeshAsync(Content.fromObject(source), { FixedSize = true })
	if mesh == nil then
		return nil
	end
	pool.foamNamed += 1
	local part = newPart(mesh, "OceanFoam" .. pool.foamNamed)
	-- Matt: a glossy layer over the water mirrored the sky and washed the lace out (Studio, 2026-11-11).
	part.Material = Enum.Material.Fabric
	part.Color = config.FOAM_LAYER_COLOUR
	-- A vertex's alpha only shows on a part that is itself a little see-through (Studio, 2026-11-11).
	part.Transparency = config.FOAM_LAYER_TRANSPARENCY
	part.TextureID = config.FOAM_TEXTURE
	part.Parent = folder
	return { part = part, mesh = mesh, hidden = true }
end

-- The pool's four moves. Each of the make ones yields, so neither is called from a frame's step: OceanTiles.start
-- and `grow` call them from threads of their own. To let the whole pool go while something else draws the sea,
-- hide the tiles (OceanTiles.show) and free every one; a later makeTiles starts again from a blank template.
--
-- Makes up to `count` more water tiles, each a fixed-size copy of one the pool has, or of a blank template where
-- it has none, which goes as soon as its first copy exists. Returns how many it made: fewer than asked when the
-- mesh budget says no (pool.full, until a tile is freed). Errors where the place can't make meshes at all.
local function makeTiles(count: number): number
	local made = 0
	while made < count do
		local first = tiles[1]
		local blank: EditableMesh? = nil
		local source: EditableMesh
		if first then
			source = first.mesh
		else
			-- (a water tile's UVs are never written: its material goes by where its vertices are)
			source, tileIds.vertex, tileIds.colour, tileIds.normal =
				buildTemplate(config.BOUNDS_HALF, config.BOUNDS_DEPTH, Color3.new(1, 1, 1), 1)
			blank = source
		end
		local fine, result = pcall(newTile, source)
		if blank then
			blank:Destroy()
		end
		if not fine then
			error(result, 0)
		end
		local tile = result :: Tile?
		if tile == nil then
			pool.full = true
			break
		end
		tiles[#tiles + 1] = tile
		free[#free + 1] = tile
		made += 1
	end
	stats.made += made
	return made
end

-- The same for the foam layer's tiles, which reach no further than their own tile and the waves' height.
local function makeFoams(count: number): number
	local made = 0
	while made < count do
		local first = foams[1]
		local blank: EditableMesh? = nil
		local source: EditableMesh
		if first then
			source = first.mesh
		else
			source, foamIds.vertex, foamIds.colour, foamIds.normal, foamIds.uv =
				buildTemplate(config.FOAM_BOUNDS_HALF, config.FOAM_BOUNDS_DEPTH, Color3.new(1, 1, 1), 0)
			blank = source
		end
		local fine, result = pcall(newFoam, source)
		if blank then
			blank:Destroy()
		end
		if not fine then
			error(result, 0)
		end
		local foam = result :: Foam?
		if foam == nil then
			pool.foamFull = true
			break
		end
		foams[#foams + 1] = foam
		foamFree[#foamFree + 1] = foam
		made += 1
	end
	stats.made += made
	return made
end

-- Destroys up to `count` water tiles that wait in the pool, part and mesh, which gives their share of the mesh
-- budget back. Returns how many went.
local function freeTiles(count: number): number
	local freed = 0
	while freed < count and #free > 0 do
		local tile = table.remove(free) :: Tile
		local at = table.find(tiles, tile)
		if at then
			tiles[at] = tiles[#tiles]
			tiles[#tiles] = nil
		end
		tile.part:Destroy()
		tile.mesh:Destroy()
		freed += 1
	end
	if freed > 0 then
		pool.full = false
		stats.freed += freed
	end
	return freed
end

local function freeFoams(count: number): number
	local freed = 0
	while freed < count and #foamFree > 0 do
		local foam = table.remove(foamFree) :: Foam
		local at = table.find(foams, foam)
		if at then
			foams[at] = foams[#foams]
			foams[#foams] = nil
		end
		foam.part:Destroy()
		foam.mesh:Destroy()
		freed += 1
	end
	if freed > 0 then
		pool.foamFull = false
		stats.freed += freed
	end
	return freed
end

-- Makes the tiles the quality level asks for and the pool hasn't, POOL_GROW a frame, in a thread of its own
-- (OceanTiles.step starts it). Until it's done the sea keeps the reach it had.
local function grow()
	local burst: number = config.POOL_GROW or 4
	while true do
		local made = 0
		if #tiles < pool.want and not pool.full then
			local fine, result = pcall(makeTiles, math.min(burst, pool.want - #tiles))
			if fine then
				made += result
			else
				-- The mesh APIs said no outright (a blank template with no room for it, say): what there is is the pool.
				pool.full = true
				warn("OceanTiles: the pool stopped growing: " .. tostring(result))
			end
		end
		if foamAble and made < burst and #foams < pool.foamWant and not pool.foamFull then
			local fine, result = pcall(makeFoams, math.min(burst - made, pool.foamWant - #foams))
			if fine then
				made += result
			else
				pool.foamFull = true
				warn("OceanTiles: the foam layer's pool stopped growing: " .. tostring(result))
			end
		end
		if made == 0 then
			break
		end
		task.wait()
	end
	pool.growing = false
end

-- Takes everything the sea has made away again: for a start that failed part way.
local function discard()
	for _, tile in tiles do
		tile.part:Destroy()
		tile.mesh:Destroy()
	end
	for _, foam in foams do
		foam.part:Destroy()
		foam.mesh:Destroy()
	end
	table.clear(tiles)
	table.clear(free)
	table.clear(leaving)
	table.clear(byKey)
	table.clear(foams)
	table.clear(foamFree)
	table.clear(marks)
	table.clear(markSet.trails)
	markHeld = 0
	markSet.wides = 0
	if folder then
		folder:Destroy()
	end
end

-- The quality level's numbers (OceanTiles.setQuality): the script budget, how often each level has its turn, the
-- reach and foam layer it asks for, and its pool. Fewer tiles than before start the wait that ends in the spare
-- ones going (POOL_SPARE_SECONDS).
local function applyQuality()
	local index = pool.quality
	pool.budget = config.BUDGET_MS[index]
	local gapBy: { number }? = config.LEVEL_GAP_BY_QUALITY
	local gap = if gapBy then math.max(1, gapBy[index] // 1) else 1
	gaps[1] = 1
	for level = 1, levels - 1 do
		gaps[level + 1] = gap * 2 ^ (level - 1)
	end
	local reachBy: { number }? = config.LEVEL_REACH_BY_QUALITY
	local reach: number = if reachBy then reachBy[index] else config.LEVEL_REACH
	pool.reach = reach * QUADS * cell
	local layerBy: { number }? = config.FOAM_LEVELS
	pool.foamLevels = if layerBy then layerBy[index] else 2
	local most: number = config.POOL
	local poolBy: { number }? = config.POOL_BY_QUALITY
	local want = if poolBy then math.min(most, poolBy[index]) else most
	local foamMost: number = config.FOAM_POOL
	local foamBy: { number }? = config.FOAM_POOL_BY_QUALITY
	local foamWant = if not foamAble then 0 elseif foamBy then math.min(foamMost, foamBy[index]) else foamMost
	if want < pool.want or foamWant < pool.foamWant then
		pool.lowerSince = os.clock()
	end
	pool.want = want
	pool.foamWant = foamWant
	local marksBy: { number }? = config.MARK_PATCHES_BY_QUALITY
	markMost = if foamAble and marksBy then marksBy[index] else 0
	local wideBy: { boolean }? = config.MARK_WIDE_BY_QUALITY
	markSet.wideAble = if wideBy then wideBy[index] == true else false
	local heaveBy: { boolean }? = config.HEAVE_BY_QUALITY
	heave.able = if heaveBy then heaveBy[index] == true else false
end

local function releaseFoam(tile: Tile)
	local foam = tile.foam
	if foam then
		tile.foam = nil
		foam.part.CFrame = PARKED
		if not foam.hidden then
			foam.hidden = true
			foam.part.LocalTransparencyModifier = 1
		end
		foamFree[#foamFree + 1] = foam
	end
end

-- Stops warming a set up and takes its parts away. `done` says the set has been through it.
local function warmEnd(done: boolean)
	if warm.set and done then
		warm.done[warm.set] = true
	end
	warm.set = nil
	for _, part in warm.parts do
		part:Destroy()
	end
	table.clear(warm.parts)
	table.clear(warm.offsets)
	table.clear(warm.frames)
end

-- Starts warming a set of ripple frames up: one small, nearly clear part for each frame, wearing it, so the engine
-- has every frame to draw from now on and makes them all ready one after another, while the sea plays only the
-- frames that have had their time (warmStep). On a phone (2026-11-12) the sea went on playing all 32 from the
-- start: each was asked for only in the sixteenth of a second it was shown, and for about 20 s a third of every
-- cycle was drawn with no ripples.
local function warmBegin(names: { string })
	warmEnd(false)
	warm.set = names
	warm.from = os.clock()
	local size: number = config.RIPPLE_WARM_SIZE
	local columns = math.ceil(math.sqrt(#names))
	for index, name in names do
		local part = Instance.new("Part")
		part.Name = "RippleWarm"
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Size = Vector3.new(size, size, 0.05)
		part.Material = ripples.material
		part.MaterialVariant = name
		part.Color = config.FOAM_COLOUR
		part.Transparency = config.RIPPLE_WARM_TRANSPARENCY
		part.CFrame = PARKED
		part.Parent = folder
		warm.parts[index] = part
		local column, row = (index - 1) % columns, (index - 1) // columns
		warm.offsets[index] =
			CFrame.new((column - (columns - 1) / 2) * size * 1.2, (row - (columns - 1) / 2) * size * 1.2, 0)
	end
end

-- Holds the warming parts in the camera's view, up and to the left, and returns how many of the set's frames have
-- had their time: one more every RIPPLE_WARM_STEP. With the last, the warming is over.
local function warmStep(camera: Camera): number
	local names = warm.set :: { string }
	local ready = 1 + (os.clock() - warm.from) // config.RIPPLE_WARM_STEP
	if ready >= #names then
		warmEnd(true)
		return #names
	end
	local depth: number = config.RIPPLE_WARM_DEPTH
	local up = math.tan(math.rad(camera.FieldOfView) / 2) * depth
	local view = camera.ViewportSize
	local across = up * (if view.Y > 0 then view.X / view.Y else 1.6)
	local centre = camera.CFrame * CFrame.new(-across * 0.5, up * 0.6, -depth)
	for index, offset in warm.offsets do
		warm.frames[index] = centre * offset
	end
	Workspace:BulkMoveTo(warm.parts, warm.frames, Enum.BulkMoveMode.FireCFrameChanged)
	return ready
end

-- Picks the tiles: a node is used whole when all of it is far enough for its level, and split into four otherwise.
-- Far enough is judged from where the camera was at the last turn of the level below, the one whose reach it is, as
-- that level's vertices judge their own sliding (write): so every point of a tile left whole is past that reach by
-- the same measure, and a finer tile's vertex there has slid all the way. How far the sea is drawn at all goes by
-- the camera now (`camX`, `camZ`, `height2`).
local function choose(level: number, ix: number, iz: number, camX: number, camZ: number, height2: number)
	local size = tileStuds[level + 1]
	local x0 = ix * size
	local z0 = iz * size
	local dx = math.max(x0 - camX, 0, camX - x0 - size)
	local dz = math.max(z0 - camZ, 0, camZ - z0 - size)
	if dx * dx + dz * dz + height2 > drawNow * drawNow then
		return
	end
	if level > 0 then
		local finer = reach0 * power[level]
		local fromX, fromZ = turnX[level], turnZ[level]
		local nearX = math.max(x0 - fromX, 0, fromX - x0 - size)
		local nearZ = math.max(z0 - fromZ, 0, fromZ - z0 - size)
		if nearX * nearX + nearZ * nearZ + turnH2[level] < finer * finer then
			for j = 0, 1 do
				for i = 0, 1 do
					choose(level - 1, ix * 2 + i, iz * 2 + j, camX, camZ, height2)
				end
			end
			return
		end
	end
	wantCount += 1
	wantLevel[wantCount] = level
	wantX[wantCount] = ix
	wantZ[wantCount] = iz
end

-- The camera's view, for `sees`: its four sides as inward normals through the camera, a little wider than the
-- screen (OceanConfig VIEW_MARGIN), each kept as what it makes of a point's x and z from the camera, of sea level
-- and the waves' height (viewUp), and of a stud of a square's half width.
local function setView(camera: Camera)
	local cameraFrame = camera.CFrame
	local look = cameraFrame.LookVector
	local right = cameraFrame.RightVector
	local up = cameraFrame.UpVector
	local viewport = camera.ViewportSize
	local tanUp = math.tan(math.rad(camera.FieldOfView) / 2) * (config.VIEW_MARGIN or 1.15)
	local tanSide = tanUp * viewport.X / math.max(viewport.Y, 1)
	local down = seaY - cameraFrame.Y
	for side = 1, 4 do
		local normal = if side == 1
			then right + look * tanSide
			elseif side == 2 then look * tanSide - right
			elseif side == 3 then up + look * tanUp
			else look * tanUp - up
		local nx, ny, nz = normal.X, normal.Y, normal.Z
		viewNx[side] = nx
		viewNz[side] = nz
		viewBase[side] = ny * down + viewUp * math.abs(ny)
		viewSpread[side] = math.abs(nx) + math.abs(nz)
	end
end

-- Whether any of a square of the sea could be on screen: its middle (dx, dz) from the camera, across, and `reach`
-- its half width and how far a vertex can stand from where it rests. It never says no to one that is.
local function sees(dx: number, dz: number, reach: number): boolean
	for side = 1, 4 do
		if viewNx[side] * dx + viewNz[side] * dz + viewBase[side] + reach * viewSpread[side] < 0 then
			return false
		end
	end
	return true
end

-- Brings the field's `now` for `level` and every level out to its level's last turn: what a tile of `level` reads,
-- its own level's and, where its vertices slide, coarser ones'.
local function ensure(level: number)
	local last = #tableTime
	for mip = math.min(level + 1, last), last do
		local at = turnTime[mip]
		if tableTime[mip] ~= at then
			OceanField.blend(field, at, mip - 1, mip - 1)
			tableTime[mip] = at
			stats.blended += mipSize[mip] * mipSize[mip]
		end
	end
end

-- (Marks, further down, says what a mark is: the tiles' own writer needs this for the wide ones.)
-- How much of a mark's foam shows over a point of the water at rest, 0 to 1, by what stepMarks worked out for it:
-- foam inside a ragged outline that is its own, a bright edge while it spreads, thinning from its thin places.
local function markShown(mark: Mark, restX: number, restZ: number): number
	local dx, dz = restX - mark.x, restZ - mark.z
	local r = math.sqrt(dx * dx + dz * dz)
	local reach = mark.reachNow
	if r >= reach * 1.45 then
		return 0
	end
	local seed = mark.seed
	local q = r / (reach * (1 + 0.32 * valueNoise(restX * mark.lobe + seed, restZ * mark.lobe - seed)))
	if q >= 1.12 then
		return 0
	end
	local fine = valueNoise(restX * mark.grain - seed, restZ * mark.grain + seed)
	local inside = (1.12 - q) * (1 / 0.3)
	inside = if inside >= 1 then 1 else inside * inside * (3 - 2 * inside)
	local edge = 1 - math.abs(q - 0.86) * (1 / 0.26)
	local cover = inside * mark.bodyNow * (0.8 + 0.3 * fine)
	if edge > 0 and edge * mark.frontNow * inside > cover then
		cover = edge * mark.frontNow * inside
	end
	local shown = (cover - mark.thinNow - 0.15 * (1 - fine) * mark.uNow) * (1 / 0.35)
	if shown <= 0 then
		return 0
	end
	return (if shown >= 1 then 1 else shown * shown * (3 - 2 * shown)) * mark.mostNow
end

-- Gives one tile's vertices the sea's shape as of its level's turn, and its colour. Where each vertex stands goes by
-- the turns alone (the field's time and the camera's place at each level's, see the top of the file), so it's the
-- same whenever the tile is written between two turns; `camX`, `camZ` and `height2` (the camera's height over the
-- sea, squared) are the camera now, for what only colours it: the light through the waves, how see-through it is,
-- and the foam layer's reach.
local function write(tile: Tile, camX: number, camZ: number, height2: number)
	local level = tile.level
	ensure(level)
	local levelX, levelZ, levelH2 = turnX[level + 1], turnZ[level + 1], turnH2[level + 1]
	local step = power[level + 1]
	local size = tileStuds[level + 1]
	local centreX = tile.cx
	local centreZ = tile.cz
	-- The tile's corner in finest cells.
	local cornerX = tile.ix * QUADS * step
	local cornerZ = tile.iz * QUADS * step
	local top = levels - 1
	local now = field.now
	local ownSize = mipSize[level + 1]
	local own = now[math.min(level + 1, #now)]
	-- Inside this distance a vertex of this level is all its own level's.
	local ownEnd = reach0 * step * (1 - band)
	local ownEnd2 = if level < top then ownEnd * ownEnd else math.huge
	local shades = tile.shades
	local changed = false
	local clears = tile.clears
	local clearChanged = false
	-- The camera's height over the sea, for how steeply down it sees each vertex.
	local viewAbove = math.sqrt(height2)
	local originX = tile.ix * size
	local originZ = tile.iz * size
	-- Whether any vertex of the tile can have slid: its far corner is past where this level starts to.
	local slideX = math.max(math.abs(originX - levelX), math.abs(originX + size - levelX))
	local slideZ = math.max(math.abs(originZ - levelZ), math.abs(originZ + size - levelZ))
	local sliding = level < top and slideX * slideX + slideZ * slideZ + levelH2 > ownEnd2
	local farX = math.max(math.abs(originX - camX), math.abs(originX + size - camX))
	local farZ = math.max(math.abs(originZ - camZ), math.abs(originZ + size - camZ))
	-- How see-through this tile can be: as the camera's height leaves for all of it, none of it past the map's edge
	-- or clearFar across from the camera, and vertex by vertex where it reaches into either fade.
	local tileClear = clearHigh
	local edgeFading = false
	local farFading = false
	-- Whether any of it is in the far end's fade, where it melts into what's behind it.
	local endFrom = drawNow * (1 - endFade)
	local ending = clearOn and endFade > 0 and farX * farX + farZ * farZ + height2 > endFrom * endFrom
	local endSpan = if endFade > 0 then 1 / (drawNow * endFade) else 0
	if clearOn and tileClear > 0 then
		local endX, endZ = originX + size, originZ + size
		if clearArea then
			if endX <= clearX0 or originX >= clearX1 or endZ <= clearZ0 or originZ >= clearZ1 then
				tileClear = 0
			elseif
				originX < clearX0 + clearEdge
				or endX > clearX1 - clearEdge
				or originZ < clearZ0 + clearEdge
				or endZ > clearZ1 - clearEdge
			then
				edgeFading = true
			end
		end
		local nearX = math.max(originX - camX, 0, camX - endX)
		local nearZ = math.max(originZ - camZ, 0, camZ - endZ)
		if nearX * nearX + nearZ * nearZ >= clearFar * clearFar then
			tileClear = 0
		elseif farX * farX + farZ * farZ > clearNear * clearNear then
			farFading = true
		end
	end
	-- The foam layer lies over the nearest levels, for a camera over the sea: from under it the water hides the
	-- layer, so it isn't made there, and the vertices' own foam is whole.
	local foamy = ride and foamAble and level < foamLevels and layerSide > 0 and #foams > 0
	-- Wide marks (see Marks) are the tiles' own to draw: the two at the most that reach this tile.
	local wideA: Mark? = nil
	local wideB: Mark? = nil
	if markSet.wides > 0 then
		for _, mark in marks do
			if mark.wide and mark.mostNow > 0 then
				local out = mark.radius * 1.5
				if
					originX < mark.x + out
					and originX + size > mark.x - out
					and originZ < mark.z + out
					and originZ + size > mark.z - out
				then
					if wideA == nil then
						wideA = mark
					else
						wideB = mark
						break
					end
				end
			end
		end
	end
	-- A splash's heave (see Heave, at the top): on a tile of the first level that any of it reaches.
	local heaving = heave.now
		and level == 0
		and originX < heave.x1
		and originX + size > heave.x0
		and originZ < heave.z1
		and originZ + size > heave.z0
	local heaveAt = heave.sample
	local heaveGain = heave.gain
	local heaves = tile.heave
	if heaving and heaves == nil then
		heaves = table.create(POINTS, 0)
		tile.heave = heaves
	end
	tile.heaved = heaving
	if heaving then
		stats.heaved += 1
	end
	local heaveTime = turnTime[1]
	local lift = foamLift * step
	local fadeFrom = foamRange * 0.67
	local anyFoam = false
	-- Still water near land: only a tile with a shore near it pays for asking at every vertex.
	local calmAt = calm
	local still = tile.still
	local n = 0
	for j = 0, QUADS do
		local cellZ = cornerZ + j * step
		local dz = cellZ * cell - camZ
		local dz2 = dz * dz + height2
		local ownZ = cellZ * cell - levelZ
		local ownZ2 = ownZ * ownZ + levelH2
		for i = 0, QUADS do
			n += 1
			local cellX = cornerX + i * step
			-- which way and how far off it is, and how high the camera is over the sea, for its light, the foam
			-- layer's fade and how see-through it is
			local dx, vz, vh = cellX * cell - camX, dz, viewHeight
			local distance2 = dx * dx + dz2
			local ownX = cellX * cell - levelX
			local own2 = ownX * ownX + ownZ2
			local height: number, shiftX: number, shiftZ: number, foam: number
			-- its level of detail: its tile's, or the level it has slid to and part of the next
			local lod = level
			-- how much of the first level's heave it has: all of it, or what sliding off that level leaves
			local heaveShare = 1
			local slopeX: number, slopeZ: number
			local restX: number, restZ: number
			if own2 <= ownEnd2 then
				local slot = ((cellZ // step) % ownSize * ownSize + (cellX // step) % ownSize) * FIELDS
				height = own[slot + 1]
				shiftX = own[slot + 2]
				shiftZ = own[slot + 3]
				foam = own[slot + 4]
				slopeX = own[slot + 5]
				slopeZ = own[slot + 6]
				restX = cellX * cell
				restZ = cellZ * cell
			else
				-- Climb to the level this vertex has reached, sliding onto that level's grid point each time, and
				-- judge from where it lands, by that level's camera: a coarser tile's vertex at that point judges
				-- from there too, and adds its squares up in the same order (as own2 does), so the two get the
				-- same distance to the last bit.
				local at = level
				local pointX, pointZ = cellX, cellZ
				local span = step
				local blend = 0
				local d = math.sqrt(own2)
				while true do
					local finished = reach0 * span
					if d < finished or at >= top then
						local starts = finished * (1 - band)
						if d > starts and at < top then
							blend = (d - starts) / (finished - starts)
							blend = blend * blend * (3 - 2 * blend)
						end
						break
					end
					at += 1
					span *= 2
					pointX = (cellX // span) * span
					pointZ = (cellZ // span) * span
					local px = pointX * cell - turnX[at + 1]
					local pz = pointZ * cell - turnZ[at + 1]
					d = math.sqrt(px * px + (pz * pz + turnH2[at + 1]))
				end
				local sizeA = mipSize[at + 1]
				local levelA = now[math.min(at + 1, #now)]
				local slot = ((pointZ // span) % sizeA * sizeA + (pointX // span) % sizeA) * FIELDS
				height = levelA[slot + 1]
				shiftX = levelA[slot + 2]
				shiftZ = levelA[slot + 3]
				foam = levelA[slot + 4]
				slopeX = levelA[slot + 5]
				slopeZ = levelA[slot + 6]
				restX = pointX * cell
				restZ = pointZ * cell
				lod = at + blend
				heaveShare = if at == 0 then 1 - blend else 0
				if blend > 0 then
					local wide = span * 2
					local nextX = (cellX // wide) * wide
					local nextZ = (cellZ // wide) * wide
					local sizeB = mipSize[at + 2]
					local levelB = now[math.min(at + 2, #now)]
					local other = ((nextZ // wide) % sizeB * sizeB + (nextX // wide) % sizeB) * FIELDS
					height += (levelB[other + 1] - height) * blend
					shiftX += (levelB[other + 2] - shiftX) * blend
					shiftZ += (levelB[other + 3] - shiftZ) * blend
					foam += (levelB[other + 4] - foam) * blend
					slopeX += (levelB[other + 5] - slopeX) * blend
					slopeZ += (levelB[other + 6] - slopeZ) * blend
					restX += (nextX - pointX) * cell * blend
					restZ += (nextZ - pointZ) * cell * blend
				end
				-- A vertex that has slid is judged from where it has slid to, by the camera of the level it has
				-- reached, as the coarser tile's vertex it slid onto is. By its own cell, up to a cell and more
				-- away, and this frame's camera, the two took colours a step apart from one place wherever a colour
				-- goes by distance (the foam layer's fade, the edge of the see-through water): a tile's triangles
				-- and its neighbour's then disagreed along their edges (the spec, 2026-11-24).
				dx, vz, vh = restX - turnX[at + 1], restZ - turnZ[at + 1], turnH[at + 1]
				distance2 = dx * dx + (vz * vz + turnH2[at + 1])
			end
			if still then
				local keep = (calmAt :: (number, number) -> number)(restX, restZ)
				height *= keep
				shiftX *= keep
				shiftZ *= keep
				slopeX *= keep
				slopeZ *= keep
				foam *= keep
			end
			if heaving then
				local raised = 0
				if heaveShare > 0 and heaveAt then
					-- by its own grid point and the first level's turn, as every tile that shares it reckons
					local rise, riseX, riseZ = heaveAt(cellX * cell, cellZ * cell, heaveTime)
					local share = heaveShare * heaveGain
					raised = rise * share
					height += raised
					-- (a slope here is the normal's lean: minus the rise)
					slopeX -= riseX * share
					slopeZ -= riseZ * share
				end
				(heaves :: { number })[n] = raised
			end
			local localX = restX + shiftX - centreX
			local localZ = restZ + shiftZ - centreZ
			positions[n] = Vector3.new(localX, height, localZ)
			restXs[n] = restX
			restZs[n] = restZ
			-- Patches that don't repeat, the same for every tile that shares the point: noise at two scales.
			local patch = macroMix * valueNoise(restX * macroA, restZ * macroA)
				+ (1 - macroMix) * valueNoise(restX * macroB + 31.7, restZ * macroB + 17.3)
			-- How much of its waves' own detail it keeps: less the coarser it's drawn, and more or less by patch.
			local detail = 1
			if lod > detailFrom then
				local u = (lod - detailFrom) / detailSpan
				u = if u >= 1 then 1 else u * u * (3 - 2 * u)
				detail = 1 - (1 - detailLeast) * u
			end
			detail *= 1 + macroDetail * patch
			slopeX *= detail
			slopeZ *= detail
			local unit = 1 / math.sqrt(slopeX * slopeX + 1 + slopeZ * slopeZ)
			normals[n] = Vector3.new(slopeX * unit, unit, slopeZ * unit)
			if measuring and level >= 2 then
				local last = tile.slopes
				if last and tile.written > 0 then
					stats.farTurn += math.abs(slopeX - last[2 * n - 1]) + math.abs(slopeZ - last[2 * n])
				elseif not last then
					last = table.create(2 * POINTS, 0)
					tile.slopes = last
				end
				local kept = last :: { number }
				kept[2 * n - 1], kept[2 * n] = slopeX, slopeZ
			end
			foam *= (1 + patchFoam * patch) * detail
			if wideA then
				-- a wide mark's foam is foam here like the waves' own
				local marked = markShown(wideA, restX, restZ)
				if wideB then
					local other = markShown(wideB, restX, restZ)
					if other > marked then
						marked = other
					end
				end
				if marked > foam then
					foam = marked
				end
			end
			local tall = 0.5 + height / heightRange * 0.5 * detail
			if ride then
				-- Light through the wave: more where the chop has pushed the water sideways, on a wave's upper
				-- flanks, and more again seen along the sun's light.
				local distance = math.sqrt(distance2)
				local push = (shiftX * shiftX + shiftZ * shiftZ) * sunReach2
				if detail < 1 and pushMean >= 0 then
					-- far off, towards the sea's average rather than to none
					push = pushMean + ((if push > 1 then 1 else push) - pushMean) * detail
				end
				local toward = if distance > 1 then (dx * sunX - vh * sunY + vz * sunZ) / distance else 0
				local light = (if push > 1 then 1 else push)
					* (sunBase + (if toward > 0 then sunToward * toward * toward else 0))
				tall = tall * sunHeight + (if light > 1 then 1 else light) * sunShift
				if toward < 0 then
					-- With the sun behind the camera the faces it sees are the lit ones, pale enough already.
					tall += toward * sunAway
				end
				if foamy then
					-- Near the camera the foam is the layer's: the lace, faded in where the surface is squeezed and
					-- over the hump of a tall crest, and out again towards the layer's edge, where the vertex's own
					-- colour takes over.
					local near = if distance <= fadeFrom
						then 1
						elseif distance >= foamRange then 0
						else (foamRange - distance) / (foamRange - fadeFrom)
					local crest = (height - crestFrom) / crestSpan
					crest = if crest <= 0 then 0 elseif crest >= 1 then 1 else crest * crest * (3 - 2 * crest)
					crest *= crestStrength * (1 + patchFoam * patch)
					local cover = (if foam > crest then foam else crest) * near
					local alpha = (cover - foamEdge) * foamSteep
					alpha = if alpha <= 0
						then 0
						elseif alpha >= 1 then foamMost
						else alpha * alpha * (3 - 2 * alpha) * foamMost
					alpha *= layerNow
					alphas[n] = alpha
					if alpha > 0.02 then
						anyFoam = true
					end
					lifted[n] = Vector3.new(localX, height + lift - sortLift, localZ)
					foam *= 1 - near * foamOverNow
				end
			end
			tall = tall * (heightSteps - 1) + patchShift * patch + 0.5
			tall = if tall < 0 then 0 elseif tall > heightSteps - 1 then heightSteps - 1 else tall // 1
			local white = foam * (FOAM_STEPS - 1) + 0.5
			white = if white > FOAM_STEPS - 1 then FOAM_STEPS - 1 elseif white < 0 then 0 else white // 1
			local picked = tall * FOAM_STEPS + white + 1
			local was = shades[n]
			if level >= 2 and was > 0 and tile.written > 0 then
				local wasTall = (was - 1) // FOAM_STEPS
				stats.farJump += math.abs(tall - wasTall) + math.abs(white - (was - 1 - wasTall * FOAM_STEPS))
				stats.farVertices += 1
			end
			if was ~= picked then
				shades[n] = picked
				changed = true
			end
			colours[n] = palette[picked]
			if clearOn then
				-- As see-through as the settings say seen from straight above, nearly opaque at a glance, and not where
				-- there's nothing under it to see.
				local clearness = 0
				if tileClear > 0 then
					local away = math.sqrt(distance2)
					local miss = if away > 0.001
						then 1 - (if vh == viewHeight then viewAbove else math.abs(vh)) / away
						else 0
					clearness = (1 - miss ^ fresnelPower) * tileClear
					if edgeFading then
						local x, z = restX, restZ
						local inside = math.min(x - clearX0, clearX1 - x, z - clearZ0, clearZ1 - z)
						clearness *= if inside <= 0 then 0 elseif inside >= clearEdge then 1 else inside / clearEdge
					end
					if farFading then
						local across = math.sqrt(dx * dx + vz * vz)
						clearness *= if across <= clearNear
							then 1
							elseif across >= clearFar then 0
							else (clearFar - across) / (clearFar - clearNear)
					end
				end
				local k = (clearness * (clearSteps - 1) + 0.5) // 1
				local clearStep = k * FOAM_STEPS + white + 1
				local alpha = clearPalette[clearStep]
				if ending then
					-- Near where the sea ends, it fades out by steps of its own.
					local left = (drawNow - math.sqrt(distance2)) * endSpan
					local keep = if left >= 1
						then clearSteps - 1
						elseif left <= 0 then 0
						else (left * (clearSteps - 1) + 0.5) // 1
					clearStep += (clearSteps - 1 - keep) * clearSteps * FOAM_STEPS
					alpha *= keep / (clearSteps - 1)
				end
				if clears[n] ~= clearStep then
					clears[n] = clearStep
					clearChanged = true
				end
				clearAlphas[n] = alpha
			end
		end
	end
	local mesh = tile.mesh
	mesh:BatchSetValues(tileIds.vertex, positions)
	mesh:BatchSetValues(tileIds.normal, normals)
	if changed then
		mesh:BatchSetValues(tileIds.colour, colours)
	end
	if clearOn and (clearChanged or changed) then
		mesh:BatchSetValues(tileIds.colour, clearAlphas)
	end
	if not ride then
		return
	end
	local fresh = false
	local over: Foam? = tile.foam
	if foamy and anyFoam and tile.inView then
		if over == nil then
			local taken: Foam? = table.remove(foamFree)
			if taken then
				tile.foam = taken
				taken.part.CFrame = CFrame.new(centreX, seaY + sortLift, centreZ)
				fresh = true
				over = taken
			end
		end
	elseif over then
		releaseFoam(tile)
		over = nil
	end
	if over == nil or not (foamy and anyFoam) then
		return
	end
	local layer: Foam = over
	-- Seen or not as its tile is: one just placed waits for the view pass, as its tile does.
	if layer.hidden ~= tile.hidden then
		layer.hidden = tile.hidden
		layer.part.LocalTransparencyModifier = if tile.hidden then 1 else 0
	end
	local layerMesh = layer.mesh
	layerMesh:BatchSetValues(foamIds.vertex, lifted)
	layerMesh:BatchSetValues(foamIds.colour, alphas)
	layerMesh:BatchSetValues(foamIds.normal, normals)
	-- UVs: where each vertex rests, from the tile's corner. A tile with nothing slid uses its level's own list; one
	-- with vertices sliding works them out, and again once the level's camera has travelled FOAM_UV_TRAVEL since
	-- (doubling a level, as the tiles' distance does) or the levels' reach has changed. A vertex slides half a stud
	-- at the most for each stud the camera travels, so until then its lace is off by a stud at the most (doubling
	-- a level), further away than the level's own reach begins to end: each list is 81 Vector2, a heap object apiece.
	local travel = uvTravel * step
	local levelH = turnH[level + 1]
	local movedX, movedY, movedZ = levelX - tile.uvX, levelH - tile.uvY, levelZ - tile.uvZ
	if
		fresh
		or tile.uvSlid ~= sliding
		or (
			sliding
			and (tile.uvReach ~= reach0 or movedX * movedX + movedY * movedY + movedZ * movedZ > travel * travel)
		)
	then
		local list = levelUvs[level + 1]
		if sliding then
			for index = 1, POINTS do
				uvs[index] = Vector2.new((restXs[index] - originX) * uvScale, (originZ - restZs[index]) * uvScale)
			end
			list = uvs
		end
		layerMesh:BatchSetValues(foamIds.uv, list)
		tile.uvSlid = sliding
		tile.uvX, tile.uvY, tile.uvZ = levelX, levelH, levelZ
		tile.uvReach = reach0
		stats.uvWrites += 1
	end
end

-- Shows a tile's part and its foam layer's, or puts both out of sight, by their LocalTransparencyModifier: a part
-- at 1 costs no draw call.
local function setHidden(tile: Tile, hidden: boolean)
	if tile.hidden ~= hidden then
		tile.hidden = hidden
		tile.part.LocalTransparencyModifier = if hidden then 1 else 0
	end
	local foam = tile.foam
	if foam and foam.hidden ~= hidden then
		foam.hidden = hidden
		foam.part.LocalTransparencyModifier = if hidden then 1 else 0
	end
end

-- Marks ---------------------------------------------------------------------------------------------------------
-- Foam something left on the water, a splash's: drawn as the foam layer is, on tiles of the layer's own pool, so it
-- is the same lace on the same UVs, lit as the layer is, and bends with the water (the user, 2026-11-24, of the
-- flat particles it replaces: they "dont seem to be painted on/a convincing part of the water surface the same way
-- the white texture of the crest of waves are"). A mark is finer than the sea's own vertices can show, so each
-- water tile it lies over lends it a patch: a foam tile whose 81 vertices rest evenly over the mark's part of that
-- tile's square, each standing where the tile's own triangle stands there (its corners' height and shift, weighed
-- by where the vertex rests in the triangle), a little over it. So a patch lies in the water's own faces, and no
-- wave passes through it. A patch sits on its water tile's own middle, higher than the layer's (MARK_SORT_LIFT),
-- so it's drawn after both whichever way the camera looks: see-through things are drawn in the order of their
-- centres' depth along the view.
--
-- Only where the water is the first level's own, none of its vertices slid: nearer the camera than where that
-- level starts to slide, fading out before it (MARK_FADE). Further off, on a device with no patches for it
-- (MARK_PATCHES_BY_QUALITY) or with the camera under the sea, OceanTiles.mark says no, and whoever asked lays its
-- foam some other way.
--
-- A wide mark, MARK_WIDE studs in radius or more (a big shark's splash), needs no patches: it is as coarse as the
-- sea's own vertices can show, so the tiles draw it themselves (write): what of it shows at a vertex is foam there,
-- with the waves' own, which whitens the vertex and shows the lace layer over it, at any distance and on as many
-- tiles as it covers. Patches couldn't: one that size lies over more tiles than a mark may hold, and was refused,
-- which left a big shark's splash the flat foam the marks were made to replace (Studio, 2026-11-24).

-- Where the first level's water stands over a point at rest on the tile whose corner is (originX, originZ): the
-- height, the sideways shift and the normal's lean of the tile's own triangle there. From where the point rests it
-- finds the tile's quad, which way that quad's diagonal runs (buildTemplate) and its share of each corner of the
-- triangle it is in, and takes the corners' values from the first level of the field as its last turn left it
-- (ensure(0) first), each with its share of still water near land and of a splash's heave, as the tile's own
-- vertices have them. A triangle is flat, so what stands there is in the water's own face.
local function faceAt(
	restX: number,
	restZ: number,
	originX: number,
	originZ: number,
	tileHeave: { number }?,
	still: boolean
): (number, number, number, number, number)
	local own = field.now[1]
	local grid = mipSize[1]
	-- (a point on the tile's far edge is its last quad's)
	local cx = math.clamp((restX - originX) // cell, 0, QUADS - 1)
	local cz = math.clamp((restZ - originZ) // cell, 0, QUADS - 1)
	local fx = (restX - originX) / cell - cx
	local fz = (restZ - originZ) / cell - cz
	local forward
	if cx % 2 == 1 and cz % 2 == 1 then
		forward = ((cx - 1) / 2 + (cz - 1) / 2) % 2 == 0
	else
		forward = (cx + cz) % 2 == 0
	end
	-- its corners a (near, left), b (right), c (far) and d
	local wa, wb, wc, wd
	if forward then
		if fz >= fx then
			wa, wb, wc, wd = 1 - fz, 0, fz - fx, fx
		else
			wa, wb, wc, wd = 1 - fx, fx - fz, 0, fz
		end
	elseif fx + fz <= 1 then
		wa, wb, wc, wd = 1 - fx - fz, fx, fz, 0
	else
		wa, wb, wc, wd = 0, 1 - fz, 1 - fx, fx + fz - 1
	end
	local raised = 0
	if tileHeave then
		local na = cz * SIDE + cx + 1
		raised = tileHeave[na] * wa + tileHeave[na + 1] * wb + tileHeave[na + SIDE] * wc + tileHeave[na + SIDE + 1] * wd
	end
	local gx, gz = originX / cell + cx, originZ / cell + cz
	if still and calm then
		local ax, az = gx * cell, gz * cell
		wa *= calm(ax, az)
		wb *= calm(ax + cell, az)
		wc *= calm(ax, az + cell)
		wd *= calm(ax + cell, az + cell)
	end
	local row0 = (gz % grid) * grid
	local row1 = ((gz + 1) % grid) * grid
	local column0 = gx % grid
	local column1 = (gx + 1) % grid
	local a = (row0 + column0) * FIELDS
	local b = (row0 + column1) * FIELDS
	local c = (row1 + column0) * FIELDS
	local d = (row1 + column1) * FIELDS
	return own[a + 1] * wa + own[b + 1] * wb + own[c + 1] * wc + own[d + 1] * wd + raised,
		own[a + 2] * wa + own[b + 2] * wb + own[c + 2] * wc + own[d + 2] * wd,
		own[a + 3] * wa + own[b + 3] * wb + own[c + 3] * wc + own[d + 3] * wd,
		own[a + 5] * wa + own[b + 5] * wb + own[c + 5] * wc + own[d + 5] * wd,
		own[a + 6] * wa + own[b + 6] * wb + own[c + 6] * wc + own[d + 6] * wd
end

-- Gives a mark's patches back to the foam layer's pool, out of sight.
local function releaseMark(mark: Mark)
	for _, patch in mark.patches do
		local foam = patch.foam
		foam.part.CFrame = PARKED
		if not foam.hidden then
			foam.hidden = true
			foam.part.LocalTransparencyModifier = 1
		end
		-- the layer's again
		foam.part.Color = config.FOAM_LAYER_COLOUR
		foamFree[#foamFree + 1] = foam
		markHeld -= 1
	end
	table.clear(mark.patches)
end

local function clearMarks()
	for _, mark in marks do
		releaseMark(mark)
	end
	table.clear(marks)
	markSet.wides = 0
end

-- Lays a mark's patches: one for each first-level tile its square reaches onto. Nothing, and false, where it
-- would take more tiles than a mark may (MARK_TILES) or more foam tiles than marks may hold or the pool has.
local function layMark(mark: Mark): boolean
	local reach = mark.radius * markSet.margin
	local size = tileStuds[1]
	local ix0, ix1 = (mark.x - reach) // size, (mark.x + reach) // size
	local iz0, iz1 = (mark.z - reach) // size, (mark.z + reach) // size
	local need = (ix1 - ix0 + 1) * (iz1 - iz0 + 1)
	if need > markSet.tiles or markHeld + need > markMost or #foamFree < need then
		return false
	end
	local calmAt = calm
	for iz = iz0, iz1 do
		for ix = ix0, ix1 do
			local originX, originZ = ix * size, iz * size
			local x0 = math.max(mark.x - reach, originX)
			local x1 = math.min(mark.x + reach, originX + size)
			local z0 = math.max(mark.z - reach, originZ)
			local z1 = math.min(mark.z + reach, originZ + size)
			if x1 - x0 < 0.5 or z1 - z0 < 0.5 then
				continue
			end
			local foam = table.remove(foamFree) :: Foam
			markHeld += 1
			foam.part.CFrame = CFrame.new(originX + size / 2, seaY + markSet.sortLift, originZ + size / 2)
			-- Each vertex's UV is where it rests, from its water tile's corner, as the layer's are: the lace runs on
			-- from the crests' own.
			for j = 0, QUADS do
				local restZ = z0 + (z1 - z0) * j / QUADS
				for i = 0, QUADS do
					local restX = x0 + (x1 - x0) * i / QUADS
					uvs[j * SIDE + i + 1] = Vector2.new((restX - originX) * uvScale, (originZ - restZ) * uvScale)
				end
			end
			foam.mesh:BatchSetValues(foamIds.uv, uvs)
			-- Still water near land, as the water tile finds it (OceanTiles.step): at 25 points across the tile.
			local still = false
			if calmAt then
				for b = 0, 4 do
					for a = 0, 4 do
						if calmAt(originX + a * size / 4, originZ + b * size / 4) < 0.999 then
							still = true
							break
						end
					end
					if still then
						break
					end
				end
			end
			table.insert(mark.patches, {
				foam = foam,
				shade = 0,
				key = ((ix + 1048576) * 2097152 + iz + 1048576) * 8,
				originX = originX,
				originZ = originZ,
				x0 = x0,
				z0 = z0,
				x1 = x1,
				z1 = z1,
				still = still,
			})
		end
	end
	return #mark.patches > 0
end

-- Once a step, after the tiles are written: every mark's patches, as the first level's water stands this turn.
--
-- How a mark looks at an age: foam spreads from its middle to its radius, fast and then slowly (`spread`), with a
-- ragged outline that is its own (smooth noise at half its radius) and a bright edge while it spreads (`front`);
-- then it thins, the thin places first (finer noise), until nothing is over the threshold at the end of its life.
local function stepMarks(time: number)
	if #marks == 0 then
		return
	end
	local held = markHold
	for index = #marks, 1, -1 do
		local mark = marks[index]
		local age = time - mark.born
		if not held and (age >= mark.life or age < -1) then
			releaseMark(mark)
			if mark.wide then
				markSet.wides -= 1
			end
			table.remove(marks, index)
		end
	end
	-- What each is now: the tiles read a wide one's at their next write, its patches a narrow one's below.
	for _, mark in marks do
		local age = held or math.max(time - mark.born, 0)
		local u = math.min(age / mark.life, 1)
		mark.uNow = u
		mark.reachNow = mark.radius * (0.35 + 0.65 * (1 - math.exp(-age / mark.spread)))
		mark.frontNow = math.max(0, 1 - age / mark.front)
		mark.bodyNow = (1 - u) ^ 0.4
		mark.thinNow = -0.15 + 1.1 * u ^ 2.2
		-- (a wide one is the water's own foam, which shows from under the sea as the waves' does)
		mark.mostNow = markSet.cover * mark.strength * math.min(1, age / 0.06) * (if mark.wide then 1 else layerSide)
	end
	-- Between the first level's turns its water hasn't moved, and nor do the patches.
	if #marks == 0 or markHeld == 0 or turnAt[1] ~= frame then
		return
	end
	ensure(0)
	local camX, camZ, camH2 = turnX[1], turnZ[1], turnH2[1]
	local fadeTo = reach0 * markSet.fadeTo
	local fadeSpan = 1 / math.max(fadeTo - reach0 * markSet.fadeFrom, 0.001)
	local lift = foamLift + markSet.lift - markSet.sortLift
	for _, mark in marks do
		local u = mark.uNow
		local most = mark.mostNow
		local shade = math.min(MARK_SHADES, 1 + (math.min(u * 2.2, 1) * (MARK_SHADES - 1) + 0.5) // 1)
		for _, patch in mark.patches do
			local foam = patch.foam
			local tile = byKey[patch.key]
			local any = false
			if tile and tile.inView and most > 0 then
				local x0, z0 = patch.x0, patch.z0
				local stepX, stepZ = (patch.x1 - x0) / QUADS, (patch.z1 - z0) / QUADS
				local originX, originZ = patch.originX, patch.originZ
				local centreX, centreZ = originX + tileStuds[1] / 2, originZ + tileStuds[1] / 2
				-- what the tile gave each of its vertices of a splash's heave, if it gave any
				local tileHeave = if tile.heaved then tile.heave else nil
				local n = 0
				for j = 0, QUADS do
					local restZ = z0 + stepZ * j
					for i = 0, QUADS do
						n += 1
						local restX = x0 + stepX * i
						local height, shiftX, shiftZ, slopeX, slopeZ =
							faceAt(restX, restZ, originX, originZ, tileHeave, patch.still)
						lifted[n] = Vector3.new(restX + shiftX - centreX, height + lift, restZ + shiftZ - centreZ)
						local unit = 1 / math.sqrt(slopeX * slopeX + 1 + slopeZ * slopeZ)
						normals[n] = Vector3.new(slopeX * unit, unit, slopeZ * unit)
						-- its foam, and only where the water is the first level's own
						local alpha = markShown(mark, restX, restZ)
						if alpha > 0 then
							local ex, ez = restX - camX, restZ - camZ
							local near = (fadeTo - math.sqrt(ex * ex + ez * ez + camH2)) * fadeSpan
							alpha = if near <= 0 then 0 elseif near >= 1 then alpha else alpha * near
						end
						alphas[n] = alpha
						if alpha > 0.02 then
							any = true
						end
					end
				end
			end
			if any then
				if patch.shade ~= shade then
					patch.shade = shade
					foam.part.Color = markShades[shade]
				end
				local mesh = foam.mesh
				mesh:BatchSetValues(foamIds.vertex, lifted)
				mesh:BatchSetValues(foamIds.colour, alphas)
				mesh:BatchSetValues(foamIds.normal, normals)
				if foam.hidden then
					foam.hidden = false
					foam.part.LocalTransparencyModifier = 0
				end
			elseif not foam.hidden then
				foam.hidden = true
				foam.part.LocalTransparencyModifier = 1
			end
		end
	end
end

-- Wakes ---------------------------------------------------------------------------------------------------------
-- The foam a fast swimmer leaves along its path (OceanTiles.wake), in the water as a mark is: on tiles of the foam
-- layer's pool, each vertex standing on its water tile's own triangle, the layer's lace by where the vertex rests.
-- It was a flat ribbon and flat cards laid at the height the swimmer was at, which the waves then left behind or
-- ran through (the user, 2026-11-24: "Yes, the wake", of what still lay on the water and not in it).
--
-- A wake is a line of stations, one every few studs of the path, each a point with a direction across it and a
-- half width. A patch is a ribbon four vertices across (nothing at either edge, the foam whole between the inner
-- two, so it is a band with soft edges: with three, peaking on a middle line, it read as a thin line) through up
-- to WAKE_ROOM stations: the foam tile's nine columns as two strips of four, each nine stations long, the second
-- starting on the station the first ended on. The column between them lies on the first strip's edge, so the
-- squares either side of it are a line and an edge joined to an edge, and show nothing. A patch belongs to one
-- water tile, as a mark's does and for the same reason (its part sits on
-- that tile's middle to be drawn after it), its vertices kept inside that tile's square: a wake that crosses into
-- the next tile starts a patch there with the station it left on, and each ends at the line between them.
-- Its newest station follows the swimmer until it is `spacing` from the one before, then is left where it is, so
-- the strip reaches the swimmer. A station fades in, then thins away over its life, each a little unlike the next.
-- Only where a mark could be: the first level's own water, and patches to spare.

local function wakePatchFree(patch: WakePatch)
	local foam = patch.foam
	foam.part.CFrame = PARKED
	foam.part.Color = config.FOAM_LAYER_COLOUR
	if not foam.hidden then
		foam.hidden = true
		foam.part.LocalTransparencyModifier = 1
	end
	foamFree[#foamFree + 1] = foam
	markHeld -= 1
end

local function clearWakes()
	for _, trail in markSet.trails do
		for _, patch in trail.patches do
			wakePatchFree(patch)
		end
	end
	table.clear(markSet.trails)
end

-- Where a station's vertex rests on its patch's tile: `across` is its place across the wake as a share of the
-- half width, -1 the left edge and 1 the right.
local function wakeRest(patch: WakePatch, station: WakeStation, across: number): (number, number)
	local size = tileStuds[1]
	return math.clamp(station.x + station.sideX * station.half * across, patch.originX, patch.originX + size),
		math.clamp(station.z + station.sideZ * station.half * across, patch.originZ, patch.originZ + size)
end

-- Writes the UVs of the vertices a station has at place `index` of a patch, 1 to WAKE_ROOM: where each rests,
-- from the tile's corner. The last station of the first strip is the first of the second too.
local function wakeUvs(patch: WakePatch, index: number)
	local station = patch.stations[index]
	local ids, values = markSet.ids4, markSet.uv4
	for strip = 0, 1 do
		local row = index - 1 - strip * QUADS
		if row >= 0 and row <= QUADS then
			for across = 1, 4 do
				local restX, restZ = wakeRest(patch, station, WAKE_ACROSS[across])
				ids[across] = foamIds.uv[row * SIDE + strip * 5 + across]
				values[across] = Vector2.new((restX - patch.originX) * uvScale, (patch.originZ - restZ) * uvScale)
			end
			patch.foam.mesh:BatchSetValues(ids, values)
		end
	end
end

-- A patch for a wake on the water tile under (x, z), with `first`, if given, as its first station. nil when marks
-- and wakes hold all the foam tiles they may.
local function wakePatchNew(trail: WakeTrail, x: number, z: number, first: WakeStation?): WakePatch?
	if markHeld + 1 > markMost or #foamFree == 0 then
		return nil
	end
	local size = tileStuds[1]
	local ix, iz = x // size, z // size
	local originX, originZ = ix * size, iz * size
	local foam = table.remove(foamFree) :: Foam
	markHeld += 1
	foam.part.CFrame = CFrame.new(originX + size / 2, seaY + markSet.sortLift, originZ + size / 2)
	-- (churned water: white between the lace's threads too, as a young mark is; it thins by its vertices alone)
	foam.part.Color = markShades[1] or config.FOAM_LAYER_COLOUR
	local still = false
	local calmAt = calm
	if calmAt then
		for b = 0, 4 do
			for a = 0, 4 do
				if calmAt(originX + a * size / 4, originZ + b * size / 4) < 0.999 then
					still = true
				end
			end
		end
	end
	local patch: WakePatch = {
		foam = foam,
		key = ((ix + 1048576) * 2097152 + iz + 1048576) * 8,
		originX = originX,
		originZ = originZ,
		still = still,
		stations = {},
	}
	table.insert(trail.patches, patch)
	trail.current = patch
	if first then
		patch.stations[1] = first
		wakeUvs(patch, 1)
	end
	return patch
end

-- Once a step, after the tiles are written: every wake's ribbon, as the first level's water stands this turn.
local function stepWakes(time: number)
	if next(markSet.trails) == nil then
		return
	end
	local held = markHold ~= nil
	local turn = turnAt[1] == frame
	local camX, camZ, camH2 = turnX[1], turnZ[1], turnH2[1]
	local fadeTo = reach0 * markSet.fadeTo
	local fadeSpan = 1 / math.max(fadeTo - reach0 * markSet.fadeFrom, 0.001)
	local lift = foamLift + markSet.lift - markSet.sortLift
	local cover = markSet.cover * layerSide
	local half = tileStuds[1] / 2
	if turn then
		ensure(0)
	end
	for id, trail in markSet.trails do
		-- A patch whose stations have all had their lives goes back to the pool, unless the wake is still being
		-- laid on it; a wake with none left, that nobody has added to for a second, is forgotten.
		for index = #trail.patches, 1, -1 do
			local patch = trail.patches[index]
			local newest = patch.stations[#patch.stations]
			local over = newest == nil or time - newest.born >= newest.life
			if over and not held and (patch ~= trail.current or time - trail.seen > 0.5) then
				wakePatchFree(patch)
				table.remove(trail.patches, index)
				if patch == trail.current then
					trail.current = nil
					trail.head = nil
					trail.last = nil
				end
			end
		end
		if #trail.patches == 0 and time - trail.seen > 1 and not held then
			markSet.trails[id] = nil
			continue
		end
		if not turn then
			continue
		end
		for _, patch in trail.patches do
			local foam = patch.foam
			local tile = byKey[patch.key]
			local any = false
			local stations = patch.stations
			local count = #stations
			if tile and tile.inView and count > 0 and cover > 0 then
				local originX, originZ = patch.originX, patch.originZ
				local centreX, centreZ = originX + half, originZ + half
				local tileHeave = if tile.heaved then tile.heave else nil
				for strip = 0, 1 do
					for row = 0, QUADS do
						-- (rows past its last station lie on it, with nothing to show)
						local index = strip * QUADS + row + 1
						local station = stations[if index > count then count else index]
						local alpha = 0
						if index <= count then
							local age = time - station.born
							if age > 0 and age < station.life then
								local u = age / station.life
								alpha = station.strength * station.keep * math.min(1, age / 0.12) * (1 - u) * cover
								local ex, ez = station.x - camX, station.z - camZ
								local near = (fadeTo - math.sqrt(ex * ex + ez * ez + camH2)) * fadeSpan
								alpha = if near <= 0 then 0 elseif near >= 1 then alpha else alpha * near
							end
						end
						for across = 1, 4 do
							local n = row * SIDE + strip * 5 + across
							local restX, restZ = wakeRest(patch, station, WAKE_ACROSS[across])
							local height, shiftX, shiftZ, slopeX, slopeZ =
								faceAt(restX, restZ, originX, originZ, tileHeave, patch.still)
							local at = Vector3.new(restX + shiftX - centreX, height + lift, restZ + shiftZ - centreZ)
							local unit = 1 / math.sqrt(slopeX * slopeX + 1 + slopeZ * slopeZ)
							local lean = Vector3.new(slopeX * unit, unit, slopeZ * unit)
							lifted[n] = at
							normals[n] = lean
							alphas[n] = if across == 2 or across == 3 then alpha else 0
							if strip == 0 and across == 4 then
								-- the column between the strips lies on this edge
								lifted[n + 1] = at
								normals[n + 1] = lean
								alphas[n + 1] = 0
							end
						end
						if alpha > 0.02 then
							any = true
						end
					end
				end
			end
			if any then
				local mesh = foam.mesh
				mesh:BatchSetValues(foamIds.vertex, lifted)
				mesh:BatchSetValues(foamIds.colour, alphas)
				mesh:BatchSetValues(foamIds.normal, normals)
				if foam.hidden then
					foam.hidden = false
					foam.part.LocalTransparencyModifier = 0
				end
			elseif not foam.hidden then
				foam.hidden = true
				foam.part.LocalTransparencyModifier = 1
			end
		end
	end
end

-- Adds to the wake of whatever `id` names (any value: a wake is kept by it until it has faded): the swimmer is at
-- (x, z) now, (sideX, sideZ) is across its path, its foam reaches `half` studs either side, and a station is left
-- behind every `spacing` studs, each lasting `life` seconds from `time` (the sea's clock). Call it every frame
-- while the swimmer leaves foam. Returns whether the sea is drawing it: false where it can't (see Wakes), and then
-- whoever asked lays its foam some other way.
function OceanTiles.wake(
	id: any,
	x: number,
	z: number,
	sideX: number,
	sideZ: number,
	half: number,
	spacing: number,
	strength: number,
	time: number,
	life: number
): boolean
	if not shown or not ride or not foamAble or markMost <= 0 or layerSide <= 0 or reach0 <= 0 or half <= 0 then
		return false
	end
	local dx, dz = x - turnX[1], z - turnZ[1]
	if math.sqrt(dx * dx + dz * dz + turnH2[1]) > reach0 * markSet.fadeTo then
		return false
	end
	-- Where the water under the swimmer rests: the waves shift it sideways, so back by that shift, twice over.
	local _, shiftX, shiftZ = OceanField.point(field, x, z, time)
	_, shiftX, shiftZ = OceanField.point(field, x - shiftX, z - shiftZ, time)
	local restX, restZ = x - shiftX, z - shiftZ
	local trails = markSet.trails
	local trail = trails[id]
	if trail == nil then
		trail = { patches = {}, current = nil, head = nil, last = nil, seen = time }
		trails[id] = trail
	end
	-- A swimmer back after a while, or from somewhere else, starts a new line.
	local head = trail.head
	if head and (time - trail.seen > 0.5 or (head.x - restX) ^ 2 + (head.z - restZ) ^ 2 > (spacing * 6) ^ 2) then
		trail.current = nil
		trail.head = nil
		trail.last = nil
		head = nil
	end
	trail.seen = time
	local size = tileStuds[1]
	local patch = trail.current
	if head == nil then
		head = {
			x = restX,
			z = restZ,
			sideX = sideX,
			sideZ = sideZ,
			half = half,
			born = time,
			life = life,
			strength = math.clamp(strength, 0, 1),
			keep = 0.75 + 0.25 * ((restX * 0.731 + restZ * 0.517 + time * 1.93) % 1),
		}
		trail.head = head
		patch = wakePatchNew(trail, restX, restZ, head)
		if patch == nil then
			trail.head = nil
			return false
		end
		return true
	end
	-- The newest station follows the swimmer.
	head.x, head.z, head.sideX, head.sideZ, head.half = restX, restZ, sideX, sideZ, half
	head.born = time
	local current = patch :: WakePatch
	local last = trail.last
	local far = last == nil or (last.x - restX) ^ 2 + (last.z - restZ) ^ 2 >= spacing * spacing
	local onTile = restX >= current.originX
		and restX < current.originX + size
		and restZ >= current.originZ
		and restZ < current.originZ + size
	if far or not onTile then
		-- Left behind where it is; a new one follows the swimmer from here. Onto another tile, or with this patch
		-- full, the new one starts a patch of its own, which begins on the station left behind: each ribbon then
		-- runs to the line between the two tiles.
		trail.last = head
		local fresh: WakeStation = table.clone(head)
		fresh.keep = 0.75 + 0.25 * ((restX * 0.731 + restZ * 0.517 + time * 1.93) % 1)
		trail.head = fresh
		if onTile and #current.stations < WAKE_ROOM then
			table.insert(current.stations, fresh)
			wakeUvs(current, #current.stations)
		else
			local nextPatch = wakePatchNew(trail, restX, restZ, head)
			if nextPatch == nil then
				trail.current = nil
				trail.head = nil
				trail.last = nil
				return false
			end
			table.insert(nextPatch.stations, fresh)
			wakeUvs(nextPatch, 2)
		end
	else
		wakeUvs(current, #current.stations)
	end
	return true
end

-- How many wakes the sea is drawing, and how many foam tiles they hold.
function OceanTiles.wakes(): (number, number)
	local trails, patches = 0, 0
	for _, trail in markSet.trails do
		trails += 1
		patches += #trail.patches
	end
	return trails, patches
end

-- Lays foam on the water at (x, z): `radius` studs across at its widest, `strength` 0 to 1, for `life` seconds from
-- `time` (the sea's clock, as OceanTiles.step is given it), spreading over about `spread` seconds. Returns whether it
-- could: see Marks. One event's splashes land together, so a mark this near one laid in the last MARK_JOIN seconds
-- joins it, the two becoming one wide enough for both.
function OceanTiles.mark(
	x: number,
	z: number,
	radius: number,
	strength: number,
	time: number,
	life: number,
	spread: number
): boolean
	if not shown or radius <= 0 or reach0 <= 0 then
		return false
	end
	local wideFrom = markSet.wideFrom
	if radius >= wideFrom then
		if not markSet.wideAble then
			return false
		end
	else
		if not ride or not foamAble or markMost <= 0 or layerSide <= 0 then
			return false
		end
		local dx, dz = x - turnX[1], z - turnZ[1]
		if math.sqrt(dx * dx + dz * dz + turnH2[1]) + radius > reach0 * markSet.fadeTo then
			return false
		end
	end
	for index, mark in marks do
		if time - mark.born < markSet.join then
			local ax, az = x - mark.x, z - mark.z
			local apart = math.sqrt(ax * ax + az * az)
			if apart < (mark.radius + radius) * 0.8 then
				local share = radius / (mark.radius + radius)
				local wide = math.max(mark.radius, radius, (apart + mark.radius + radius) * 0.5)
				local wasX, wasZ, wasRadius = mark.x, mark.z, mark.radius
				releaseMark(mark)
				mark.x, mark.z, mark.radius = wasX + ax * share, wasZ + az * share, wide
				if mark.wide or (wide >= wideFrom and markSet.wideAble) then
					-- wide now, if it wasn't: the tiles' own
					if not mark.wide then
						mark.wide = true
						markSet.wides += 1
					end
				elseif not layMark(mark) then
					-- too wide for its patches now: as it was
					mark.x, mark.z, mark.radius = wasX, wasZ, wasRadius
					if not layMark(mark) then
						table.remove(marks, index)
						return false
					end
				end
				mark.lobe = 1 / (0.5 * mark.radius)
				mark.grain = 1 / math.max(2.2, 0.18 * mark.radius)
				mark.strength = math.max(mark.strength, strength)
				mark.life = math.max(mark.life, time - mark.born + life * 0.8)
				return true
			end
		end
	end
	local mark: Mark = {
		x = x,
		z = z,
		radius = radius,
		born = time,
		life = math.max(life, 0.1),
		spread = math.max(spread, 0.02),
		front = math.max(spread * 2.2, 0.1),
		strength = math.clamp(strength, 0, 1),
		seed = (x * 0.37 + z * 0.61 + time * 3.1) % 61,
		patches = {},
		wide = radius >= wideFrom,
		-- (nothing of it shows until stepMarks has worked out what it is)
		reachNow = radius * 0.35,
		frontNow = 1,
		bodyNow = 1,
		thinNow = -0.15,
		uNow = 0,
		mostNow = 0,
		lobe = 1 / (0.5 * radius),
		grain = 1 / math.max(2.2, 0.18 * radius),
	}
	if mark.wide then
		markSet.wides += 1
	elseif not layMark(mark) then
		-- the oldest with patches makes room, once
		local made = false
		for index, other in marks do
			if not other.wide then
				releaseMark(other)
				table.remove(marks, index)
				made = layMark(mark)
				break
			end
		end
		if not made then
			return false
		end
	end
	marks[#marks + 1] = mark
	return true
end

-- Hands the sea a splash's heave to draw (see Heave, at the top): `sample(x, z, time)` gives its height and its
-- slope along x and z at a point, and `box(time)` the box round all of it (minX, minZ, maxX, maxZ, with minX > maxX
-- for none). The water's Ripples, through Splashes; nil for none.
function OceanTiles.setHeave(
	sample: ((x: number, z: number, time: number) -> (number, number, number))?,
	box: ((time: number) -> (number, number, number, number))?
)
	heave.sample = sample
	heave.box = box
end

-- The heave the tiles draw at (x, z) this step, in studs: for what stands on the water there (a splash's shapes).
function OceanTiles.heave(x: number, z: number): number
	local sample = heave.sample
	if not heave.now or sample == nil or x < heave.x0 or x > heave.x1 or z < heave.z0 or z > heave.z1 then
		return 0
	end
	local dx, dz = x - turnX[1], z - turnZ[1]
	local away = math.sqrt(dx * dx + dz * dz + turnH2[1])
	if away >= reach0 then
		return 0
	end
	local share = 1
	local starts = reach0 * (1 - band)
	if away > starts then
		local blend = (away - starts) / (reach0 - starts)
		share = 1 - blend * blend * (3 - 2 * blend)
	end
	return (sample(x, z, turnTime[1])) * share * heave.gain
end

-- How many marks are on the water, and how many foam tiles they hold.
function OceanTiles.marks(): (number, number)
	return #marks, markHeld
end

-- Once a frame in the render step, after everything that sets the camera: which tiles any of the view could show.
-- The rest are put out of sight, and one that comes into view is shown, and written first if it's stale, so a
-- turn of the camera however fast shows neither a hole nor old water. The step that follows reads each tile's
-- inView for what to write.
local function viewPass()
	local camera = view.camera
	if not shown or camera == nil then
		return
	end
	local started = os.clock()
	setView(camera)
	local cameraFrame = camera.CFrame
	local camX, camZ = cameraFrame.X, cameraFrame.Z
	local height = cameraFrame.Y - seaY
	local height2 = height * height
	local side = viewSide
	for _, tile in tiles do
		local level = tile.level
		if level < 0 then
			continue
		end
		local visible = sees(tile.cx - camX, tile.cz - camZ, tile.half + side)
		tile.inView = visible
		if visible then
			if tile.written < turnAt[level + 1] then
				viewHeight = height
				write(tile, camX, camZ, height2)
				tile.written = frame
				stats.revealed += 1
			end
			if tile.hidden or (tile.foam and (tile.foam :: Foam).hidden) then
				setHidden(tile, false)
			end
		elseif not tile.hidden then
			setHidden(tile, true)
		end
	end
	-- Those let go last step are drawn a frame more where they were, if they were in sight. One that was out of sight
	-- is never brought back: out of view a tile isn't written, so it holds another place's water (and often another
	-- level's), and shown for that frame it lay over the tiles that had replaced it (found by review, 2026-11-21).
	for _, tile in leaving do
		if not tile.hidden and not sees(tile.cx - camX, tile.cz - camZ, tile.half + side) then
			setHidden(tile, true)
		end
	end
	view.spent += os.clock() - started
end

-- Binds the view pass to the render step, or takes it off: after everything that sets the camera, the playtests'
-- own cameras (Last + 1) too.
local function bindView(on: boolean)
	local name = "OceanTilesView"
	if view.bound then
		RunService:UnbindFromRenderStep(name)
		view.bound = false
	end
	if on then
		local priority = Enum.RenderPriority.Last.Value + 100
		if view.probe then
			view.probe.bind(name, priority, viewPass)
		else
			RunService:BindToRenderStep(name, priority, viewPass)
		end
		view.bound = true
	end
end

-- Makes the pool and shows the sea. Yields. `seaLevel` is the sea's height in the world, and `calmAt` says how much
-- of the sea each point keeps near land, if anything stills it. Returns false and why when the place can't make the
-- meshes: a published game needs its Mesh and Image APIs setting on. Nothing it made is left then.
function OceanTiles.start(
	settings: { [string]: any },
	waves: OceanField.Field,
	parent: Instance,
	seaLevel: number?,
	calmAt: ((x: number, z: number) -> number)?
): (boolean, string?)
	config = settings
	field = waves
	cell = config.CELL
	seaY = seaLevel or config.SEA_LEVEL_Y
	calm = calmAt
	levels = config.LEVELS
	band = config.MORPH_BAND
	drawNow = config.DRAW_DISTANCE
	endFade = config.SEA_END_FADE or 0
	for level = 0, levels - 1 do
		power[level + 1] = 2 ^ level
		tileStuds[level + 1] = QUADS * cell * 2 ^ level
		mipSize[level + 1] = field.sizes[math.min(level + 1, #field.sizes)]
		turnAt[level + 1] = 0
		turnTime[level + 1] = 0
		turnX[level + 1] = 0
		turnZ[level + 1] = 0
		turnH[level + 1] = 0
		turnH2[level + 1] = 0
	end
	table.clear(tableTime)
	for mip = 1, math.min(levels, #field.sizes) do
		-- nothing blended yet: no time is this
		tableTime[mip] = -math.huge
	end
	turnAll = true
	-- How far a vertex can stand from where it rests, for the view: no point of the field passes VIEW_REACH
	-- deviations up, down (its deepest trough is known) or sideways, and the foam layer lies half a stud over at most.
	local viewReach: { number } = config.VIEW_REACH or { 4, 3.6 }
	viewUp = math.max(viewReach[1] * field.sigma, field.deepest) + 0.5
	viewSide = viewReach[2] * field.sigma * field.chop
	uvScale = 1 / config.RIPPLE_STUDS
	uvTravel = config.FOAM_UV_TRAVEL or 0
	ripples.material = (Enum.Material :: any)[config.MATERIAL]
	table.clear(ripples.names)
	table.clear(ripples.plain)
	local frames = MaterialService:FindFirstChild("WaterFlipbook")
	if frames then
		for index = 1, config.RIPPLE_FRAMES do
			for _, kind in { { config.RIPPLE_PREFIX, ripples.names }, { config.RIPPLE_PLAIN_PREFIX, ripples.plain } } do
				local name = ("%s%02d"):format(kind[1], index)
				local variant = frames:FindFirstChild(name)
				if variant and variant:IsA("MaterialVariant") then
					variant.StudsPerTile = config.RIPPLE_STUDS
					table.insert(kind[2], name)
				end
			end
		end
	end
	farLevel = config.FAR_RIPPLE_LEVEL or math.huge
	farRipple = nil
	farPlain = nil
	rideAble = #ripples.plain > 0
	foamAble = rideAble and config.FOAM_TEXTURE ~= ""
	ride = false
	clearSteps = config.CLEAR_STEPS
	fresnelPower = config.CLEAR_FRESNEL
	clearEdge = config.CLEAR_EDGE_FADE or clearEdge
	clearNear = config.CLEAR_NEAR or math.huge
	clearFar = math.max(config.CLEAR_FAR or math.huge, clearNear + 1)
	clearHighFrom = config.CLEAR_HIGH_FROM or math.huge
	clearHighTo = math.max(config.CLEAR_HIGH_TO or math.huge, clearHighFrom + 1)
	sortLift = config.FOAM_SORT_LIFT
	markSet.tiles = config.MARK_TILES or 4
	markSet.margin = config.MARK_MARGIN or 1.4
	markSet.lift = config.MARK_LIFT or 0.1
	markSet.sortLift = config.MARK_SORT_LIFT or 2
	local markFade: { number } = config.MARK_FADE or { 0.48, 0.66 }
	markSet.fadeFrom, markSet.fadeTo = markFade[1], markFade[2]
	markSet.join = config.MARK_JOIN or 0.8
	markSet.cover = config.MARK_COVER or 0.95
	markSet.wideFrom = config.MARK_WIDE or 14
	heave.gain = config.HEAVE_GAIN or 1
	local fresh: Color3 = config.MARK_FRESH_COLOUR or config.FOAM_LAYER_COLOUR
	for step = 1, MARK_SHADES do
		markShades[step] = fresh:Lerp(config.FOAM_LAYER_COLOUR, (step - 1) / (MARK_SHADES - 1))
	end
	local macro: { number } = config.MACRO_LENGTH or { 1100, 420 }
	macroA, macroB = 1 / macro[1], 1 / macro[2]
	macroMix = config.MACRO_MIX or 0.6
	macroDetail = config.MACRO_DETAIL or 0
	local detail: { number } = config.DETAIL_LEVELS or { math.huge, math.huge }
	detailFrom = detail[1]
	detailSpan = math.max(detail[2] - detail[1], 1e-3)
	detailLeast = config.DETAIL_LEAST or 1
	pushMean = -1
	-- The noise: the same on every client (Park–Miller from a fixed seed), −1 to 1.
	local seed = 20261113
	for index = 1, NOISE * NOISE do
		seed = seed * 16807 % 2147483647
		noise[index] = seed / 2147483647 * 2 - 1
	end
	buildPalette()
	sunHeight = config.SUN_HEIGHT
	sunShift = config.SUN_SHIFT
	local wholeFlank = config.SUN_REACH * field.sigma * field.chop
	sunReach2 = 1 / (wholeFlank * wholeFlank)
	sunBase = config.SUN_BASE
	sunToward = config.SUN_TOWARD
	sunAway = config.SUN_AWAY
	foamLift = config.FOAM_LIFT
	foamEdge = config.FOAM_EDGE
	foamSteep = 1 / config.FOAM_EDGE_SPAN
	foamMost = config.FOAM_LAYER_COVER
	foamOver = 1 - config.FOAM_UNDER
	crestFrom = config.FOAM_CREST[1] * field.sigma
	crestSpan = (config.FOAM_CREST[2] - config.FOAM_CREST[1]) * field.sigma
	crestStrength = config.FOAM_CREST_STRENGTH
	view.above = true
	layerSide = 1
	for level = 0, levels - 1 do
		local list: { Vector2 } = table.create(POINTS, Vector2.zero)
		local spacing = cell * 2 ^ level * uvScale
		for j = 0, QUADS do
			for i = 0, QUADS do
				list[j * SIDE + i + 1] = Vector2.new(i * spacing, -j * spacing)
			end
		end
		levelUvs[level + 1] = list
	end
	-- The quality level: what OceanTiles.setQuality last said, or the game's own where nothing has (the player's
	-- QualityNow, which the map's client hands on once the tiles are made), or the top. The first pool is that
	-- level's, with its reach and foam layer.
	if pool.quality == 0 then
		local player = game:GetService("Players").LocalPlayer
		local level: any = if player then player:GetAttribute("QualityNow") else nil
		pool.quality = if type(level) == "number" then math.clamp(level // 1, 0, 3) + 1 else 4
	end
	pool.want, pool.foamWant = 0, 0
	pool.full, pool.foamFull = false, false
	applyQuality()
	pool.reachBase = pool.reach
	pool.squeeze = 1
	reach0 = pool.reachBase
	foamLevels = pool.foamLevels
	local shared = ReplicatedStorage:FindFirstChild("Shared")
	local perf = if shared then shared:FindFirstChild("Perf") else nil
	local module = if perf then perf:FindFirstChild("Probe") else nil
	if module and module:IsA("ModuleScript") then
		view.probe = (require :: any)(module)
	end
	folder = Instance.new("Folder")
	folder.Name = "OceanTiles"
	folder.Parent = parent
	-- A burst of tiles a frame, so the frame the sea starts in isn't one long stall.
	local burst: number = config.POOL_BURST or 16
	local made, problem = pcall(function()
		while #tiles < pool.want and not pool.full do
			makeTiles(math.min(burst, pool.want - #tiles))
			if #tiles < pool.want and not pool.full then
				task.wait()
			end
		end
	end)
	local least: number = math.max(config.POOL_LEAST or 1, 1)
	if not made or #tiles < least then
		-- The place can't make the meshes, or too few fit for the sea even at its shortest reach: give the budget
		-- back, and the swell patch draws it.
		local fitted = #tiles
		discard()
		if not made then
			return false, tostring(problem)
		elseif fitted == 0 then
			return false, "no tile could be made"
		end
		return false, ("only %d tiles fit the mesh budget, under the %d the sea needs"):format(fitted, least)
	end
	if pool.full then
		warn(("OceanTiles: the mesh budget ran out after %d tiles"):format(#tiles))
	end
	if foamAble then
		-- The foam layer's tiles: where they can't be made the sea does without the layer, and its foam is the
		-- vertices' colour.
		local fine, why = pcall(function()
			while #foams < pool.foamWant and not pool.foamFull do
				makeFoams(math.min(burst, pool.foamWant - #foams))
				if #foams < pool.foamWant and not pool.foamFull then
					task.wait()
				end
			end
		end)
		if not fine then
			pool.foamFull = true
			warn("OceanTiles: no foam layer: " .. tostring(why))
		elseif pool.foamFull then
			warn(("OceanTiles: the mesh budget ran out after %d foam tiles"):format(#foams))
		end
	end
	shown = true
	bindView(true)
	return true, nil
end

-- Shows the tiles as the sea, or puts every one out of sight and hands the material back.
function OceanTiles.show(on: boolean)
	if on == shown or #tiles == 0 then
		return
	end
	shown = on
	bindView(on)
	if on then
		-- What the field's levels hold is as old as the sea was hidden: every level has its turn at once.
		turnAll = true
		return
	end
	table.clear(moveParts)
	table.clear(moveFrames)
	clearMarks()
	clearWakes()
	for _, tile in tiles do
		releaseFoam(tile)
		setHidden(tile, true)
		if tile.level >= 0 then
			byKey[tile.key] = nil
			tile.level = -1
			tile.key = -1
			free[#free + 1] = tile
			moveParts[#moveParts + 1] = tile.part
			moveFrames[#moveFrames + 1] = PARKED
		end
	end
	for _, tile in leaving do
		free[#free + 1] = tile
		moveParts[#moveParts + 1] = tile.part
		moveFrames[#moveFrames + 1] = PARKED
	end
	table.clear(leaving)
	if #moveParts > 0 then
		Workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	MaterialService:SetBaseMaterialOverride(ripples.material, "")
	ripples.shown = 0
	warmEnd(false)
end

function OceanTiles.shown(): boolean
	return shown
end

-- How many ripple frames the place has for the tiles.
function OceanTiles.ripples(): number
	return #ripples.names
end

-- The game's quality level, 0 to 3: the tiles' reach, script budget, foam layer, how often far levels are written
-- and how many tiles the pool holds. Before OceanTiles.start it's only remembered, and the first pool is that
-- level's. Less of anything is at once; a longer reach or more of the foam layer waits the few frames the pool
-- takes to grow.
function OceanTiles.setQuality(level: number)
	pool.quality = math.clamp(level // 1, 0, 3) + 1
	if config ~= nil then
		applyQuality()
	end
end

-- Whether the sea is the sunlit one.
function OceanTiles.riding(): boolean
	return ride
end

-- Whether the sunlit sea has its foam layer: the config names a lace for it.
function OceanTiles.foamLayer(): boolean
	return foamAble
end

-- Turns the sunlit sea on or off, where the place has the plain ripple frames: every tile changes its look at once.
function OceanTiles.setRide(on: boolean)
	local wanted = on and rideAble
	if wanted == ride or #tiles == 0 then
		return
	end
	ride = wanted
	buildPalette()
	clearMarks()
	clearWakes()
	for _, tile in tiles do
		releaseFoam(tile)
		if tile.level >= 0 then
			tile.part.MaterialVariant = rippleFor(tile.level)
		end
		local shades = tile.shades
		local clears = tile.clears
		for index = 1, POINTS do
			shades[index] = -1
			clears[index] = -1
		end
	end
	ripples.shown = 0
	warmEnd(false)
end

-- How see-through the water is and its whitecaps over it, 0 to 1 each (the player's settings; opaque until this is
-- called). At a whitecaps' 1 there are none: the foam layer goes and the water keeps only its own colour. Each tile
-- takes the new look the next time it's written, the nearest within a frame or two.
function OceanTiles.setTransparency(sea: number, caps: number)
	sea = math.clamp(sea, 0, 1)
	caps = math.clamp(caps, 0, 1)
	if sea == seaClear and caps == capClear then
		return
	end
	seaClear = sea
	capClear = caps
	clearOn = sea > 0.001
	layerShow = 1 - caps
	if config == nil then
		return
	end
	buildPalette()
	local partClear: number = if clearOn then config.CLEAR_PART_TRANSPARENCY else 0
	for _, tile in tiles do
		tile.part.Transparency = partClear
		local shades = tile.shades
		local clears = tile.clears
		for index = 1, POINTS do
			shades[index] = -1
			clears[index] = -1
		end
	end
end

-- The map's box, inside which there's a seabed to see through the sea (OceanConfig CLEAR_EDGE_FADE), or nothing for
-- none, when the camera's angle, height and distance alone say how see-through it is. Each tile takes it the next
-- time it's written.
function OceanTiles.setClearArea(x0: number?, z0: number?, x1: number?, z1: number?)
	if x0 and z0 and x1 and z1 then
		clearArea = true
		clearX0, clearZ0, clearX1, clearZ1 = x0, z0, x1, z1
	else
		clearArea = false
	end
	for _, tile in tiles do
		local clears = tile.clears
		for index = 1, POINTS do
			clears[index] = -1
		end
	end
end

function OceanTiles.transparency(): (number, number)
	return seaClear, capClear
end

function OceanTiles.stats()
	return stats
end

-- Once a frame, from the client's frame handler. `time` is the sea's clock, in seconds.
function OceanTiles.step(time: number, camera: Camera)
	if not shown then
		return
	end
	local started = os.clock()
	frame += 1
	view.camera = camera
	local cameraFrame = camera.CFrame
	local camX, camY, camZ = cameraFrame.X, cameraFrame.Y, cameraFrame.Z
	local height = camY - seaY
	local height2 = height * height
	local drawDistance: number = config.DRAW_DISTANCE
	drawNow = if height > 0 then math.max(drawDistance, height * (config.DRAW_PER_HEIGHT or 0)) else drawDistance
	local high = (height - clearHighFrom) / (clearHighTo - clearHighFrom)
	clearHigh = if high <= 0 then 1 elseif high >= 1 then 0 else 1 - high * high * (3 - 2 * high)
	viewHeight = height
	local sun = Lighting:GetSunDirection()
	if sun.Y > 0 then
		sunX, sunY, sunZ = sun.X, sun.Y, sun.Z
	else
		sunX, sunY, sunZ = 0, 0, 0
	end

	-- Which side of the surface the camera is on, and how much of the foam layer that leaves. Only a camera within
	-- the waves' height of sea level has to ask where the surface is.
	local elapsed = math.clamp(time - view.clock, 0, 0.1)
	view.clock = time
	if height > viewUp then
		view.above = true
	elseif height < -viewUp then
		view.above = false
	else
		local keep = if calm then calm(camX, camZ) else 1
		local surface = OceanField.height(field, camX, camZ, time, keep)
		local margin: number = config.FOAM_SIDE_HYSTERESIS or 0
		if view.above and height < surface - margin then
			view.above = false
		elseif not view.above and height > surface + margin then
			view.above = true
		end
	end
	-- Under the surface the layer is put away only below FOAM_UNDER_FROM_QUALITY: the sea is see-through, the lace
	-- shows through it from below, and the top levels look as they did (as first built it went at every level).
	local over = view.above or pool.quality - 1 >= (config.FOAM_UNDER_FROM_QUALITY or 0)
	if layerSide ~= (if over then 1 else 0) then
		local fade: number = config.FOAM_SIDE_FADE or 0
		local move = if fade > 0 then elapsed / fade else 1
		layerSide = if over then math.min(1, layerSide + move) else math.max(0, layerSide - move)
	end
	layerNow = layerShow * layerSide
	foamOverNow = foamOver * layerSide

	-- The quality level's reach and foam layer: less at once, more when the pool has the tiles for it. A new reach
	-- (the level's, or the squeeze's from last step) moves every level's vertices, so every level has its turn.
	if pool.reachBase ~= pool.reach and (pool.reach < pool.reachBase or #tiles >= pool.want or pool.full) then
		pool.reachBase = pool.reach
	end
	if reach0 ~= pool.reachBase * pool.squeeze then
		reach0 = pool.reachBase * pool.squeeze
		turnAll = true
	end
	if
		foamLevels ~= pool.foamLevels
		and (pool.foamLevels < foamLevels or #foams >= pool.foamWant or pool.foamFull or not foamAble)
	then
		foamLevels = pool.foamLevels
	end
	foamRange = reach0 * power[math.clamp(foamLevels, 1, levels)]

	-- Whose turn it is. Within the script budget (pool.slow 1) the nearest level's is every frame, and each level
	-- out's on every gaps-th: for the levels up to LEVEL_NEST the frames that divide by its gap, so a level's turn
	-- is every nearer level's too; for the levels beyond, the frames just before those, which the near group's far
	-- levels never have, so no frame carries the whole sea, and the near group's next turn, which brings its tiles
	-- into step with the far group's new one, is the frame after. And a level the camera has left too far behind
	-- has its turn at once, with the nearer levels of its group: past LEVEL_LAG of its own reach from where the
	-- camera was at its last. A camera that jumps gets its whole sea round it within the frame, and no level's idea
	-- of the camera is ever so old that a tile left whole by one could have vertices another counts as short of it.
	--
	-- Over the budget it's as it was until 2026-11-21: every level goes by this frame's clock and camera, and has
	-- its tiles written every `slow` frames (the two nearest), or half as often again a level out, each level on
	-- frames of its own. Tiles of two levels then stand apart by what the sea and the camera moved between their
	-- frames, as they did: sharing turns would keep them together, and put a whole turn's tiles into one frame in
	-- four on the devices least able to take it; and LEVEL_GAP_BY_QUALITY's longer gaps, which cost nothing while
	-- turns are shared, would double how far apart they stand (replayed: 2 to 4 pixels on a phone at a boost's
	-- speed as it is, 3 to 7 with them).
	if pool.slow > 1 then
		pool.exact = false
		for level = 0, levels - 1 do
			turnTime[level + 1] = time
			turnX[level + 1] = camX
			turnZ[level + 1] = camZ
			turnH[level + 1] = height
			turnH2[level + 1] = height2
			-- (or once its gap has passed since its last, whatever a change of `slow` did to the frames it falls on)
			local every = pool.slow * (if level <= 1 then 1 else power[level])
			if turnAll or (frame + level) % every == 0 or frame - turnAt[level + 1] >= every then
				turnAt[level + 1] = frame
			end
		end
	else
		-- back within the budget, every level starts from this frame
		local all = turnAll or not pool.exact
		pool.exact = true
		local lag: number = config.LEVEL_LAG or 0.25
		local nest: number = config.LEVEL_NEST or levels
		local shared = false
		for level = levels - 1, 0, -1 do
			if level == nest then
				-- the near group starts here: a far level's turn isn't its
				shared = false
			end
			local gap = gaps[level + 1]
			local due = all or shared or frame % gap == (if level > nest then gap - 1 else 0)
			if not due then
				local movedX, movedY, movedZ =
					camX - turnX[level + 1], height - turnH[level + 1], camZ - turnZ[level + 1]
				local allowed = reach0 * power[level + 1] * lag
				due = movedX * movedX + movedY * movedY + movedZ * movedZ > allowed * allowed
			end
			if due then
				shared = true
				turnAt[level + 1] = frame
				turnTime[level + 1] = time
				turnX[level + 1] = camX
				turnZ[level + 1] = camZ
				turnH[level + 1] = height
				turnH2[level + 1] = height2
			end
		end
	end
	turnAll = false
	-- Any heave on the water, as of the first level's turn, and the box round it.
	heave.now = false
	local boxOf = heave.box
	if heave.able and heave.sample and boxOf then
		heave.x0, heave.z0, heave.x1, heave.z1 = boxOf(turnTime[1])
		heave.now = heave.x0 <= heave.x1
		-- (Studio: the folder's NoHeave leaves it out, for a picture of the same water with it and without)
		if heave.now and measuring and folder:GetAttribute("NoHeave") == true then
			heave.now = false
		end
	end
	if pushMean < 0 then
		-- what far vertices' light eases to: the field's average sideways push, as the light counts it
		ensure(0)
		local finest = field.now[1]
		local total, points = 0, #finest // FIELDS
		for point = 0, points - 1 do
			local x, z = finest[point * FIELDS + 2], finest[point * FIELDS + 3]
			total += math.min((x * x + z * z) * sunReach2, 1)
		end
		pushMean = total / math.max(points, 1)
	end

	-- Last frame's leavers go back to the pool, out of sight.
	table.clear(moveParts)
	table.clear(moveFrames)
	for _, tile in leaving do
		releaseFoam(tile)
		setHidden(tile, true)
		moveParts[#moveParts + 1] = tile.part
		moveFrames[#moveFrames + 1] = PARKED
		free[#free + 1] = tile
	end
	table.clear(leaving)

	-- Which tiles the sea needs now.
	wantCount = 0
	local top = levels - 1
	local rootSize = tileStuds[top + 1]
	for iz = (camZ - drawNow) // rootSize, (camZ + drawNow) // rootSize do
		for ix = (camX - drawNow) // rootSize, (camX + drawNow) // rootSize do
			choose(top, ix, iz, camX, camZ, height2)
		end
	end
	-- Those in place stay; the rest are let go, and what's wanted and missing takes a tile from the pool, or, when
	-- none waits there, one just let go: a camera that jumps wants a whole new sea while the old one is leaving.
	local needCount = 0
	for index = 1, wantCount do
		local level, ix, iz = wantLevel[index], wantX[index], wantZ[index]
		local tile = byKey[((ix + 1048576) * 2097152 + iz + 1048576) * 8 + level]
		if tile then
			tile.seen = frame
		else
			needCount += 1
			needed[needCount] = index
		end
	end
	for _, tile in tiles do
		if tile.level >= 0 and tile.seen ~= frame then
			byKey[tile.key] = nil
			tile.level = -1
			tile.key = -1
			leaving[#leaving + 1] = tile
		end
	end
	setView(camera)
	local starved = 0
	for at = 1, needCount do
		local index = needed[at]
		local taken = table.remove(free)
		if taken == nil then
			taken = table.remove(leaving)
			if taken == nil then
				starved = needCount - at + 1
				break
			end
			releaseFoam(taken)
			setHidden(taken, true)
		end
		local tile = taken :: Tile
		local level, ix, iz = wantLevel[index], wantX[index], wantZ[index]
		local size = tileStuds[level + 1]
		local half = size / 2
		local cx, cz = ix * size + half, iz * size + half
		tile.level = level
		tile.ix = ix
		tile.iz = iz
		tile.key = ((ix + 1048576) * 2097152 + iz + 1048576) * 8 + level
		tile.cx = cx
		tile.cz = cz
		tile.half = half
		tile.written = 0
		tile.seen = frame
		tile.inView = sees(cx - camX, cz - camZ, half + viewSide)
		-- Still water near land: asked for once, here, at 25 points across the tile.
		local still = false
		local calmAt = calm
		if calmAt then
			local x0, z0 = ix * size, iz * size
			for b = 0, 4 do
				for a = 0, 4 do
					if calmAt(x0 + a * size / 4, z0 + b * size / 4) < 0.999 then
						still = true
						break
					end
				end
				if still then
					break
				end
			end
		end
		tile.still = still
		local wear = rippleFor(level)
		if tile.part.MaterialVariant ~= wear then
			tile.part.MaterialVariant = wear
		end
		byKey[tile.key] = tile
		moveParts[#moveParts + 1] = tile.part
		moveFrames[#moveFrames + 1] = CFrame.new(cx, seaY, cz)
	end
	if #moveParts > 0 then
		Workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- The pool ran short of tiles for this reach (a phone's mesh budget held fewer than it needs): ask less of it, down
	-- to POOL_SQUEEZE_LEAST of the quality level's reach, so the sea has no holes. With room to spare for a while, a
	-- little more again. A pool that's still growing isn't short.
	if starved > 0 then
		if #tiles >= pool.want or pool.full then
			local least = config.POOL_SQUEEZE_LEAST or 1
			if pool.squeeze > least then
				pool.squeeze = math.max(pool.squeeze * 0.9, least)
			end
			pool.squeezedAt = frame
		end
	elseif pool.squeeze < 1 and frame - pool.squeezedAt > 600 and #free > #tiles // 4 then
		pool.squeeze = math.min(pool.squeeze / 0.9, 1)
		pool.squeezedAt = frame
	end

	-- The pool follows the quality level: more tiles are made a few a frame, in a thread of their own, and spare
	-- ones are destroyed, a few a frame, once the level has asked for fewer for POOL_SPARE_SECONDS.
	if not pool.growing then
		if (#tiles < pool.want and not pool.full) or (foamAble and #foams < pool.foamWant and not pool.foamFull) then
			pool.growing = true
			task.spawn(grow)
		elseif
			(#tiles > pool.want or #foams > pool.foamWant)
			and os.clock() - pool.lowerSince > (config.POOL_SPARE_SECONDS or math.huge)
		then
			local few: number = config.POOL_GROW or 4
			freeTiles(math.min(few, #tiles - pool.want))
			freeFoams(math.min(few, #foams - pool.foamWant))
		end
	end

	-- A tile the view can't show isn't written (the view pass will, the frame it comes into view); one that can is
	-- written when its level has had a turn since it last was.
	local inView = 0
	local written = 0
	for level = 1, levels do
		viewCount[level] = 0
	end
	local writing = os.clock()
	for _, tile in tiles do
		local level = tile.level
		if level < 0 then
			continue
		end
		if not tile.inView then
			if tile.foam then
				releaseFoam(tile)
			end
			continue
		end
		inView += 1
		viewCount[level + 1] += 1
		if tile.written < turnAt[level + 1] then
			write(tile, camX, camZ, height2)
			tile.written = frame
			written += 1
		end
	end
	wrote += ((os.clock() - writing) * 1000 - wrote) * 0.1
	if measuring then
		-- Studio's hooks, for its playtests and pictures: the folder's Mark (a Vector3: x, its radius, z) lays a
		-- mark there, and MarkAge, while set, is the age every mark is drawn at.
		local asked = folder:GetAttribute("Mark")
		if typeof(asked) == "Vector3" then
			folder:SetAttribute("Mark", nil)
			folder:SetAttribute("MarkLaid", OceanTiles.mark(asked.X, asked.Z, asked.Y, 1, time, 5, 0.45))
		end
		local age = folder:GetAttribute("MarkAge")
		markHold = if type(age) == "number" then age else nil
		-- And a stand-in swimmer for a wake: from WakeFrom to WakeTo (Vector3s: x, a number, z), the foam's half
		-- width in the first's number and the swimmer's speed in the second's.
		local from, to = folder:GetAttribute("WakeFrom"), folder:GetAttribute("WakeTo")
		if typeof(from) == "Vector3" and typeof(to) == "Vector3" then
			local dx, dz = to.X - from.X, to.Z - from.Z
			local length = math.max(math.sqrt(dx * dx + dz * dz), 0.001)
			local began: any = folder:GetAttribute("WakeBegan")
			if type(began) ~= "number" then
				began = time
				folder:SetAttribute("WakeBegan", time)
			end
			local gone = (time - began) * to.Y
			if gone >= length then
				folder:SetAttribute("WakeFrom", nil)
				folder:SetAttribute("WakeTo", nil)
				folder:SetAttribute("WakeBegan", nil)
			else
				local ux, uz = dx / length, dz / length
				local laid =
					OceanTiles.wake(folder, from.X + ux * gone, from.Z + uz * gone, -uz, ux, from.Y, 3, 1, time, 3)
				folder:SetAttribute("WakeLaid", laid)
			end
		end
	end
	-- A quality level with fewer patches for marks: the oldest go.
	while markHeld > markMost do
		local went = false
		for index, mark in marks do
			if not mark.wide then
				releaseMark(mark)
				table.remove(marks, index)
				went = true
				break
			end
		end
		if not went then
			-- no mark has any left to give: the wakes go
			clearWakes()
			break
		end
	end
	stepMarks(time)
	stepWakes(time)

	local spent = (os.clock() - started + view.spent) * 1000
	view.spent = 0
	pool.smoothed += (spent - pool.smoothed) * 0.1
	-- Over the budget, everything moves less often; when a step back would fit it, more often again. A step back is
	-- weighed by what it would write: the tiles in view by level, at the pace one step back, against the pace now.
	-- (Until 2026-11-21 it stepped back only under half the budget. A step from 1 to 2 saves less than half, so a
	-- device that held the full rate with room to spare, once slowed by a hitch, stayed slowed for good, with the
	-- nearest level written every other frame and cracks between levels: found by review.)
	if frame % 20 == 0 then
		if pool.smoothed > pool.budget and pool.slow < 4 then
			pool.slow += 1
		elseif pool.slow > 1 then
			local now, back = 0, 0
			for level = 0, levels - 1 do
				local count = viewCount[level + 1]
				local wide = if level <= 1 then 1 else power[level]
				now += count / (pool.slow * wide)
				back += count / (if pool.slow > 2 then (pool.slow - 1) * wide else gaps[level + 1])
			end
			if now > 0 and pool.smoothed - wrote + wrote * back / now < pool.budget * 0.85 then
				pool.slow -= 1
			end
		end
	end
	local names = if ride then ripples.plain else ripples.names
	if #names > 0 then
		-- The ripple frames go by the frames drawn, not by the clock: each is held for `hold` of them, the whole
		-- number nearest RIPPLE_HZ at the pace they're coming. By the clock, a rate the display's doesn't divide by
		-- holds frames for uneven counts (16 a second on 60: 4, 4, 4, 3), and one it does divide by sits on the edge
		-- between two frames, where a frame a hair early or late makes a 3 and a 5. The pace is slow to move, and
		-- takes a long frame for at most half as long again as it thinks frames are: a hitch, or a few slow frames
		-- in a row, don't change the hold (in Studio a burst of them did, with a quicker pace: 4, 3, 4, 3), and a
		-- frame rate that has really halved does within two seconds.
		local took = started - ripples.clock
		ripples.clock = started
		if took > 0 then
			local pace = ripples.pace
			ripples.pace = math.clamp(pace + (math.min(took, pace * 1.5) - pace) * 0.02, 1 / 240, 0.25)
		end
		local ideal = 1 / (ripples.pace * config.RIPPLE_HZ)
		if math.abs(ideal - ripples.hold) > (config.RIPPLE_HOLD_SLACK or 0.6) then
			ripples.hold = math.max(1, math.round(ideal))
		end
		ripples.held += 1
		if ripples.held >= ripples.hold then
			ripples.held = 0
			ripples.beat += 1
		end
		local beat = ripples.beat
		local index = beat % #names + 1
		stats.frames = #names
		stats.playing = #names
		if not warm.done[names] then
			-- A set being warmed up plays only the frames that have had their time, there and back, so no frame the
			-- engine may not have ready is on the water.
			if warm.set ~= names then
				warmBegin(names)
			end
			local ready = warmStep(camera)
			stats.playing = math.min(ready, #names)
			if ready <= 1 then
				index = 1
			elseif ready < #names then
				local there = beat % (2 * (ready - 1))
				index = 1 + (if there < ready then there else 2 * (ready - 1) - there)
			end
		end
		if index ~= ripples.shown then
			ripples.shown = index
			MaterialService:SetBaseMaterialOverride(ripples.material, names[index])
		end
	end
	stats.tiles = wantCount
	stats.foam = #foams - #foamFree - markHeld
	stats.marks = #marks
	stats.inView = inView
	stats.written = written
	stats.vertices = written * POINTS
	stats.milliseconds = pool.smoothed
	stats.starved = starved
	stats.squeeze = pool.squeeze
	stats.slow = pool.slow
	stats.pool = #tiles
	stats.free = #free
	stats.foamPool = #foams
	stats.layer = layerSide
	if measuring then
		tally.frames += 1
		tally.written += written
		tally.most = math.max(tally.most, written)
		if started - tally.at >= 1 then
			local over = math.max(tally.frames, 1)
			folder:SetAttribute(
				"Stats",
				("want %d view %d pool %d+%d free %d foam %d slow %d layer %.2f written %.1f most %d blended %.0f uv %.2f revealed %.2f marks %d+%d ms %.3f heaved %d"):format(
					wantCount,
					inView,
					#tiles,
					#foams,
					#free,
					stats.foam,
					pool.slow,
					layerSide,
					tally.written / over,
					tally.most,
					(stats.blended - tally.blended) / over,
					(stats.uvWrites - tally.uvWrites) / over,
					(stats.revealed - tally.revealed) / over,
					#marks,
					markHeld,
					pool.smoothed,
					stats.heaved
				)
			)
			tally.frames, tally.written, tally.most = 0, 0, 0
			tally.blended, tally.uvWrites, tally.revealed = stats.blended, stats.uvWrites, stats.revealed
			tally.at = started
		end
	end
end

return OceanTiles
