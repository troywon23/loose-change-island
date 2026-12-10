-- Q3-Q6: build a scene, make characters act, frame shots, and signal an outside capturer.
-- Run by: RobloxStudioBeta.exe --task RunScript --runScriptFile <this> --outputFile <log> --quitAfterExecution
-- Signalling: the output log is only written when the script ends, so the viewport itself is the signal.
-- A full-viewport magenta overlay means "changing shot"; when it disappears the capturer grabs a frame.
-- Portrait trick: the camera is rolled 90 degrees so a landscape viewport holds an upright 9:16 picture.

local T0 = os.clock()
local function log(...) print(string.format("[%6.2f]", os.clock() - T0), ...) end
local function try(label, fn)
	local ok, a, b = pcall(fn)
	if not ok then log("FAIL", label, "->", tostring(a)) end
	return ok, a, b
end

local Players = game:GetService("Players")
local AES = game:GetService("AvatarEditorService")
local Lighting = game:GetService("Lighting")
local cam = workspace.CurrentCamera

-- ---------- wait for the capturer to maximise the window ----------
local t = os.clock()
while cam.ViewportSize.X < 1200 and os.clock() - t < 20 do task.wait(0.1) end
task.wait(0.5)
log("viewport", cam.ViewportSize.X, cam.ViewportSize.Y)

-- ---------- magenta overlay (calibration + shot separator) ----------
local overlay = Instance.new("ScreenGui")
overlay.Name = "CalibOverlay"; overlay.IgnoreGuiInset = true; overlay.DisplayOrder = 1000000
local fill = Instance.new("Frame")
fill.Size = UDim2.fromScale(1, 1); fill.BackgroundColor3 = Color3.fromRGB(255, 0, 255); fill.BorderSizePixel = 0
fill.Parent = overlay
if not try("overlay in CoreGui", function() overlay.Parent = game:GetService("CoreGui") end) then
	overlay.Parent = game:GetService("StarterGui")
end
log("overlay parent", overlay.Parent and overlay.Parent.Name)
local function magenta(on) fill.Visible = on end
magenta(true)

-- ---------- Q3: scene ----------
for _, n in { "Baseplate", "SpawnLocation", "Stage" } do
	local x = workspace:FindFirstChild(n); if x then x:Destroy() end
end
local stage = Instance.new("Folder"); stage.Name = "Stage"; stage.Parent = workspace
local function part(name, size, cf, color)
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.Size = size; p.CFrame = cf; p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = stage
	return p
end
part("Floor", Vector3.new(16, 1, 30), CFrame.new(0, -0.5, 9), Color3.fromRGB(222, 200, 160))
part("BackWall", Vector3.new(16, 24, 1), CFrame.new(0, 12, -6.5), Color3.fromRGB(120, 190, 200))
part("LeftWall", Vector3.new(1, 24, 30), CFrame.new(-8.5, 12, 9), Color3.fromRGB(245, 170, 120))
part("RightWall", Vector3.new(1, 24, 30), CFrame.new(8.5, 12, 9), Color3.fromRGB(245, 215, 120))
try("lighting", function()
	Lighting.ClockTime = 13; Lighting.GlobalShadows = false; Lighting.Brightness = 2
	Lighting.Ambient = Color3.fromRGB(150, 150, 150); Lighting.OutdoorAmbient = Color3.fromRGB(150, 150, 150)
end)
log("scene parts built")

-- free catalogue items, found by script (read-only search, price 0, made by Roblox)
local function findFree(assetType, keyword)
	local ok, items = pcall(function()
		local p = CatalogSearchParams.new()
		p.AssetTypes = { assetType }; p.MaxPrice = 0; p.CreatorName = "Roblox"
		if keyword then p.SearchKeyword = keyword end
		return AES:SearchCatalog(p):GetCurrentPage()
	end)
	if not ok then log("FAIL catalog search", assetType.Name, "->", tostring(items)); return {} end
	local names = {}
	for i = 1, math.min(4, #items) do names[i] = items[i].Id .. ":" .. tostring(items[i].Name) .. ":price=" .. tostring(items[i].Price) end
	log("free", assetType.Name, #items, table.concat(names, " | "))
	return items
end
local hairs = findFree(Enum.AvatarAssetType.HairAccessory)
local shirts = findFree(Enum.AvatarAssetType.Shirt)
local pantses = findFree(Enum.AvatarAssetType.Pants)
local faces = findFree(Enum.AvatarAssetType.Face)
local dynHeads = findFree(Enum.AvatarAssetType.DynamicHead)

local function makeChar(name, o)
	local d = Instance.new("HumanoidDescription")
	d.HeadColor = o.skin; d.LeftArmColor = o.skin; d.RightArmColor = o.skin
	d.TorsoColor = o.top; d.LeftLegColor = o.bottom; d.RightLegColor = o.bottom
	if o.hair then d.HairAccessory = tostring(o.hair) end
	if o.shirt then d.Shirt = o.shirt end
	if o.pants then d.Pants = o.pants end
	if o.face then d.Face = o.face end
	if o.head then d.Head = o.head end
	if o.height then d.HeightScale = o.height end
	local ok, m = try("CreateHumanoidModelFromDescription " .. name, function()
		return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
	end)
	if not ok or not m then return nil end
	m.Name = name
	for _, p in m:GetDescendants() do if p:IsA("BasePart") then p.Anchored = (p.Name == "HumanoidRootPart") end end
	m.Parent = stage
	if o.scale then try("ScaleTo " .. name, function() m:ScaleTo(o.scale) end) end
	m:PivotTo(CFrame.new(o.pos) * CFrame.Angles(0, math.pi, 0)) -- face +Z, towards the camera
	local foot = m:FindFirstChild("LeftFoot")
	if foot then m:PivotTo(m:GetPivot() - Vector3.new(0, foot.Position.Y - foot.Size.Y / 2, 0)) end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end -- no floating name tag
	local _, size = m:GetBoundingBox()
	local head = m:FindFirstChild("Head")
	local kids = {}
	if head then for _, c in head:GetChildren() do table.insert(kids, c.ClassName .. ":" .. c.Name) end end
	local acc = {}
	for _, c in m:GetChildren() do
		if c:IsA("Accessory") or c:IsA("Shirt") or c:IsA("Pants") then table.insert(acc, c.ClassName .. ":" .. c.Name) end
	end
	log(name, "height", string.format("%.2f", size.Y), "head", head and head.ClassName, "headKids", table.concat(kids, ","),
		"wearing", table.concat(acc, ","))
	return m
end

-- New rigs come with physics joints (AnimationConstraint). Ask for the classic Motor6D joints and see if Studio obeys.
try("AvatarJointUpgrade=Disabled", function() game:GetService("StarterPlayer").AvatarJointUpgrade = Enum.AvatarJointUpgrade.Disabled end)

local function noLogo(items) -- rule: no Roblox logo in the picture
	for _, it in items do if not string.find(string.lower(it.Name or ""), "roblox") then log("chose", it.Id, it.Name); return it.Id end end
end
local boy = makeChar("Boy", {
	skin = Color3.fromRGB(234, 184, 146), top = Color3.fromRGB(220, 60, 60), bottom = Color3.fromRGB(40, 70, 160),
	hair = hairs[1] and hairs[1].Id, height = 0.5, pos = Vector3.new(-1.3, 3, 0),
})
local man = makeChar("Man", {
	skin = Color3.fromRGB(141, 85, 36), top = Color3.fromRGB(60, 140, 80), bottom = Color3.fromRGB(70, 70, 70),
	shirt = noLogo(shirts), pants = pantses[1] and pantses[1].Id, pos = Vector3.new(1.5, 3, 0),
})
if boy then
	local h = boy:FindFirstChildOfClass("Humanoid")
	local hs = h and h:FindFirstChild("BodyHeightScale")
	local _, bs = boy:GetBoundingBox()
	log("Boy asked HumanoidDescription.HeightScale 0.5; BodyHeightScale value =", hs and hs.Value, "; built height", string.format("%.2f", bs.Y))
end

-- ---------- Q4: faces ----------
-- Method C (ours): draw the face with UI shapes on a SurfaceGui. No assets at all.
local BLACK, WHITE, RED = Color3.new(0, 0, 0), Color3.new(1, 1, 1), Color3.fromRGB(150, 30, 30)
local function F(parent, x, y, w, h, color, rot, round)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5); f.Position = UDim2.fromScale(x, y); f.Size = UDim2.fromScale(w, h)
	f.BackgroundColor3 = color; f.BorderSizePixel = 0; f.Rotation = rot or 0
	if round then local c = Instance.new("UICorner"); c.CornerRadius = UDim.new(0.5, 0); c.Parent = f end
	f.Parent = parent
	return f
end
local function halfDisc(parent, x, y, w, h, color, lowerHalf)
	local clip = F(parent, x, y, w, h, color); clip.BackgroundTransparency = 1; clip.ClipsDescendants = true
	local d = F(clip, 0.5, lowerHalf and 0 or 1, 1, 2, color, 0, true)
	return clip, d
end
local EXPR = {
	happy = function(g)
		F(g, 0.32, 0.40, 0.10, 0.17, BLACK, 0, true); F(g, 0.68, 0.40, 0.10, 0.17, BLACK, 0, true)
		halfDisc(g, 0.5, 0.70, 0.42, 0.16, RED, true)
	end,
	shocked = function(g)
		for _, x in { 0.31, 0.69 } do
			F(g, x, 0.40, 0.20, 0.24, BLACK, 0, true); F(g, x, 0.40, 0.15, 0.19, WHITE, 0, true); F(g, x, 0.41, 0.06, 0.07, BLACK, 0, true)
		end
		F(g, 0.31, 0.20, 0.18, 0.035, BLACK, -12); F(g, 0.69, 0.20, 0.18, 0.035, BLACK, 12)
		F(g, 0.5, 0.76, 0.17, 0.22, BLACK, 0, true)
	end,
	bored = function(g)
		for _, x in { 0.32, 0.68 } do F(g, x, 0.40, 0.17, 0.04, BLACK); F(g, x, 0.45, 0.07, 0.08, BLACK, 0, true) end
		F(g, 0.52, 0.72, 0.24, 0.035, BLACK)
	end,
	angry = function(g)
		F(g, 0.32, 0.42, 0.10, 0.14, BLACK, 0, true); F(g, 0.68, 0.42, 0.10, 0.14, BLACK, 0, true)
		F(g, 0.32, 0.27, 0.20, 0.04, BLACK, 22); F(g, 0.68, 0.27, 0.20, 0.04, BLACK, -22)
		halfDisc(g, 0.5, 0.74, 0.30, 0.09, BLACK, false)
	end,
}
local function setFace(model, expr)
	local head = model and model:FindFirstChild("Head"); if not head then return end
	for _, c in head:GetChildren() do
		if c:IsA("Decal") then c.Transparency = 1 end
		if c.Name == "DrawnFace" then c:Destroy() end
	end
	local g = Instance.new("SurfaceGui")
	g.Name = "DrawnFace"; g.Face = Enum.NormalId.Front; g.LightInfluence = 1
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 300
	g.Parent = head
	EXPR[expr](g)
end

-- Method B (main): the animated head's FaceControls, set directly by script.
local FC = {
	neutral = {},
	happy = { LeftLipCornerPuller = 1, RightLipCornerPuller = 1, JawDrop = 0.35 },
	shocked = { JawDrop = 1, Funneler = 0.6, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1 },
	bored = { LeftEyeClosed = 0.55, RightEyeClosed = 0.55, LipPresser = 0.5 },
	angry = { LeftLipCornerDown = 1, RightLipCornerDown = 1, LeftEyeClosed = 0.35, RightEyeClosed = 0.35, LeftBrowLowerer = 1, RightBrowLowerer = 1 },
}
local function face(model, name)
	local fc = model and model:FindFirstChildWhichIsA("FaceControls", true); if not fc then return end
	for _, preset in FC do for k in preset do pcall(function() fc[k] = 0 end) end end
	for k, v in FC[name] do try("FaceControls." .. k, function() fc[k] = v end) end
end

-- Method A: classic face decal. Report what is on the head and whether its texture can be swapped.
local decalInfo = "no Decal on head"
if man and man:FindFirstChild("Head") then
	local dcl = man.Head:FindFirstChildOfClass("Decal")
	if dcl then
		local before = dcl.Texture
		local ok = pcall(function() dcl.Texture = "rbxasset://textures/face.png" end)
		decalInfo = "Decal '" .. dcl.Name .. "' texture was " .. before .. "; swap to rbxasset://textures/face.png ok=" .. tostring(ok)
	end
end
log("METHOD A decal on a fresh rig:", decalInfo)

-- a third rig, outside the room, for tests that would spoil the main pair
log("free dynamic heads found by search:", #dynHeads, "free classic faces:", #faces)
local dyn = makeChar("TestRig", {
	skin = Color3.fromRGB(255, 220, 177), top = Color3.fromRGB(130, 80, 180), bottom = Color3.fromRGB(30, 30, 30),
	pos = Vector3.new(40, 3, 0),
})
if dyn and dyn:FindFirstChild("Head") then
	log("default head: FaceControls present =", dyn:FindFirstChildWhichIsA("FaceControls", true) ~= nil, "MeshId", dyn.Head.MeshId, "TextureID", dyn.Head.TextureID)
end

-- ---------- Q4: pose, animation, turn, sign ----------
-- Fresh rigs render in a T-pose in edit mode: their joints are AnimationConstraints, which only move when
-- physics runs. So bodies are posed by starting Studio's Run mode and playing Roblox's built-in animations,
-- frozen at a chosen moment.
local function hand(m) local h = m and m:FindFirstChild("RightHand"); return h and h.Position.Y or 0 end
local ANIM = { idle = 507766388, wave = 507770239, point = 507770453, cheer = 507770677 }
local function pose(m, name, freezeAt)
	local hum = m and m:FindFirstChildOfClass("Humanoid"); if not hum then return end
	try("animation " .. name, function()
		local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
		local a = Instance.new("Animation"); a.AnimationId = "rbxassetid://" .. ANIM[name]
		local tr = animator:LoadAnimation(a)
		tr.Priority = name == "idle" and Enum.AnimationPriority.Idle or Enum.AnimationPriority.Action
		tr:Play(0)
		if freezeAt then
			local t = os.clock()
			while tr.Length == 0 and os.clock() - t < 3 do task.wait(0.05) end
			tr.TimePosition = freezeAt; tr:AdjustSpeed(0)
		end
		log("ANIM", m.Name, name, "length", string.format("%.2f", tr.Length), "frozen at", freezeAt)
	end)
end

local function sign(name, text, size, cf, bg)
	local p = part(name, size, cf, bg)
	local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Back; g.LightInfluence = 0
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 200; g.Parent = p
	local l = Instance.new("TextLabel"); l.Size = UDim2.fromScale(1, 1); l.BackgroundTransparency = 1
	l.Text = text; l.TextScaled = true; l.Font = Enum.Font.GothamBlack; l.TextColor3 = BLACK; l.Parent = g
	return p
end
part("Pedestal", Vector3.new(2.4, 2.2, 2), CFrame.new(-4.6, 1.1, 1), Color3.fromRGB(250, 250, 250))
part("ShoeBox", Vector3.new(2, 0.9, 1.3), CFrame.new(-4.6, 2.65, 1), Color3.fromRGB(230, 120, 40))
sign("PriceLabel", "$2,400", Vector3.new(2.2, 1, 0.15), CFrame.new(-4.6, 3.7, 0.9), Color3.fromRGB(255, 240, 90))
local manHead = man and man:FindFirstChild("Head")
if manHead then
	sign("ManLabel", "$3", Vector3.new(1.3, 0.9, 0.15), CFrame.new(manHead.Position + Vector3.new(0, 1.5, 0)), WHITE)
end
log("signs built")

local RunService = game:GetService("RunService")
local y0 = hand(dyn)
try("RunService:Run()", function() RunService:Run() end)
task.wait(0.5)
log("RUN mode: IsRunning", RunService:IsRunning(), "IsEdit", RunService:IsEdit())
pose(boy, "idle"); pose(man, "idle"); pose(dyn, "idle")
task.wait(1)

-- Child size. Model:ScaleTo(0.7) left the rig stuck in a T-pose with broken legs once animated, and
-- HumanoidDescription.HeightScale is clamped near 0.9, so write the Humanoid's scale values directly.
local function ground(m)
	local low = math.huge
	for _, n in { "LeftFoot", "RightFoot" } do local f = m:FindFirstChild(n); if f then low = math.min(low, f.Position.Y - f.Size.Y / 2) end end
	if low < math.huge then m:PivotTo(m:GetPivot() - Vector3.new(0, low, 0)) end
end
if boy then
	local hum = boy:FindFirstChildOfClass("Humanoid")
	for name, v in { BodyHeightScale = 0.62, BodyWidthScale = 0.72, BodyDepthScale = 0.72, HeadScale = 1.0 } do
		local nv = hum:FindFirstChild(name); if nv then nv.Value = v else log("no", name) end
	end
	task.wait(0.6)
	ground(boy)
	local _, bs = boy:GetBoundingBox()
	log("Boy after Humanoid scale values (height 0.62, width 0.72): height", string.format("%.2f", bs.Y))
end
for _, p in stage:GetDescendants() do if p:IsA("BasePart") then p.Locked = true end end -- locked parts get no hover outline
task.wait(0.3)
log("after idle animation: TestRig hand Y", string.format("%.2f -> %.2f", y0, hand(dyn)))

-- ---------- Q5/Q6: shots ----------
local shots = {}
local function shot(name, pos, target, portraitVFov, setup)
	magenta(true)
	if setup then setup() end
	local vp = cam.ViewportSize
	local cropH = math.min(vp.Y, vp.X * 9 / 16) -- capturer keeps a centred 16:9 block, later turned upright
	local hHalf = math.atan(math.tan(math.rad(portraitVFov) / 2) * 9 / 16)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = math.deg(2 * math.atan(math.tan(hHalf) * vp.Y / cropH))
	cam.CFrame = CFrame.lookAt(pos, target) * CFrame.Angles(0, 0, math.rad(90))
	cam.Focus = CFrame.new(target)
	task.wait(0.8)
	magenta(false)
	table.insert(shots, name)
	log("SHOT", #shots, name, "screenFov", string.format("%.1f", cam.FieldOfView))
	task.wait(1.6)
end

task.wait(1.2) -- let the capturer see magenta and measure the viewport rectangle
local boyHead = boy and boy.Head.Position or Vector3.new(-1.3, 3.3, 0)
local manHeadPos = manHead and manHead.Position or Vector3.new(1.5, 4.8, 0)
face(boy, "happy"); face(man, "bored")

shot("wide-shop", Vector3.new(-0.5, 5, 21), Vector3.new(-0.5, 4.6, 0), 60)
shot("two-shot", Vector3.new(0.1, 3.4, 10.5), Vector3.new(0.1, 3.3, 0), 50)
shot("closeup-boy-happy", boyHead + Vector3.new(0.2, 0.1, 4.2), boyHead, 30)
shot("closeup-boy-shocked", boyHead + Vector3.new(0.2, 0.1, 4.2), boyHead, 30, function() face(boy, "shocked") end)
shot("closeup-boy-angry", boyHead + Vector3.new(0.2, 0.1, 4.2), boyHead, 30, function() face(boy, "angry") end)
shot("closeup-man-bored", manHeadPos + Vector3.new(-0.2, 0.4, 5), manHeadPos + Vector3.new(0, 0.5, 0), 34)
shot("sign-price-label", Vector3.new(-3.6, 3.2, 8.5), Vector3.new(-3.6, 2.9, 0.5), 40, function() face(boy, "shocked") end)
shot("two-shot-acting", Vector3.new(0.1, 3.4, 10.5), Vector3.new(0.1, 3.3, 0), 50, function()
	if boy then pose(boy, "wave", 0.6); boy:PivotTo(boy:GetPivot() * CFrame.Angles(0, math.rad(35), 0)) end
	if man then man:PivotTo(man:GetPivot() * CFrame.Angles(0, math.rad(-40), 0)) end
end)
if dyn and dyn:FindFirstChild("Head") then
	local hp = dyn.Head.Position
	local body = Vector3.new(hp.X, 2.9, hp.Z)
	shot("test-cheer-animation", body + Vector3.new(0, 0.3, 11), body, 50, function() pose(dyn, "cheer", 0.5) end)
	shot("test-decal-on-head", hp + Vector3.new(0, 0.1, 4.5), hp, 30, function()
		local d = Instance.new("Decal"); d.Name = "face"; d.Face = Enum.NormalId.Front
		d.Texture = "rbxasset://textures/face.png"; d.Parent = dyn.Head
	end)
	shot("test-drawn-face", hp + Vector3.new(0, 0.1, 4.5), hp, 30, function()
		dyn.Head.TextureID = "" -- blank the built-in face so only our shapes show
		setFace(dyn, "shocked")
	end)
end

magenta(true); task.wait(0.5)
overlay:Destroy()
log("SHOTS " .. table.concat(shots, ","))
log("DONE")
