--!strict
-- Spec: wiki/systems/ui.md (Every input answers: Rewards fly home)
-- Things that fly across the HUD into where they're kept, as the mockup's `fly` and as phone games show a reward
-- arriving: cash earned flies from where it was earned (a sale, a finished quest) into the cash counter, a few coins at
-- a time, and an item bought flies from its shop card into the Backpack. Each flies on a curve that lifts towards the
-- middle, swelling as it leaves (0.4 to 1.1 of its size, appearing) and shrinking as it lands (to 0.5), the next one a
-- moment after the last; the caller hears each landing (a coin's tink, the counter's bump). Nothing flies with reduce
-- motion. They're a handful of images for under a second, in the HUD's root over everything (ZIndex 96).

local TweenService = game:GetService("TweenService")

local Theme = require(script.Parent.Theme)

local Flyers = {}

local root: Frame? = nil
local rng = Random.new()

-- Built again with the HUD: where flyers fly.
function Flyers.mount(hudRoot: Frame)
	root = hudRoot
end

-- The middle of `g`, in the HUD root's own pixels.
function Flyers.centreOf(g: GuiObject): Vector2
	local r = root
	if not r then
		return Vector2.zero
	end
	local k = math.max(Theme.scale, 1e-3)
	return (g.AbsolutePosition + g.AbsoluteSize / 2 - r.AbsolutePosition) / k
end

-- `n` copies of `icon`, `size` pixels, fly from `from` (the root's pixels) into the middle of `to`. `land(i)` is called
-- as the i-th arrives and `done()` after the last. With reduce motion, or nothing to fly into, `done` comes at once.
function Flyers.fly(
	from: Vector2,
	to: GuiObject,
	n: number,
	icon: string,
	size: number,
	land: ((number) -> ())?,
	done: (() -> ())?
)
	local r = root
	if not r or Theme.reduce or not to.Parent or n <= 0 then
		if done then
			done()
		end
		return
	end
	local goal = Flyers.centreOf(to)
	local left = n
	for i = 1, n do
		local f = Theme.icon(r, "Flyer", icon, UDim2.fromOffset(size, size))
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.ZIndex = 96
		f.ImageTransparency = 1
		-- from near the start, over a point a third of the way along, lifted 20 to 70 px and swung up to 60 either way
		local s = from + Vector2.new(rng:NextNumber(-14, 14), rng:NextNumber(-14, 14))
		local m = Vector2.new(
			s.X + (goal.X - s.X) * 0.35 + rng:NextNumber(-60, 60),
			math.min(s.Y, goal.Y) - rng:NextNumber(20, 70)
		)
		f.Position = UDim2.fromOffset(s.X, s.Y)
		local grow = Instance.new("UIScale")
		grow.Scale = 0.4
		-- no words under it: TextHold has nothing to fit as it swells and shrinks, and isn't asked each frame of its flight
		grow:SetAttribute("HoldAt", 1)
		grow.Parent = f
		local t = Instance.new("NumberValue")
		t.Changed:Connect(function(v: number)
			local a = 1 - v
			local p = s * (a * a) + m * (2 * a * v) + goal * (v * v)
			f.Position = UDim2.fromOffset(p.X, p.Y)
			if v < 0.45 then
				local u = v / 0.45
				grow.Scale = 0.4 + 0.7 * u
				f.ImageTransparency = 1 - u
			else
				local u = (v - 0.45) / 0.55
				grow.Scale = 1.1 - 0.6 * u
				f.ImageTransparency = 0.1 * u
			end
		end)
		local tween = TweenService:Create(
			t,
			TweenInfo.new(
				0.64 + (i - 1) * 0.05,
				Enum.EasingStyle.Sine,
				Enum.EasingDirection.InOut,
				0,
				false,
				(i - 1) * 0.04
			),
			{ Value = 1 }
		)
		tween.Completed:Connect(function()
			f:Destroy()
			t:Destroy()
			if land then
				land(i)
			end
			left -= 1
			if left == 0 and done then
				done()
			end
		end)
		tween:Play()
	end
end

-- Words that rise a little from under `g` and fade, as "-$120" under the cash counter when it's spent (the mockup's
-- popText).
function Flyers.say(g: GuiObject, text: string, colour: Color3)
	local r = root
	if not r or not g.Parent then
		return
	end
	local at = Flyers.centreOf(g) + Vector2.new(0, g.AbsoluteSize.Y / math.max(Theme.scale, 1e-3) / 2 + 12)
	local label = Theme.text(r, "Said", text, 13, true, colour, 1.5)
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, Theme.fs(13) + 4)
	label.Position = UDim2.fromOffset(at.X, at.Y)
	label.ZIndex = 96
	if Theme.reduce then
		task.delay(0.9, function()
			label:Destroy()
		end)
		return
	end
	local line = label:FindFirstChildOfClass("UIStroke")
	local info = TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	TweenService:Create(label, info, { Position = UDim2.fromOffset(at.X, at.Y + 10), TextTransparency = 1 }):Play()
	if line then
		TweenService:Create(line, info, { Transparency = 1 }):Play()
	end
	task.delay(0.95, function()
		label:Destroy()
	end)
end

return Flyers
