--!strict
-- PluginMain.server.luau: SchemaForge — Tag & Attribute Studio

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Selection = game:GetService("Selection")

local SchemaCore = require(script:WaitForChild("SchemaCore"))

local SETTINGS_KEY = "SchemaForge_Schemas_v1"
local SCAN_ROOTS = {
	game:GetService("Workspace"),
	ReplicatedStorage,
	game:GetService("ServerStorage"),
	game:GetService("StarterGui"),
	game:GetService("StarterPack"),
}

local toolbar = plugin:CreateToolbar("SchemaForge")
local toggleButton = toolbar:CreateButton(
	"SchemaForge",
	"Audit CollectionService tag schemas, migrate ValueObjects to Attributes, and export Luau types",
	"rbxassetid://6031280882"
)

local widgetInfo = DockWidgetPluginGuiInfo.new(
	Enum.InitialDockState.Right,
	false,
	false,
	360,
	520,
	280,
	320
)
local widget = plugin:CreateDockWidgetPluginGui("SchemaForgeWidget", widgetInfo)
widget.Title = "SchemaForge — Tag & Attribute Studio"

-- Serialization helpers (Attributes -> JSON-safe settings)
local function encodeValue(val: any): { kind: string, value: any }
	local k = typeof(val)
	if k == "Color3" then
		return { kind = "Color3", value = { val.R, val.G, val.B } }
	elseif k == "Vector3" then
		return { kind = "Vector3", value = { val.X, val.Y, val.Z } }
	elseif k == "UDim2" then
		return { kind = "UDim2", value = { val.X.Scale, val.X.Offset, val.Y.Scale, val.Y.Offset } }
	elseif k == "CFrame" then
		return { kind = "CFrame", value = { val:GetComponents() } }
	end
	return { kind = k, value = val }
end

local function decodeValue(entry: { kind: string, value: any }): any
	local k, v = entry.kind, entry.value
	if k == "Color3" and type(v) == "table" then
		return Color3.new(v[1] or 1, v[2] or 1, v[3] or 1)
	elseif k == "Vector3" and type(v) == "table" then
		return Vector3.new(v[1] or 0, v[2] or 0, v[3] or 0)
	elseif k == "UDim2" and type(v) == "table" then
		return UDim2.new(v[1] or 0, v[2] or 0, v[3] or 0, v[4] or 0)
	elseif k == "CFrame" and type(v) == "table" then
		return CFrame.new(table.unpack(v))
	end
	return v
end

local schemas: { [string]: SchemaCore.TagSchema } = {}

local function saveSchemas()
	local serialized = {}
	for tag, sc in pairs(schemas) do
		local fieldsOut = {}
		for _, f in ipairs(sc.fields) do
			table.insert(fieldsOut, {
				name = f.name,
				kind = f.kind,
				required = f.required,
				minValue = f.minValue,
				maxValue = f.maxValue,
				defaultEncoded = encodeValue(f.defaultValue),
			})
		end
		serialized[tag] = { tag = tag, fields = fieldsOut }
	end
	plugin:SetSetting(SETTINGS_KEY, HttpService:JSONEncode(serialized))
end

local function loadSchemas()
	local raw = plugin:GetSetting(SETTINGS_KEY)
	if type(raw) ~= "string" or raw == "" then
		return
	end
	local ok, parsed = pcall(function()
		return HttpService:JSONDecode(raw)
	end)
	if not ok or type(parsed) ~= "table" then
		return
	end
	for tag, sc in pairs(parsed) do
		local fields = {}
		for _, f in ipairs(sc.fields or {}) do
			table.insert(fields, {
				name = f.name,
				kind = f.kind,
				required = f.required,
				minValue = f.minValue,
				maxValue = f.maxValue,
				defaultValue = decodeValue(f.defaultEncoded or { kind = f.kind, value = nil }),
			})
		end
		schemas[tag] = { tag = tag, fields = fields }
	end
end

loadSchemas()

local function isUnderScanRoots(inst: Instance): boolean
	for _, root in ipairs(SCAN_ROOTS) do
		if inst == root or inst:IsDescendantOf(root) then
			return true
		end
	end
	return false
end

local function runAudit(): { SchemaCore.Issue }
	local allIssues: { SchemaCore.Issue } = {}
	for _, schema in pairs(schemas) do
		for _, inst in ipairs(CollectionService:GetTagged(schema.tag)) do
			if isUnderScanRoots(inst) then
				local legacy = {}
				for _, child in ipairs(inst:GetChildren()) do
					if SchemaCore.isSupportedValueClass(child.ClassName) then
						table.insert(legacy, { name = child.Name, className = child.ClassName })
					end
				end
				local issues = SchemaCore.validateAttributes(
					inst,
					inst:GetFullName(),
					schema,
					inst:GetAttributes(),
					legacy
				)
				for _, issue in ipairs(issues) do
					table.insert(allIssues, issue)
				end
			end
		end
	end
	return allIssues
end

-- UI construction (clean native Studio theme support)
local function studioColor(guide: Enum.StudioStyleGuideColor, mod: Enum.StudioStyleGuideModifier?): Color3
	return settings().Studio.Theme:GetColor(guide, mod or Enum.StudioStyleGuideModifier.Default)
end

local rootFrame = Instance.new("Frame")
rootFrame.Size = UDim2.fromScale(1, 1)
rootFrame.BorderSizePixel = 0
rootFrame.Parent = widget

local pad = Instance.new("UIPadding")
pad.PaddingTop = UDim.new(0, 10)
pad.PaddingBottom = UDim.new(0, 10)
pad.PaddingLeft = UDim.new(0, 10)
pad.PaddingRight = UDim.new(0, 10)
pad.Parent = rootFrame

local layout = Instance.new("UIListLayout")
layout.Padding = UDim.new(0, 8)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = rootFrame

local titleLabel = Instance.new("TextLabel")
titleLabel.Size = UDim2.new(1, 0, 0, 22)
titleLabel.BackgroundTransparency = 1
titleLabel.Font = Enum.Font.SourceSansBold
titleLabel.TextSize = 18
titleLabel.TextXAlignment = Enum.TextXAlignment.Left
titleLabel.Text = "SchemaForge: Tag & Attribute Studio"
titleLabel.LayoutOrder = 1
titleLabel.Parent = rootFrame

local statusLabel = Instance.new("TextLabel")
statusLabel.Size = UDim2.new(1, 0, 0, 34)
statusLabel.BackgroundTransparency = 1
statusLabel.Font = Enum.Font.SourceSans
statusLabel.TextSize = 14
statusLabel.TextWrapped = true
statusLabel.TextXAlignment = Enum.TextXAlignment.Left
statusLabel.Text = "Select a tagged Instance and click 'Infer Schema', or click 'Audit Place'."
statusLabel.LayoutOrder = 2
statusLabel.Parent = rootFrame

local btnRow = Instance.new("Frame")
btnRow.Size = UDim2.new(1, 0, 0, 68)
btnRow.BackgroundTransparency = 1
btnRow.LayoutOrder = 3
btnRow.Parent = rootFrame

local grid = Instance.new("UIGridLayout")
grid.CellSize = UDim2.new(0.49, 0, 0, 30)
grid.CellPadding = UDim2.new(0.02, 0, 0, 6)
grid.Parent = btnRow

local function makeButton(text: string): TextButton
	local b = Instance.new("TextButton")
	b.Font = Enum.Font.SourceSansSemibold
	b.TextSize = 14
	b.Text = text
	b.AutoButtonColor = true
	b.BorderSizePixel = 1
	b.Parent = btnRow
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 4)
	c.Parent = b
	return b
end

local inferBtn = makeButton("Infer From Selection")
local auditBtn = makeButton("Audit Place")
local fixBtn = makeButton("Stamp Defaults + Migrate")
local typesBtn = makeButton("Export Luau Types")

local resultsList = Instance.new("ScrollingFrame")
resultsList.Size = UDim2.new(1, 0, 1, -148)
resultsList.CanvasSize = UDim2.new(0, 0, 0, 0)
resultsList.AutomaticCanvasSize = Enum.AutomaticSize.Y
resultsList.ScrollBarThickness = 6
resultsList.BorderSizePixel = 1
resultsList.LayoutOrder = 4
resultsList.Parent = rootFrame

local resLayout = Instance.new("UIListLayout")
resLayout.Padding = UDim.new(0, 4)
resLayout.Parent = resultsList

local function applyTheme()
	rootFrame.BackgroundColor3 = studioColor(Enum.StudioStyleGuideColor.MainBackground)
	titleLabel.TextColor3 = studioColor(Enum.StudioStyleGuideColor.MainText)
	statusLabel.TextColor3 = studioColor(Enum.StudioStyleGuideColor.SubText)
	resultsList.BackgroundColor3 = studioColor(Enum.StudioStyleGuideColor.InputFieldBackground)
	resultsList.BorderColor3 = studioColor(Enum.StudioStyleGuideColor.Border)
	for _, b in ipairs({ inferBtn, auditBtn, fixBtn, typesBtn }) do
		b.BackgroundColor3 = studioColor(Enum.StudioStyleGuideColor.Button)
		b.BorderColor3 = studioColor(Enum.StudioStyleGuideColor.ButtonBorder)
		b.TextColor3 = studioColor(Enum.StudioStyleGuideColor.ButtonText)
	end
end

applyTheme()
settings().Studio.ThemeChanged:Connect(applyTheme)

local function renderIssues(issues: { SchemaCore.Issue })
	for _, ch in ipairs(resultsList:GetChildren()) do
		if ch:IsA("GuiObject") then
			ch:Destroy()
		end
	end
	if #issues == 0 then
		local okRow = Instance.new("TextLabel")
		okRow.Size = UDim2.new(1, -8, 0, 28)
		okRow.BackgroundTransparency = 1
		okRow.Font = Enum.Font.SourceSansSemibold
		okRow.TextSize = 14
		okRow.TextColor3 = studioColor(Enum.StudioStyleGuideColor.MainText)
		okRow.Text = "All registered tag schemas passed with 0 issues."
		okRow.Parent = resultsList
		return
	end
	for _, issue in ipairs(issues) do
		local row = Instance.new("TextButton")
		row.Size = UDim2.new(1, -8, 0, 38)
		row.BackgroundColor3 = studioColor(Enum.StudioStyleGuideColor.Item)
		row.BorderSizePixel = 0
		row.Font = Enum.Font.SourceSans
		row.TextSize = 13
		row.TextWrapped = true
		row.TextXAlignment = Enum.TextXAlignment.Left
		row.TextColor3 = studioColor(Enum.StudioStyleGuideColor.MainText)
		row.Text = string.format("[%s] %s — %s", issue.tag, issue.instanceName, issue.detail)
		row.Parent = resultsList
		row.MouseButton1Click:Connect(function()
			if typeof(issue.instance) == "Instance" and issue.instance.Parent then
				Selection:Set({ issue.instance })
			end
		end)
	end
end

inferBtn.MouseButton1Click:Connect(function()
	local sel = Selection:Get()
	if #sel == 0 then
		statusLabel.Text = "Select an Instance with at least one CollectionService tag."
		return
	end
	local inst = sel[1]
	local tags = CollectionService:GetTags(inst)
	if #tags == 0 then
		statusLabel.Text = "Selected Instance has no CollectionService tags."
		return
	end
	local attrs = inst:GetAttributes()
	local count = 0
	for _, tag in ipairs(tags) do
		schemas[tag] = SchemaCore.inferSchemaFromAttributes(tag, attrs)
		count += 1
	end
	saveSchemas()
	statusLabel.Text = string.format("Saved %d schema(s) from '%s'.", count, inst.Name)
	renderIssues(runAudit())
end)

auditBtn.MouseButton1Click:Connect(function()
	local issues = runAudit()
	statusLabel.Text = string.format("Audit complete: %d issue(s) found.", #issues)
	renderIssues(issues)
end)

fixBtn.MouseButton1Click:Connect(function()
	local rec = ChangeHistoryService:TryBeginRecording("SchemaForge Batch Stamp & Migrate")
	local stamped, migrated = 0, 0
	for _, schema in pairs(schemas) do
		for _, inst in ipairs(CollectionService:GetTagged(schema.tag)) do
			if isUnderScanRoots(inst) then
				for _, child in ipairs(inst:GetChildren()) do
					if SchemaCore.isSupportedValueClass(child.ClassName) then
						local val = (child :: any).Value
						if inst:GetAttribute(child.Name) == nil then
							inst:SetAttribute(child.Name, val)
						end
						child:Destroy()
						migrated += 1
					end
				end
				for _, field in ipairs(schema.fields) do
					if inst:GetAttribute(field.name) == nil and field.defaultValue ~= nil then
						inst:SetAttribute(field.name, field.defaultValue)
						stamped += 1
					end
				end
			end
		end
	end
	if rec then
		ChangeHistoryService:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
	end
	local remaining = runAudit()
	statusLabel.Text = string.format("Stamped %d attributes, migrated %d ValueObjects. %d issues left.", stamped, migrated, #remaining)
	renderIssues(remaining)
end)

typesBtn.MouseButton1Click:Connect(function()
	local list = {}
	for _, s in pairs(schemas) do
		table.insert(list, s)
	end
	if #list == 0 then
		statusLabel.Text = "No schemas saved yet. Infer a schema from a tagged Instance first."
		return
	end
	local rec = ChangeHistoryService:TryBeginRecording("SchemaForge Export Luau Types")
	local existing = ReplicatedStorage:FindFirstChild("SchemaForgeTypes")
	local mod: ModuleScript
	if existing and existing:IsA("ModuleScript") then
		mod = existing
	else
		mod = Instance.new("ModuleScript")
		mod.Name = "SchemaForgeTypes"
		mod.Parent = ReplicatedStorage
	end
	mod.Source = SchemaCore.generateLuauTypes(list)
	if rec then
		ChangeHistoryService:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
	end
	Selection:Set({ mod })
	statusLabel.Text = "Exported Luau types to ReplicatedStorage.SchemaForgeTypes."
end)

toggleButton.Click:Connect(function()
	widget.Enabled = not widget.Enabled
end)
