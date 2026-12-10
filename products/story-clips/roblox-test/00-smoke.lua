-- Q2 smoke test: prove a script runs with command-bar permissions and can print.
print("SMOKE start", os.date("!%Y-%m-%dT%H:%M:%SZ"))
print("version", version())
print("IsStudio", game:GetService("RunService"):IsStudio(), "IsEdit", game:GetService("RunService"):IsEdit())
local p = Instance.new("Part"); p.Name = "SmokePart"; p.Parent = workspace
print("workspace children", #workspace:GetChildren())
print("SMOKE done")
