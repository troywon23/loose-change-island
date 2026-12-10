-- Q2 probe: which Studio process runs the script, is output flushed live, what does the viewport look like?
print("PROBE start place=", game.Name, "PlaceId=", game.PlaceId)
local cam = workspace.CurrentCamera
print("viewport", cam.ViewportSize.X, cam.ViewportSize.Y)
for i = 1, 12 do print("TICK", i); task.wait(1) end
print("PROBE done")
