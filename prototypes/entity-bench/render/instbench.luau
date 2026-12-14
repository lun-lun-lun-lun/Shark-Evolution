--!nocheck
-- Play-mode benchmark, run once in the Client datamodel by render.py (python render/render.py instbench): what one
-- instance of each kind the game makes costs in Roblox's own memory tags, and what a mesh's collision data costs
-- (Default against Box). Each kind: read the tags, make COUNT of it, read them again, destroy them, read again. The
-- tags carry Studio itself, so only the differences mean anything, and a difference under about 0.3 MB is noise.
-- Results go to the player's BenchResult attribute as JSON.

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local COUNT = 20000

-- The place's imported creature meshes (FishMeshes and SharkMeshes, 2026-11-21): name, mesh, colour map.
local MESHES = {
	{ "aircraft-carrier", "rbxassetid://127681269231508", "rbxassetid://106930944152008" },
	{ "airliner", "rbxassetid://128368575538112", "rbxassetid://98968577870910" },
	{ "ancient-turtle", "rbxassetid://106100339979998", "rbxassetid://120338272657374" },
	{ "angel-shark", "rbxassetid://128340715652277", "rbxassetid://70501131617762" },
	{ "attack-sub", "rbxassetid://134607609423014", "rbxassetid://99832562516920" },
	{ "bamboo-shark", "rbxassetid://111794389569284", "rbxassetid://71932891889158" },
	{ "barracuda", "rbxassetid://90014191706675", "rbxassetid://132130741662434" },
	{ "basking-shark", "rbxassetid://121335129607234", "rbxassetid://119162200573330" },
	{ "big-sub", "rbxassetid://71547413387571", "rbxassetid://112859658572974" },
	{ "blacktip-reef-shark", "rbxassetid://107765055906899", "rbxassetid://82452788209573" },
	{ "blue-shark", "rbxassetid://88639671298037", "rbxassetid://73351489714763" },
	{ "bonnethead", "rbxassetid://125970828510998", "rbxassetid://129971726917440" },
	{ "bull-shark", "rbxassetid://119213839384391", "rbxassetid://77574909415417" },
	{ "cachalot", "rbxassetid://88154673623642", "rbxassetid://98070201187066" },
	{ "cookiecutter-shark", "rbxassetid://84262196184393", "rbxassetid://124571554643565" },
	{ "cretoxyrhina", "rbxassetid://80379752056938", "rbxassetid://120899862812345" },
	{ "cruise-ship", "rbxassetid://116603962730253", "rbxassetid://105137856645048" },
	{ "cthulhu", "rbxassetid://104760686270995", "rbxassetid://92430567686145" },
	{ "dwarf-lanternshark", "rbxassetid://92736517342252", "rbxassetid://140273618388869" },
	{ "electric-eel", "rbxassetid://125051617150099", "rbxassetid://110407678696259" },
	{ "epaulette-shark", "rbxassetid://134174676903903", "rbxassetid://114730239911282" },
	{ "fighter-jet", "rbxassetid://124254473445223", "rbxassetid://131158518810487" },
	{ "fishing-boat", "rbxassetid://110880750949523", "rbxassetid://129322117151133" },
	{ "frilled-shark", "rbxassetid://116993941196308", "rbxassetid://103111080093510" },
	{ "giant-crab", "rbxassetid://93650961658667", "rbxassetid://99913108278019" },
	{ "giant-squid", "rbxassetid://81515009801250", "rbxassetid://91015055837398" },
	{ "goblin-shark", "rbxassetid://139056497059479", "rbxassetid://77529278632539" },
	{ "goldfish", "rbxassetid://88650389456786", "rbxassetid://102210191219553" },
	{ "great-hammerhead", "rbxassetid://88053800492366", "rbxassetid://87132295094743" },
	{ "great-white", "rbxassetid://121909393068226", "rbxassetid://126135490164214" },
	{ "greenland-shark", "rbxassetid://110157638871903", "rbxassetid://80461359675499" },
	{ "helicoprion", "rbxassetid://120065289860881", "rbxassetid://135546155269232" },
	{ "helicopter", "rbxassetid://99690264612629", "rbxassetid://73737258769584" },
	{ "hermit-crab", "rbxassetid://108143074828661", "rbxassetid://102351586001167" },
	{ "horn-shark", "rbxassetid://105378573902794", "rbxassetid://137599827443531" },
	{ "jellyfish", "rbxassetid://104558432543115", "rbxassetid://105164740316290" },
	{ "jormungandr", "rbxassetid://82965815324041", "rbxassetid://100081564378428" },
	{ "kraken", "rbxassetid://72953395319796", "rbxassetid://123983209132666" },
	{ "leedsichthys", "rbxassetid://79495878154301", "rbxassetid://77783332947952" },
	{ "lemon-shark", "rbxassetid://110597675612064", "rbxassetid://90371592940931" },
	{ "leopard-shark", "rbxassetid://83531751040832", "rbxassetid://114522407904119" },
	{ "leviathan", "rbxassetid://114985441692610", "rbxassetid://70673465338531" },
	{ "lionfish", "rbxassetid://118060039582266", "rbxassetid://110515625972877" },
	{ "lyngbakr", "rbxassetid://96739288983064", "rbxassetid://92754868634206" },
	{ "mako-shark", "rbxassetid://116727439990280", "rbxassetid://90981300777521" },
	{ "megalodon", "rbxassetid://107383669153050", "rbxassetid://82429851743812" },
	{ "mermaid", "rbxassetid://111589788049474", "rbxassetid://114475633225101" },
	{ "mini-sub", "rbxassetid://94725411449883", "rbxassetid://139555205713441" },
	{ "moby", "rbxassetid://120530290153962", "rbxassetid://111670618614510" },
	{ "nurse-shark", "rbxassetid://71460400785819", "rbxassetid://132319993466035" },
	{ "ocean-sunfish", "rbxassetid://124711632030866", "rbxassetid://131318285268878" },
	{ "orca", "rbxassetid://131560035920004", "rbxassetid://98629729788923" },
	{ "ptychodus", "rbxassetid://124363207449163", "rbxassetid://111347145449568" },
	{ "pufferfish", "rbxassetid://120843085075483", "rbxassetid://126788384875482" },
	{ "reef-fish", "rbxassetid://113613214474858", "rbxassetid://77468686870260" },
	{ "sand-tiger", "rbxassetid://78266896922380", "rbxassetid://118164602529126" },
	{ "sardine", "rbxassetid://120794037444061", "rbxassetid://131300887248986" },
	{ "sawshark", "rbxassetid://92209324262405", "rbxassetid://109749112312954" },
	{ "scp-1128", "rbxassetid://80535580321436", "rbxassetid://92023888535275" },
	{ "scp-169", "rbxassetid://138993256744327", "rbxassetid://106822608370860" },
	{ "scp-3000", "rbxassetid://123256064815980", "rbxassetid://108018204353667" },
	{ "scp-3700-1", "rbxassetid://89592672926850", "rbxassetid://123901041451157" },
	{ "scp-3700-2", "rbxassetid://139218385098859", "rbxassetid://81085488237200" },
	{ "sea-mine", "rbxassetid://82800812322090", "rbxassetid://71927773985528" },
	{ "sea-turtle", "rbxassetid://103939014690476", "rbxassetid://129852455346880" },
	{ "seagull", "rbxassetid://105798853104385", "rbxassetid://98624782226581" },
	{ "shark-brute", "rbxassetid://98562218367557", "rbxassetid://105260029426998" },
	{ "shark-cage", "rbxassetid://132291367902862", "rbxassetid://139214593090412" },
	{ "shrimp-swarm", "rbxassetid://117548904889811", "rbxassetid://78068499536781" },
	{ "siren", "rbxassetid://93366140761424", "rbxassetid://72295563570078" },
	{ "sixgill-shark", "rbxassetid://113961193279726", "rbxassetid://113612793769282" },
	{ "spiny-dogfish", "rbxassetid://73618652258313", "rbxassetid://124341627384490" },
	{ "squid", "rbxassetid://129234497510630", "rbxassetid://108437262230377" },
	{ "stingray", "rbxassetid://85244975752361", "rbxassetid://137189568336026" },
	{ "swell-shark", "rbxassetid://74376414446342", "rbxassetid://125219277088519" },
	{ "thresher-shark", "rbxassetid://93807113266537", "rbxassetid://135833181698949" },
	{ "tiger-shark", "rbxassetid://118012164815675", "rbxassetid://112095425353913" },
	{ "tuna", "rbxassetid://77051684213270", "rbxassetid://139509620587998" },
	{ "umibozu", "rbxassetid://96178444454608", "rbxassetid://116956834195163" },
	{ "volt-jelly", "rbxassetid://136204124038380", "rbxassetid://91668072656077" },
	{ "whale-shark", "rbxassetid://116749434269733", "rbxassetid://83201599604225" },
	{ "wobbegong", "rbxassetid://122640876204580", "rbxassetid://113822285261807" },
	{ "zebra-shark", "rbxassetid://114267042998021", "rbxassetid://119494567216059" },
}

camera.CameraType = Enum.CameraType.Scriptable
RunService:BindToRenderStep("BenchCamera", Enum.RenderPriority.Last.Value + 1, function()
	camera.CFrame = CFrame.lookAt(Vector3.new(0, 60, 0), Vector3.new(0, 0, -200))
end)

local results = { kinds = {}, collision = {}, notes = {} }

local function tags()
	local out = {}
	for _, tag in Enum.DeveloperMemoryTag:GetEnumItems() do
		local ok, mb = pcall(Stats.GetMemoryUsageMbForTag, Stats, tag)
		out[tag.Name] = if ok then mb else -1
	end
	out.Total = Stats:GetTotalMemoryUsageMb()
	return out
end

local function delta(a, b)
	local out = {}
	for key, mb in b do
		local d = mb - (a[key] or 0)
		if math.abs(d) >= 0.1 then
			out[key] = math.floor(d * 100 + 0.5) / 100
		end
	end
	return out
end

-- Makes `count` of something with `make(i, holder)`, in `parent`, and says what the tags did. `counted` is how many
-- instances that really made, where one call makes many.
local function kind(name, parent, count, make, counted)
	task.wait(2)
	local before = tags()
	local holder = Instance.new("Folder")
	holder.Name = "Bench"
	holder.Parent = parent
	for i = 1, count do
		make(i, holder)
		if i % 2000 == 0 then
			task.wait()
		end
	end
	task.wait(3)
	local made = tags()
	holder:Destroy()
	task.wait(3)
	local after = tags()
	local d = delta(before, made)
	local known = (d.Instances or 0)
		+ (d.BaseParts or 0)
		+ (d.GraphicsParts or 0)
		+ (d.GraphicsMeshParts or 0)
		+ (d.Gui or 0)
		+ (d.Signals or 0)
		+ (d.PhysicsParts or 0)
		+ (d.GraphicsSpatialHash or 0)
	local n = counted or count
	table.insert(results.kinds, {
		name = name,
		count = n,
		made = d,
		freed = delta(made, after),
		bytesEachByTags = math.floor(known * 1048576 / n + 0.5),
		bytesEachByTotal = math.floor((d.Total or 0) * 1048576 / n + 0.5),
	})
	player:SetAttribute("BenchProgress", name)
end

local function plain(className, set)
	return function(i, holder)
		local made = Instance.new(className)
		if set then
			set(made, i)
		end
		made.Parent = holder
	end
end

task.spawn(function()
	local ok, err = pcall(function()
		local away = function(part, i)
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
			part.Size = Vector3.new(1, 1, 1)
			part.CFrame = CFrame.new((i % 200) * 3 - 300, -30, -(i // 200) * 3 - 100)
		end
		local function under(className, parent)
			return function(_, holder)
				local part = Instance.new("Part")
				away(part, 1)
				part.Parent = holder
				for _ = 1, COUNT do
					Instance.new(className).Parent = part
				end
			end
		end
		kind("Folder, in ReplicatedStorage", ReplicatedStorage, COUNT, plain("Folder"))
		kind("CFrameValue, in ReplicatedStorage", ReplicatedStorage, COUNT, plain("CFrameValue"))
		kind("Attachment under one Part, in Workspace", workspace, 1, under("Attachment"), COUNT)
		kind("Bone under one Part, in Workspace", workspace, 1, under("Bone"), COUNT)
		kind("Bone under one Part, in ReplicatedStorage", ReplicatedStorage, 1, under("Bone"), COUNT)
		kind("Part, anchored, no collisions, in Workspace", workspace, COUNT, plain("Part", away))
		kind("Part, anchored, colliding, in Workspace", workspace, COUNT, plain("Part", function(part, i)
			away(part, i)
			part.CanCollide, part.CanQuery = true, true
		end))
		kind("Part, in ReplicatedStorage", ReplicatedStorage, COUNT, plain("Part", away))
		do
			local template = AssetService:CreateMeshPartAsync(Content.fromUri(MESHES[#MESHES][2]))
			away(template, 1)
			kind("MeshPart (one mesh), in Workspace", workspace, COUNT, function(i, holder)
				local copy = template:Clone()
				copy.CFrame = CFrame.new((i % 200) * 3 - 300, -30, -(i // 200) * 3 - 100)
				copy.Parent = holder
			end)
			kind("MeshPart (one mesh), in ReplicatedStorage", ReplicatedStorage, COUNT, function(_, holder)
				template:Clone().Parent = holder
			end)
			local withLook = template:Clone()
			Instance.new("Decal").Parent = withLook -- a child instance, as a fish has its SurfaceAppearance
			kind("MeshPart with a child, in Workspace", workspace, COUNT, function(i, holder)
				local copy = withLook:Clone()
				copy.CFrame = CFrame.new((i % 200) * 3 - 300, -30, -(i // 200) * 3 - 100)
				copy.Parent = holder
			end, COUNT * 2)
		end
		local gui = Instance.new("ScreenGui")
		gui.Name = "BenchGui"
		gui.Parent = player:WaitForChild("PlayerGui")
		kind("Frame, hidden, in a ScreenGui", gui, COUNT, plain("Frame", function(frame)
			frame.Visible = false
		end))
		kind("TextLabel, hidden", gui, COUNT, plain("TextLabel", function(label)
			label.Visible = false
			label.Text = "12"
		end))
		local function inFrame(className)
			return function(_, holder)
				local frame = Instance.new("Frame")
				frame.Visible = false
				frame.Parent = holder
				for _ = 1, COUNT do
					Instance.new(className).Parent = frame
				end
			end
		end
		kind("UICorner under one hidden Frame", gui, 1, inFrame("UICorner"), COUNT)
		kind("UIGradient under one hidden Frame", gui, 1, inFrame("UIGradient"), COUNT)
		kind("Frame with a UIStroke, hidden", gui, COUNT, function(_, holder)
			local frame = Instance.new("Frame")
			frame.Visible = false
			Instance.new("UIStroke").Parent = frame
			frame.Parent = holder
		end, COUNT * 2)
		gui:Destroy()

		-- Collision data: every creature mesh once, with the importer's Default against Box, twice over.
		for _, fidelity in
			{ Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Default, Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Default }
		do
			task.wait(2)
			local before = tags()
			local holder = Instance.new("Folder")
			holder.Name = "Collision" .. fidelity.Name
			holder.Parent = workspace
			local made, failed = 0, 0
			for i, def in MESHES do
				local okPart, part = pcall(function()
					return AssetService:CreateMeshPartAsync(Content.fromUri(def[2]), { CollisionFidelity = fidelity })
				end)
				if okPart and part then
					part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
					part.CFrame = CFrame.new((i % 10) * 30 - 150, -200, -(i // 10) * 30 - 200)
					part.Parent = holder
					made += 1
				else
					failed += 1
				end
			end
			task.wait(6)
			local after = tags()
			holder:Destroy()
			task.wait(4)
			local gone = tags()
			table.insert(results.collision, {
				fidelity = fidelity.Name,
				meshes = made,
				failed = failed,
				made = delta(before, after),
				freed = delta(after, gone),
			})
			player:SetAttribute("BenchProgress", "collision " .. fidelity.Name)
		end
	end)
	results.error = if ok then nil else tostring(err)
	results.done = true
	player:SetAttribute("BenchResult", HttpService:JSONEncode(results))
end)

return "started: instances"
