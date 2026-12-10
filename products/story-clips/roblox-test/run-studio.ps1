# Launches Studio's RunScript task on a Luau file and waits for it. Usage: run-studio.ps1 <script.lua> [-Keep]
param([Parameter(Mandatory)][string]$Script, [switch]$Keep, [int]$TimeoutSec = 180)
$exe = (Get-ChildItem "$env:LOCALAPPDATA\Roblox\Versions" -Recurse -Filter RobloxStudioBeta.exe | Sort-Object LastWriteTime | Select-Object -Last 1).FullName
$s = (Resolve-Path $Script).Path
$out = [IO.Path]::ChangeExtension($s, '.out.log')
Remove-Item $out -ErrorAction SilentlyContinue
$a = @('--task','RunScript','--runScriptFile',"`"$s`"",'--outputFile',"`"$out`"")
if (-not $Keep) { $a += '--quitAfterExecution' }
$p = Start-Process $exe -ArgumentList $a -PassThru
"launched pid $($p.Id)"
$p
