--!strict
-- Spec: wiki/systems/testing-and-performance.md (The frame probe)
-- Times each system's share of every frame, on the client and on the server, so "which part is slow" is measured on the
-- device instead of guessed: each system connects its frame handler through Probe.connect (or Probe.bind for a render
-- step), and the probe keeps the last RING frames of each one's time, of the whole frame and of the script total, with
-- counters (bytes received, parts moved) and how fast the Luau heap is allocated from.
--
-- It's off unless Workspace's PerfProbe attribute is true when the game starts. Off, connect hands the signal the
-- function itself and handler and part return the function they were given, so a shipped game pays nothing for it.
-- On, each handler costs two clock reads and a MicroProfiler label (so the labels also show in the MicroProfiler on a
-- phone).
--
-- The client's PerfPanel and the server's PerfReport read it; tools/perf_playtest.py reads those.

local RunService = game:GetService("RunService")

local Probe = {}

local RING = 2048 -- frames kept: 34 s at 60 fps

local on = workspace:GetAttribute("PerfProbe") == true
Probe.on = on

type Slot = {
	name: string,
	top: boolean, -- a whole frame handler, counted in the script total, rather than a part of one
	acc: number, -- seconds so far this frame
	sum: number, -- seconds since Probe.live was last asked
	ring: buffer, -- microseconds a frame, f32
}

export type Stat = { mean: number, p50: number, p95: number, p99: number, max: number }
export type Report = {
	frames: number, -- in the window
	seconds: number,
	frame: Stat, -- the whole frame, milliseconds
	script: Stat, -- every top-level handler together, milliseconds
	slots: { [string]: { mean: number, p50: number, p95: number, max: number, top: boolean } }, -- milliseconds
	counters: { [string]: number }, -- a second
	allocKbps: number, -- Luau heap allocated, KB a second
	heapKb: number,
}

local slots: { Slot } = {}
local byName: { [string]: Slot } = {}
local frames = 0 -- frames closed since the last reset
local frameRing = buffer.create(4 * RING)
local scriptRing = buffer.create(4 * RING)
local counters: { [string]: number } = {}
local since = os.clock()
local allocated = 0
local lastHeap = 0
local started = false
-- Since Probe.live was last asked: frames, their time in all, the longest, and the heap allocated.
local liveFrames, liveTime, liveWorst, liveAllocated = 0, 0, 0, 0

-- Roblox's MicroProfiler labels; missing in Lune and the engine emulator.
local profileBegin: ((string) -> ())? = (debug :: any).profilebegin
local profileEnd: (() -> ())? = (debug :: any).profileend

local function slotFor(name: string, top: boolean): Slot
	local found = byName[name]
	if found then
		return found
	end
	local slot: Slot = { name = name, top = top, acc = 0, sum = 0, ring = buffer.create(4 * RING) }
	byName[name] = slot
	table.insert(slots, slot)
	return slot
end

local function timed(slot: Slot, fn: (...any) -> ()): (...any) -> ()
	local name = slot.name
	return function(...)
		if profileBegin then
			profileBegin(name)
		end
		local t0 = os.clock()
		fn(...)
		slot.acc += os.clock() - t0
		if profileEnd then
			profileEnd()
		end
	end
end

-- signal:Connect(fn), with fn's time each frame kept under `name`.
function Probe.connect(signal: RBXScriptSignal, name: string, fn: (...any) -> ()): RBXScriptConnection
	if not on then
		return signal:Connect(fn)
	end
	return signal:Connect(timed(slotFor(name, true), fn))
end

-- RunService:BindToRenderStep(name, priority, fn), timed the same way.
function Probe.bind(name: string, priority: number, fn: (number) -> ())
	if not on then
		RunService:BindToRenderStep(name, priority, fn)
		return
	end
	RunService:BindToRenderStep(name, priority, timed(slotFor(name, true), fn :: any))
end

local function done<R...>(slot: Slot, around: Slot?, t0: number, ...: R...): R...
	local took = os.clock() - t0
	slot.acc += took
	if around then
		around.acc -= took
	end
	if profileEnd then
		profileEnd()
	end
	return ...
end

-- fn, timed under `name` as a handler of its own: for what runs outside the frame's signals (a network event's
-- listener). Off: fn itself.
function Probe.handler<A..., R...>(name: string, fn: (A...) -> R...): (A...) -> R...
	if not on then
		return fn
	end
	local slot = slotFor(name, true)
	return function(...: A...): R...
		if profileBegin then
			profileBegin(name)
		end
		return done(slot, nil, os.clock(), fn(...))
	end
end

-- fn, timed under `name` as a part of the handler `parent`, which calls it: its time is kept under its own name and
-- taken out of the parent's, so the two add up to what the parent's handler took. Off: fn itself.
function Probe.part<A..., R...>(name: string, parent: string, fn: (A...) -> R...): (A...) -> R...
	if not on then
		return fn
	end
	local slot = slotFor(name, true)
	local around = slotFor(parent, true)
	return function(...: A...): R...
		if profileBegin then
			profileBegin(name)
		end
		return done(slot, around, os.clock(), fn(...))
	end
end

-- Adds n to a counter, reported per second: bytes that arrived, parts moved. Callers in a loop add once after it.
function Probe.count(name: string, n: number)
	if on then
		counters[name] = (counters[name] or 0) + n
	end
end

-- Closes a frame that took dt seconds: called once a frame (Probe.start does it on Heartbeat).
function Probe.frame(dt: number)
	local at = 4 * (frames % RING)
	local total = 0
	for _, slot in slots do
		local us = slot.acc * 1e6
		buffer.writef32(slot.ring, at, us)
		if slot.top then
			total += us
		end
		slot.sum += slot.acc
		slot.acc = 0
	end
	buffer.writef32(frameRing, at, dt * 1e6)
	buffer.writef32(scriptRing, at, total)
	frames += 1
	liveFrames += 1
	liveTime += dt
	liveWorst = math.max(liveWorst, dt)
	local heap = gcinfo()
	if heap > lastHeap then
		allocated += heap - lastHeap
		liveAllocated += heap - lastHeap
	end
	lastHeap = heap
end

-- A cheap running summary, for a readout that's on screen all the time: since it was last asked, the frames a second,
-- the mean and the longest frame (ms), each handler's mean a frame (ms, into `into` by name) and all of them together,
-- and the heap allocated (KB a second). Nothing is sorted, so it costs next to nothing.
function Probe.live(into: { [string]: number }): (number, number, number, number, number)
	local n = math.max(liveFrames, 1)
	local seconds = math.max(liveTime, 1e-6)
	local total = 0
	table.clear(into)
	for _, slot in slots do
		local ms = slot.sum / n * 1e3
		into[slot.name] = ms
		if slot.top then
			total += ms
		end
		slot.sum = 0
	end
	local fps, mean, worst, alloc = liveFrames / seconds, seconds / n * 1e3, liveWorst * 1e3, liveAllocated / seconds
	liveFrames, liveTime, liveWorst, liveAllocated = 0, 0, 0, 0
	return fps, mean, worst, total, alloc
end

-- Forgets everything measured so far: the start of a measurement.
function Probe.reset()
	frames = 0
	for _, slot in slots do
		slot.acc = 0
	end
	table.clear(counters)
	since = os.clock()
	allocated = 0
	lastHeap = gcinfo()
end

local scratch: { number } = {}

local function stat(ring: buffer, n: number, scale: number): Stat
	table.clear(scratch)
	local sum = 0
	for i = 0, n - 1 do
		local v = buffer.readf32(ring, 4 * i)
		scratch[i + 1] = v
		sum += v
	end
	if n == 0 then
		return { mean = 0, p50 = 0, p95 = 0, p99 = 0, max = 0 }
	end
	table.sort(scratch)
	local function at(p: number): number
		return scratch[math.clamp(math.ceil(n * p), 1, n)] * scale
	end
	return { mean = sum / n * scale, p50 = at(0.5), p95 = at(0.95), p99 = at(0.99), max = scratch[n] * scale }
end

-- What the last frames cost (at most RING of them, since the last reset). Sorting them takes a few milliseconds, so
-- ask between measurements, not during one.
function Probe.report(): Report
	local n = math.min(frames, RING)
	local seconds = math.max(os.clock() - since, 1e-3)
	local out: Report = {
		frames = n,
		seconds = seconds,
		frame = stat(frameRing, n, 1e-3),
		script = stat(scriptRing, n, 1e-3),
		slots = {},
		counters = {},
		allocKbps = allocated / seconds,
		heapKb = gcinfo(),
	}
	for _, slot in slots do
		local s = stat(slot.ring, n, 1e-3)
		out.slots[slot.name] = { mean = s.mean, p50 = s.p50, p95 = s.p95, max = s.max, top = slot.top }
	end
	for name, total in counters do
		out.counters[name] = total / seconds
	end
	return out
end

-- Closes a frame on every Heartbeat from here on. Call it once, before the systems connect theirs.
function Probe.start()
	if not on or started then
		return
	end
	started = true
	lastHeap = gcinfo()
	since = os.clock()
	RunService.Heartbeat:Connect(Probe.frame)
end

return Probe
