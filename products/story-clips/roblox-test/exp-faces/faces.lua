-- Face vocabulary survey: which FaceControls properties visibly change the free default head,
-- plus hybrid presets (FaceControls for eyes and mouth, drawn shapes for eyebrows and eyelids).
-- Run with: capture.ps1 -Script faces.lua -TimeoutSec 240
-- Every still carries its own name on a sign above the head.

local T0 = os.clock()
local function log(...) print(string.format("[%6.2f]", os.clock() - T0), ...) end
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local cam = workspace.CurrentCamera

local t = os.clock()
while cam.ViewportSize.X < 1200 and os.clock() - t < 20 do task.wait(0.1) end
task.wait(0.5)

local overlay = Instance.new("ScreenGui")
overlay.IgnoreGuiInset = true; overlay.DisplayOrder = 1000000
local fill = Instance.new("Frame")
fill.Size = UDim2.fromScale(1, 1); fill.BackgroundColor3 = Color3.fromRGB(255, 0, 255); fill.BorderSizePixel = 0
fill.Parent = overlay
overlay.Parent = game:GetService("CoreGui")

for _, n in { "Baseplate", "SpawnLocation" } do local x = workspace:FindFirstChild(n); if x then x:Destroy() end end
local function part(size, cf, color)
	local p = Instance.new("Part")
	p.Anchored = true; p.Locked = true; p.Size = size; p.CFrame = cf; p.Color = color
	p.Material = Enum.Material.SmoothPlastic; p.Parent = workspace
	return p
end
part(Vector3.new(30, 1, 30), CFrame.new(0, -0.5, 0), Color3.fromRGB(222, 200, 160))
part(Vector3.new(30, 24, 1), CFrame.new(0, 12, -6), Color3.fromRGB(120, 190, 200))
Lighting.ClockTime = 13; Lighting.GlobalShadows = false; Lighting.Brightness = 2
Lighting.Ambient = Color3.fromRGB(150, 150, 150); Lighting.OutdoorAmbient = Color3.fromRGB(150, 150, 150)

local SKIN = Color3.fromRGB(234, 184, 146)
local d = Instance.new("HumanoidDescription")
d.HeadColor = SKIN; d.LeftArmColor = SKIN; d.RightArmColor = SKIN
d.TorsoColor = Color3.fromRGB(60, 140, 80); d.LeftLegColor = Color3.fromRGB(70, 70, 70); d.RightLegColor = Color3.fromRGB(70, 70, 70)
local rig = Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
rig.Name = "FaceRig"
for _, p in rig:GetDescendants() do
	if p:IsA("BasePart") then p.Anchored = (p.Name == "HumanoidRootPart"); p.Locked = true end
end
local hum = rig:FindFirstChildOfClass("Humanoid")
hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
rig.Parent = workspace
rig:PivotTo(CFrame.new(0, 3, 0) * CFrame.Angles(0, math.pi, 0))
local foot = rig.LeftFoot
rig:PivotTo(rig:GetPivot() - Vector3.new(0, foot.Position.Y - foot.Size.Y / 2, 0))
local head = rig.Head
local fc = rig:FindFirstChildWhichIsA("FaceControls", true)
log("FaceControls found", fc ~= nil)

RunService:Run(); task.wait(0.5)
local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://507766388"
local idle = animator:LoadAnimation(a); idle:Play(0)
t = os.clock(); while idle.Length == 0 and os.clock() - t < 3 do task.wait(0.05) end
idle.TimePosition = 0; idle:AdjustSpeed(0) -- hold still so stills can be compared pixel for pixel
task.wait(0.6)

local hp = head.Position
local signPart = part(Vector3.new(1.3, 0.36, 0.05), CFrame.new(hp + Vector3.new(0, 0.98, 0)), Color3.new(1, 1, 1))
local sg = Instance.new("SurfaceGui"); sg.Face = Enum.NormalId.Back; sg.LightInfluence = 0
sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; sg.PixelsPerStud = 300; sg.Parent = signPart
local label = Instance.new("TextLabel"); label.Size = UDim2.fromScale(1, 1); label.BackgroundTransparency = 1
label.TextScaled = true; label.Font = Enum.Font.GothamBold; label.TextColor3 = Color3.new(0, 0, 0); label.Parent = sg

local SINGLE = { "ChinRaiser", "ChinRaiserUpperLip", "Corrugator", "EyesLookDown", "EyesLookLeft", "EyesLookRight", "EyesLookUp",
	"FlatPucker", "Funneler", "JawDrop", "JawLeft", "JawRight", "LipPresser", "LipsTogether", "LowerLipSuck", "MouthLeft",
	"MouthRight", "Pucker", "TongueDown", "TongueOut", "TongueUp", "UpperLipSuck" }
local PAIRED = { "BrowLowerer", "CheekPuff", "CheekRaiser", "Dimpler", "EyeClosed", "EyeUpperLidRaiser", "InnerBrowRaiser",
	"LipCornerDown", "LipCornerPuller", "LipStretcher", "LowerLipDepressor", "NoseWrinkler", "OuterBrowRaiser", "UpperLipRaiser" }
local ALL = {}
for _, n in SINGLE do table.insert(ALL, n) end
for _, n in PAIRED do table.insert(ALL, "Left" .. n); table.insert(ALL, "Right" .. n) end
local function reset() for _, n in ALL do pcall(function() fc[n] = 0 end) end end
local function set(props)
	for k, v in props do
		local ok, err = pcall(function() fc[k] = v end)
		if not ok then log("FAIL set", k, tostring(err)) end
	end
end

-- drawn shapes on the front of the head, on top of the built-in face. Canvas runs 0..1 across the head.
-- Measured from earlier stills: the built-in eyes sit near (0.40, 0.28) and (0.60, 0.28), the mouth near y = 0.80.
local BROW = Color3.fromRGB(40, 30, 25)
local function drawn(items)
	local old = head:FindFirstChild("Overlay"); if old then old:Destroy() end
	if not items then return end
	local g = Instance.new("SurfaceGui")
	g.Name = "Overlay"; g.Face = Enum.NormalId.Front; g.LightInfluence = 1
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 300; g.Parent = head
	for _, it in items do
		local f = Instance.new("Frame")
		f.AnchorPoint = Vector2.new(0.5, 0.5); f.Position = UDim2.fromScale(it[1], it[2]); f.Size = UDim2.fromScale(it[3], it[4])
		f.BackgroundColor3 = it[5]; f.BorderSizePixel = 0; f.Rotation = it[6] or 0; f.Parent = g
	end
end
local function brows(y, rot) return { { 0.40, y, 0.13, 0.032, BROW, rot }, { 0.60, y, 0.13, 0.032, BROW, -rot } } end

local shots = {}
local function shot(name, setup)
	fill.Visible = true
	reset(); drawn(nil)
	if setup then setup() end
	label.Text = name
	local vp = cam.ViewportSize
	local cropH = math.min(vp.Y, vp.X * 9 / 16)
	local hHalf = math.atan(math.tan(math.rad(30) / 2) * 9 / 16)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = math.deg(2 * math.atan(math.tan(hHalf) * vp.Y / cropH))
	local target = hp + Vector3.new(0, 0.12, 0)
	cam.CFrame = CFrame.lookAt(target + Vector3.new(0, 0, 4.6), target) * CFrame.Angles(0, 0, math.rad(90))
	cam.Focus = CFrame.new(target)
	task.wait(0.45)
	fill.Visible = false
	table.insert(shots, name)
	task.wait(1.0)
end

task.wait(1.2)
shot("neutral")
for _, n in SINGLE do shot(n, function() set({ [n] = 1 }) end) end
for _, n in PAIRED do shot("Both" .. n, function() set({ ["Left" .. n] = 1, ["Right" .. n] = 1 }) end) end

shot("preset-happy", function() set({ LeftLipCornerPuller = 1, RightLipCornerPuller = 1, JawDrop = 0.35 }) end)
shot("preset-shocked", function()
	set({ JawDrop = 1, Funneler = 0.6, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1 })
	drawn(brows(0.12, -10))
end)
shot("preset-angry", function()
	set({ LeftLipCornerDown = 1, RightLipCornerDown = 1 })
	drawn(brows(0.17, 22))
end)
shot("preset-sad", function()
	set({ LeftLipCornerDown = 1, RightLipCornerDown = 1 })
	drawn(brows(0.15, -18))
end)
shot("preset-bored", function()
	local items = brows(0.165, 0)
	table.insert(items, { 0.40, 0.225, 0.11, 0.09, SKIN, 0 }); table.insert(items, { 0.60, 0.225, 0.11, 0.09, SKIN, 0 })
	drawn(items)
end)
shot("preset-smug", function()
	set({ LeftLipCornerPuller = 1 })
	drawn({ { 0.40, 0.13, 0.13, 0.032, BROW, -12 }, { 0.60, 0.17, 0.13, 0.032, BROW, 0 } })
end)
shot("preset-eyes-closed", function() set({ LeftEyeClosed = 1, RightEyeClosed = 1 }) end)
shot("preset-wink", function() set({ LeftEyeClosed = 1, LeftLipCornerPuller = 1, RightLipCornerPuller = 1 }) end)

fill.Visible = true; task.wait(0.5)
overlay:Destroy()
log("SHOTS " .. table.concat(shots, ","))
log("DONE")
