--!nocheck
-- Spec: wiki/systems/offline-tools.md
-- A play session with no Studio: the whole game runs in ree, both sides (Session/Game.luau), and takes its orders a
-- line at a time from the program that started it, tools/offline.py, which gives the Studio playtests the same
-- three things Studio's MCP server gives them: run this Luau, let this long pass, show me the output.
--
-- Virtual time only moves when an order says so. While this waits for the next order nothing runs, so a test's own
-- thinking costs the game nothing and a run comes out the same every time.
--
-- Orders, one JSON object a line, each answered with one line that starts with REPLY:
--   {"run": "<Luau>", "side": "Edit"}     before the game starts only: as in Studio's edit mode, nothing running yet
--   {"boot": true}                        starts the game's server, then its client; answered when both are up
--   {"run": "<Luau>", "side": "Client"}   runs it as a function's body; its return values come back as text
--   {"advance": 1.5}                      lets that many seconds pass
--   {"console": 12}                       the output lines after the first 12
--   {"quit": true}                        ends the run

local REPLY = "\1REPLY "
-- The most a snippet that waits (task.wait, WaitForChild) may take, in virtual seconds.
local RUN_SECONDS = 120

return function(Context)
	local HttpService = game:GetService("HttpService")
	local LogService = game:GetService("LogService")
	local Game = require(script.Game)

	-- Everything the game prints, warns or raises, as Studio's output window would list it.
	local lines = {}
	LogService.MessageOut:Connect(function(message: string, kind: Enum.MessageType)
		local prefix = if kind == Enum.MessageType.MessageError
			then "error: "
			elseif kind == Enum.MessageType.MessageWarning then "warning: "
			else ""
		for line in string.gmatch(message .. "\n", "(.-)\n") do
			table.insert(lines, prefix .. line)
			prefix = ""
		end
	end)

	local function reply(fields)
		fields.time = time()
		Context.WriteLine(REPLY .. HttpService:JSONEncode(fields))
	end

	local snippets = Instance.new("Folder")
	snippets.Name = "SessionSnippets"
	snippets.Parent = game:GetService("ReplicatedStorage")
	local count = 0

	-- A value as Studio's MCP hands it back: text.
	local function show(value: any): string
		if type(value) == "table" then
			local ok, text = pcall(HttpService.JSONEncode, HttpService, value)
			return if ok then text else tostring(value)
		end
		return tostring(value)
	end

	local function run(code: string, side: string)
		count += 1
		local module = Instance.new("ModuleScript")
		module.Name = side .. count
		Context.StandIn(module, "return function()\n" .. code .. "\nend\n")
		module.Parent = snippets
		local ok, body = pcall(require, module)
		if not ok then
			module:Destroy()
			return reply({ error = tostring(body) })
		end
		-- On its own thread: it may wait, and frames pass while it does.
		local done, results = false, nil
		task.spawn(function()
			results = table.pack(pcall(body))
			done = true
		end)
		local waited = 0
		while not done and waited < RUN_SECONDS do
			waited += task.wait()
		end
		module:Destroy()
		if not done then
			return reply({ error = "still waiting after " .. RUN_SECONDS .. " s" })
		elseif not results[1] then
			return reply({ error = tostring(results[2]) })
		end
		local shown = table.create(results.n - 1)
		for index = 2, results.n do
			shown[index - 1] = show(results[index])
		end
		reply({ value = table.concat(shown, " ") })
	end

	-- What the run holds now, by the Luau line behind it (ree's Context.Census): live threads, connections, pending
	-- timers and instances by class and top-level parent, after a full collection, with the heap that's left. The first
	-- order starts the count, so one sent before the game starts names the line behind everything the game makes; later
	-- ones answer with the census. tools/soak_playtest.py asks for one a lap and looks for what only ever grows.
	local take = nil
	local function census(order)
		if not take then
			take = Context.Census(tonumber(order.depth) or 2)
			if order.census == "start" then
				return reply({ census = "started" })
			end
		end
		local text = take(order.collect ~= false)
		reply({ census = text, heapKb = gcinfo() })
	end

	-- Before the game starts: what a test sets up in Studio's edit mode (an attribute on Workspace, say) runs now, with
	-- nothing of the game running yet. {"boot": true} then starts both sides.
	while true do
		local line = Context.ReadLine()
		if line == nil then
			print("@done")
			return
		end
		local ok, order = pcall(HttpService.JSONDecode, HttpService, line)
		if ok and type(order) == "table" and type(order.run) == "string" then
			run(order.run, "Edit")
		elseif ok and type(order) == "table" and order.census ~= nil then
			census(order)
		else
			break
		end
	end
	local problems = Game.boot(Context)
	reply({ ready = true, problems = problems })

	while true do
		local line = Context.ReadLine()
		if line == nil then
			break
		end
		local ok, order = pcall(HttpService.JSONDecode, HttpService, line)
		if not ok or type(order) ~= "table" then
			reply({ error = "not an order: " .. string.sub(line, 1, 80) })
		elseif order.quit then
			reply({ quit = true })
			break
		elseif type(order.run) == "string" then
			run(order.run, if type(order.side) == "string" then order.side else "Client")
		elseif type(order.advance) == "number" then
			if order.advance > 0 then
				task.wait(order.advance)
			end
			reply({})
		elseif type(order.console) == "number" then
			reply({ lines = table.move(lines, order.console + 1, #lines, 1, {}), total = #lines })
		elseif order.census ~= nil then
			census(order)
		elseif type(order.holders) == "table" then
			-- What keeps the trees outside the DataModel alive whose root reads "Class Name" starting with one of these
			-- (ree's Context.Holders): the property, the queued work or the Luau way to each.
			reply({ holders = Context.Holders(order.holders, tonumber(order.examples) or 2) })
		else
			reply({ error = "unknown order" })
		end
	end
	print("@done")
end
