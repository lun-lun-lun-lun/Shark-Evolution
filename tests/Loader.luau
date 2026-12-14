--!nocheck
-- Loads the game's ModuleScripts from src/ under Lune, the way Roblox would: `script` is a stand-in that turns
-- `script.Parent.X` and `:WaitForChild("X")` into a path, `require` finds that path's file (X.luau, or X/init.luau)
-- and the Roblox datatypes come from Lune's roblox library. Run specs from the repository root.
--
-- Paths are only looked up on disk inside require: Lune's file checks yield, which a metamethod can't.

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Loader = {}

local cache: { [string]: any } = {}

local function node(path: string)
	return setmetatable({ __path = path }, {
		__index = function(_, key)
			if key == "Parent" then
				return node(string.match(path, "^(.*)/[^/]*$") or ".")
			elseif key == "WaitForChild" or key == "FindFirstChild" then
				return function(_, name)
					return node(path .. "/" .. name)
				end
			end
			return node(path .. "/" .. key)
		end,
	})
end

-- Requires the module at path, given with or without its .luau extension.
function Loader.require(path: string): any
	path = string.gsub(path, "%.luau$", "")
	local file = path .. ".luau"
	if not fs.isFile(file) then
		file = path .. "/init.luau"
		if not fs.isFile(file) then
			error("Loader: no module at " .. path, 2)
		end
	end
	if cache[file] ~= nil then
		return cache[file]
	end
	local chunk = luau.load(fs.readFile(file), {
		debugName = file,
		environment = {
			script = node(path),
			require = function(target)
				return Loader.require(if type(target) == "string" then target else target.__path)
			end,
			Vector3 = roblox.Vector3,
			Vector2 = roblox.Vector2,
			CFrame = roblox.CFrame,
			Color3 = roblox.Color3,
		},
	})
	local result = chunk()
	cache[file] = result
	return result
end

-- A stand-in for a service whose children are folders: `children` maps each child's name to its path.
local function service(children: { [string]: string })
	return setmetatable({}, {
		__index = function(_, key)
			if key == "WaitForChild" or key == "FindFirstChild" then
				return function(_, name)
					return node(children[name])
				end
			end
			return node(children[key])
		end,
	})
end

-- Loads the module at path afresh, outside the cache, for specs that need it set up differently: `replace` stands
-- in for modules it requires (keyed by path, without the extension), and `services` maps the services it fetches
-- with game:GetService to their folders, as a place mounts them ({ ReplicatedStorage = { Shared = "src/shared" } }).
function Loader.requireWith(
	path: string,
	replace: { [string]: any },
	services: { [string]: { [string]: string } }?
): any
	path = string.gsub(path, "%.luau$", "")
	local file = path .. ".luau"
	local game = {
		GetService = function(_, name)
			return service(assert(services and services[name], "Loader: no stand-in for " .. name))
		end,
	}
	local chunk = luau.load(fs.readFile(file), {
		debugName = file,
		environment = {
			script = node(path),
			game = game,
			require = function(target)
				local p = string.gsub(if type(target) == "string" then target else target.__path, "%.luau$", "")
				if replace[p] ~= nil then
					return replace[p]
				end
				return Loader.require(p)
			end,
			Vector3 = roblox.Vector3,
			Vector2 = roblox.Vector2,
			CFrame = roblox.CFrame,
			Color3 = roblox.Color3,
		},
	})
	return chunk()
end

return Loader
