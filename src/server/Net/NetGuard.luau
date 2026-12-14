--!strict
-- Spec: wiki/systems/networking.md (Channel 1: Blink events)
-- Checks every client packet before Blink's server decodes it: tools/blink.py puts a call to allow at the top of the
-- generated receive handlers (D5; Blink issue #45 lets an oversized buffer through to the decoder). A packet passes
-- only if it's a buffer with no instances, no longer than MAX_PACKET, made of whole frames of known client events
-- (each one's size from NetFrames, generated from net.blink) that end exactly at its end, with each event's
-- per-player bucket covering every frame of it. Anything else is dropped whole and counted. Never kicks.
--
-- The count is exact, and the player's NetDropped attribute shows it: written at once for a drop that comes
-- NetConfig.TELL_EVERY seconds or more after the last write, and otherwise once that long has passed, with every drop
-- since. So a client that floods the server gets one attribute change a second sent to everyone, not one a packet.

local NetConfig = require(script.Parent.NetConfig)
local NetFrames = require(script.Parent.NetFrames)

export type State = {
	tokens: { [string]: number },
	at: { [string]: number },
	dropped: number,
	toldAt: number, -- when the count was last written to the player's attribute (seconds), -math.huge before the first
	telling: boolean, -- a write is waiting for its time
}

local NetGuard = {}

local counts: { [string]: number } = {}

function NetGuard.newState(): State
	return { tokens = {}, at = {}, dropped = 0, toldAt = -math.huge, telling = false }
end

-- Whether a packet passes, and why not. Pure apart from `state`'s buckets, which a passing packet spends; `now` is
-- in seconds, `studio` whether Studio-only events are allowed.
function NetGuard.check(
	state: State,
	packet: unknown,
	instances: unknown,
	reliable: boolean,
	now: number,
	studio: boolean
): (boolean, string?)
	if typeof(packet) ~= "buffer" then
		return false, "not a buffer"
	end
	if type(instances) ~= "table" or next(instances :: { any }) ~= nil then
		return false, "instances"
	end
	if not reliable then
		return false, "no unreliable client events"
	end
	local size = buffer.len(packet)
	if size == 0 or size > NetConfig.MAX_PACKET then
		return false, "size"
	end
	-- The frames: each id known and allowed here, each frame whole, and nothing after the last.
	table.clear(counts)
	local cursor = 0
	while cursor < size do
		local frame = NetFrames[buffer.readu8(packet, cursor)]
		local limit = frame and NetConfig.LIMITS[frame.name]
		if not frame or not limit or (limit.studio and not studio) then
			return false, "event"
		end
		cursor += 1 + frame.size
		counts[frame.name] = (counts[frame.name] or 0) + 1
	end
	if cursor ~= size then
		return false, "ragged"
	end
	-- The rate: every event's bucket must cover all its frames before any is spent.
	for name, n in counts do
		local limit = NetConfig.LIMITS[name]
		local last = state.at[name] or now
		local have = math.min(limit.burst, (state.tokens[name] or limit.burst) + (now - last) * limit.rate)
		state.tokens[name] = have
		state.at[name] = now
		if have < n then
			return false, "rate"
		end
	end
	for name, n in counts do
		state.tokens[name] -= n
	end
	return true, nil
end

-- Counts a dropped packet at `now` (seconds), and says what to do about telling: true to write the count now (none
-- was written in the last TELL_EVERY seconds), or false and, if no write is waiting yet, how many seconds to wait
-- before writing it (the caller waits that long, then asks NetGuard.told). Pure apart from `state`.
function NetGuard.drop(state: State, now: number): (boolean, number?)
	state.dropped += 1
	if state.telling then
		return false, nil
	end
	local since = now - state.toldAt
	if since >= NetConfig.TELL_EVERY then
		state.toldAt = now
		return true, nil
	end
	state.telling = true
	return false, NetConfig.TELL_EVERY - since
end

-- The write that was waiting, at `now`: the count to write, every drop so far.
function NetGuard.told(state: State, now: number): number
	state.telling = false
	state.toldAt = now
	return state.dropped
end

local states: { [Player]: State } = {}
local studio: boolean? = nil
local Admin: any = nil

-- The generated receive handlers call this with each packet. False drops it before Blink reads a byte.
function NetGuard.allow(player: Player, packet: unknown, instances: unknown, reliable: boolean): boolean
	if studio == nil then
		studio = game:GetService("RunService"):IsStudio()
		game:GetService("Players").PlayerRemoving:Connect(function(gone)
			states[gone] = nil
		end)
		-- Studio-only frames (the dev events) pass from admins too: the experience's owner in a live server
		Admin = require(
			game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Dev"):WaitForChild("Admin")
		)
	end
	-- A packet that arrives after its player has left is dropped here, before any handler: one would give the player a
	-- state again (here, and wherever a handler answers or keeps a time for them), kept for the server's life with the
	-- Player it's keyed by.
	if player.Parent == nil then
		return false
	end
	local state = states[player]
	if not state then
		state = NetGuard.newState()
		states[player] = state
	end
	local now = os.clock()
	local ok, why = NetGuard.check(state, packet, instances, reliable, now, studio == true or Admin.allowed(player))
	if not ok then
		local tell, wait = NetGuard.drop(state, now)
		if tell then
			player:SetAttribute("NetDropped", state.dropped)
		elseif wait then
			-- one write for however many are dropped meanwhile; the state and the player are let go when it has run
			task.delay(wait, function()
				local count = NetGuard.told(state, os.clock())
				if player.Parent then
					player:SetAttribute("NetDropped", count)
				end
			end)
		end
		if state.dropped % NetConfig.WARN_EVERY == 1 then
			warn(
				string.format(
					"NetGuard dropped a packet from %s (%s; %d so far)",
					player.Name,
					why or "?",
					state.dropped
				)
			)
		end
	end
	return ok
end

return NetGuard
