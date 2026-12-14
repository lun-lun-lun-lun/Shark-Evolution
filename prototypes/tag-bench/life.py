"""Does a particle with Lifetime 100000 really live that long? Six emitters in a row, each
emitting one particle 10 s after the one before, then one shot: at that moment their ages are
about 55, 45, 35, 25, 15 and 5 s. A seventh, frozen with TimeScale 0, was emitted first."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import studio as S  # noqa: E402

BUILD = r"""
local old = workspace:FindFirstChild("TagBenchLife")
if old then old:Destroy() end
local root = Instance.new("Folder")
root.Name = "TagBenchLife"
root.Parent = workspace
local CAM = CFrame.lookAt(Vector3.new(0, 500, 0), Vector3.new(0, 500, -100))
for k = 1, 7 do
	local p = Instance.new("Part")
	p.Name = "E" .. k
	p.Size = Vector3.new(1, 1, 1)
	p.Anchored = true
	p.Color = if k == 7 then Color3.fromRGB(80, 160, 255) else Color3.fromRGB(255, 120, 60)
	p.CFrame = CFrame.new(CAM * Vector3.new(-21 + (k - 1) * 7, -4, -40))
	p.Parent = root
	local a = Instance.new("Attachment")
	a.Position = Vector3.new(0, 3, 0)
	a.Parent = p
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/tagbench/megalodon_square.png"
	e.Size = NumberSequence.new(5)
	e.Speed = NumberRange.new(0)
	e.Rate = 0
	e.LightInfluence = 0
	e.LockedToPart = true
	e.Lifetime = NumberRange.new(100000)
	e.Parent = a
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(120, 30)
	bb.StudsOffsetWorldSpace = Vector3.new(0, -1.5, 0)
	bb.AlwaysOnTop = true
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextSize = 18
	t.Font = Enum.Font.GothamBold
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0
	t.Text = if k == 7 then "frozen" else ("#" .. k)
	t.Parent = bb
	bb.Parent = p
end
local frozen = root.E7.Attachment.ParticleEmitter
frozen:Emit(1)
frozen.TimeScale = 0
return "built"
"""

with S.Studio("TagBench") as s:
    print(s.run(BUILD, "Edit"), flush=True)
    start = time.time()
    for k in range(1, 7):
        s.run('workspace.TagBenchLife.E%d.Attachment.ParticleEmitter:Emit(1) return "ok"' % k, "Edit")
        print("emitted #%d at %.1f s" % (k, time.time() - start), flush=True)
        if k < 6:
            time.sleep(10 - ((time.time() - start) % 10))
    time.sleep(5)
    print("shot at %.1f s" % (time.time() - start), flush=True)
    s.shot(os.path.join(HERE, "shots", "lifetime.png"), [0, 500, 0], [0, 500, -100])
    s.run('workspace.TagBenchLife:Destroy() return "ok"', "Edit")
