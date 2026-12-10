# Q6: launch Studio on a shot script, watch its window, and save one upright 1080x1920 still per shot.
# Usage: powershell -File capture.ps1 -Script 10-scene-shots.lua [-Screen] [-TimeoutSec 120]
# The script shows a magenta overlay between shots; a frame is grabbed shortly after magenta disappears.
param([Parameter(Mandatory)][string]$Script, [switch]$Screen, [int]$TimeoutSec = 120, [int]$SettleMs = 500)
$ErrorActionPreference = 'Stop'
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Win {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  public struct RECT { public int L, T, R, B; }
  public static Bitmap Grab(IntPtr h, bool screen) {
    RECT r; GetWindowRect(h, out r); int w = r.R - r.L, hh = r.B - r.T;
    Bitmap b = new Bitmap(w, hh, PixelFormat.Format32bppArgb);
    using (Graphics g = Graphics.FromImage(b)) {
      if (screen) g.CopyFromScreen(r.L, r.T, 0, 0, new Size(w, hh));
      else { IntPtr dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); }
    }
    return b;
  }
  public static bool Mag(Color c) { return c.R > 230 && c.G < 40 && c.B > 230; }
  // walk out from the centre along one row and one column to find the magenta viewport rectangle
  public static Rectangle MagRect(Bitmap b) {
    int cx = b.Width / 2, cy = b.Height / 2, l = cx, r = cx, t = cy, d = cy;
    while (l > 0 && Mag(b.GetPixel(l - 1, cy))) l--;
    while (r < b.Width - 1 && Mag(b.GetPixel(r + 1, cy))) r++;
    while (t > 0 && Mag(b.GetPixel(cx, t - 1))) t--;
    while (d < b.Height - 1 && Mag(b.GetPixel(cx, d + 1))) d++;
    return new Rectangle(l, t, r - l + 1, d - t + 1);
  }
  // viewport -> centred 16:9 block -> turned upright -> 1080x1920
  public static string SaveUpright(Bitmap b, Rectangle vp, string path) {
    int w = vp.Width, h = vp.Height;
    if (w * 9 > h * 16) w = h * 16 / 9; else h = w * 9 / 16;
    Rectangle crop = new Rectangle(vp.X + (vp.Width - w) / 2, vp.Y + (vp.Height - h) / 2, w, h);
    using (Bitmap c = b.Clone(crop, b.PixelFormat)) {
      c.RotateFlip(RotateFlipType.Rotate270FlipNone);
      using (Bitmap o = new Bitmap(1080, 1920, PixelFormat.Format24bppRgb)) {
        using (Graphics g = Graphics.FromImage(o)) {
          g.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
          g.DrawImage(c, 0, 0, 1080, 1920);
        }
        o.Save(path, ImageFormat.Png);
      }
    }
    return h + "x" + w;
  }
}
'@
[void][Win]::SetProcessDPIAware()

$dir = Split-Path -Parent (Resolve-Path $Script).Path
$s = (Resolve-Path $Script).Path
$log = [IO.Path]::ChangeExtension($s, '.out.log')
Remove-Item $log -ErrorAction SilentlyContinue
Get-ChildItem $dir -Filter 'shot-*.png' | Remove-Item
$exe = (Get-ChildItem "$env:LOCALAPPDATA\Roblox\Versions" -Recurse -Filter RobloxStudioBeta.exe | Sort-Object LastWriteTime | Select-Object -Last 1).FullName

$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process $exe -ArgumentList @('--task','RunScript','--runScriptFile',"`"$s`"",'--outputFile',"`"$log`"",'--quitAfterExecution') -PassThru
$h = [IntPtr]::Zero
while ($sw.Elapsed.TotalSeconds -lt 60 -and -not $p.HasExited) {
  $p.Refresh()
  if ($p.MainWindowHandle -ne [IntPtr]::Zero -and $p.MainWindowTitle -like '* - Roblox Studio') { $h = $p.MainWindowHandle; break }
  Start-Sleep -Milliseconds 100
}
if ($h -eq [IntPtr]::Zero) { "no Studio window after $([int]$sw.Elapsed.TotalSeconds)s"; exit 1 }
"t=$('{0:n1}' -f $sw.Elapsed.TotalSeconds)s window up: $($p.MainWindowTitle)"
[void][Win]::ShowWindow($h, 3)   # maximise
if ($Screen) { [void][Win]::SetForegroundWindow($h) }
# park the mouse on Studio's title bar: a pointer over the viewport draws a blue hover outline on whatever it touches
Start-Sleep -Milliseconds 300
$wr = New-Object Win+RECT; [void][Win]::GetWindowRect($h, [ref]$wr); [void][Win]::SetCursorPos($wr.L + 400, $wr.T + 20)

$state = 'wait'; $vp = $null; $n = 0; $times = @(); $diag = $false
while (-not $p.HasExited -and $sw.Elapsed.TotalSeconds -lt $TimeoutSec) {
  try { $b = [Win]::Grab($h, [bool]$Screen) } catch { "window gone"; break }
  $mag = [Win]::Mag($b.GetPixel([int]($b.Width / 2), [int]($b.Height / 2)))
  if ($mag -and $state -ne 'mag') {
    if (-not $vp) { $vp = [Win]::MagRect($b); "t=$('{0:n1}' -f $sw.Elapsed.TotalSeconds)s window $($b.Width)x$($b.Height), viewport $($vp.Width)x$($vp.Height) at $($vp.X),$($vp.Y)" }
    $state = 'mag'
  } elseif (-not $mag -and $state -eq 'mag') {
    $t0 = $sw.Elapsed.TotalMilliseconds
    Start-Sleep -Milliseconds $SettleMs
    $b.Dispose(); try { $b = [Win]::Grab($h, [bool]$Screen) } catch { "window gone"; break }
    $n++
    $native = [Win]::SaveUpright($b, $vp, (Join-Path $dir ('shot-{0:d2}.png' -f $n)))
    $times += [int]($sw.Elapsed.TotalMilliseconds - $t0)
    "t=$('{0:n1}' -f $sw.Elapsed.TotalSeconds)s shot $n saved (native $native, $($times[-1]) ms from overlay-off to file)"
    $state = 'shot'
  } elseif (-not $vp -and -not $diag -and $sw.Elapsed.TotalSeconds -gt 30) {
    $b.Save((Join-Path $dir 'diag-no-magenta.png')); $diag = $true; "no magenta after 30s; saved diag-no-magenta.png"
  }
  $b.Dispose()
  Start-Sleep -Milliseconds 120
}
if (-not $p.WaitForExit(8000)) { "Studio still open after the script; closing it"; $p.Kill() }
"t=$('{0:n1}' -f $sw.Elapsed.TotalSeconds)s Studio exited; $n shots"

# name the stills from the list the script printed at the end
Start-Sleep -Milliseconds 500
$line = Get-Content $log -ErrorAction SilentlyContinue | Where-Object { $_ -match 'SHOTS (.+)$' } | Select-Object -Last 1
if ($line -and $line -match 'SHOTS (.+)$') {
  $names = $Matches[1].Trim().Split(',')
  for ($i = 0; $i -lt [Math]::Min($n, $names.Count); $i++) {
    Move-Item -Force (Join-Path $dir ('shot-{0:d2}.png' -f ($i + 1))) (Join-Path $dir ('{0:d2}-{1}.png' -f ($i + 1), $names[$i]))
  }
  "named $([Math]::Min($n, $names.Count)) stills"
}
