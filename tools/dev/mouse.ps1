# Mouse input for Kodi's window, posted to it as window messages: the real
# cursor stays where it is, and Kodi needn't be in front. mouse.sh wraps it.
# Steps: move X Y | click X Y | rclick X Y | wheel N (down is positive) | glide N |
# wait MS. Positions are on the skin's 1920-wide canvas.
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Steps)
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Win {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
'@
[void][Win]::SetProcessDPIAware()
$kodi = Get-Process kodi -ErrorAction Stop | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $kodi) { throw 'no Kodi window' }
$h = $kodi.MainWindowHandle
$r = New-Object Win+RECT
[void][Win]::GetClientRect($h, [ref]$r)
$scale = ($r.R - $r.L) / 1920.0
function Pack([int]$x, [int]$y) { [IntPtr]((($y -band 0xFFFF) -shl 16) -bor ($x -band 0xFFFF)) }
function Post($m, $w, $l) { [void][Win]::PostMessage($h, $m, [IntPtr]$w, $l) }
$script:x = 0; $script:y = 0
function MoveTo([double]$cx, [double]$cy) {
  $nx = [int]($cx * $scale); $ny = [int]($cy * $scale)
  # Two steps: Kodi shows the pointer only for a move past its threshold.
  Post 0x200 0 (Pack ($nx - 6) ($ny - 6)); Start-Sleep -Milliseconds 30
  Post 0x200 0 (Pack $nx $ny); Start-Sleep -Milliseconds 30
  $script:x = $nx; $script:y = $ny
}
Post 0x7 0 ([IntPtr]::Zero)    # WM_SETFOCUS: Kodi ignores the mouse without focus
Start-Sleep -Milliseconds 30
function Run($Steps) {
  for ($i = 0; $i -lt $Steps.Count; ) {
    switch ($Steps[$i]) {
      'move'   { MoveTo $Steps[$i+1] $Steps[$i+2]; $i += 3 }
      'click'  { MoveTo $Steps[$i+1] $Steps[$i+2]; $l = Pack $x $y
                 Post 0x201 1 $l; Start-Sleep -Milliseconds 40; Post 0x202 0 $l; $i += 3 }
      'rclick' { MoveTo $Steps[$i+1] $Steps[$i+2]; $l = Pack $x $y
                 Post 0x204 2 $l; Start-Sleep -Milliseconds 40; Post 0x205 0 $l; $i += 3 }
      'wheel'  { $n = [int]$Steps[$i+1]; $p = New-Object Win+POINT; $p.X = $x; $p.Y = $y
                 [void][Win]::ClientToScreen($h, [ref]$p)
                 $w = if ($n -gt 0) { [IntPtr](-7864320) } else { [IntPtr]7864320 }
                 for ($k = 0; $k -lt [Math]::Abs($n); $k++) {
                   [void][Win]::PostMessage($h, 0x20A, $w, (Pack $p.X $p.Y)); Start-Sleep -Milliseconds 60 }
                 $i += 2 }
      # A trackpad's scroll: N small wheel events, one per 10 ms.
    'glide'  { $n = [int]$Steps[$i+1]; $p = New-Object Win+POINT; $p.X = $x; $p.Y = $y
               [void][Win]::ClientToScreen($h, [ref]$p)
               $w = if ($n -gt 0) { [IntPtr](-655360) } else { [IntPtr]655360 }
               for ($k = 0; $k -lt [Math]::Abs($n); $k++) {
                 [void][Win]::PostMessage($h, 0x20A, $w, (Pack $p.X $p.Y)); Start-Sleep -Milliseconds 10 }
               $i += 2 }
    'wait'   { Start-Sleep -Milliseconds ([int]$Steps[$i+1]); $i += 2 }
      default  { throw "unknown step $($Steps[$i])" }
    }
  }
}
if ($Steps) { Run $Steps; exit }
# No steps: one line of them at a time from stdin, answered with ok.
while ($null -ne ($line = [Console]::In.ReadLine())) {
  Run ($line.Trim() -split '\s+')
  [Console]::Out.WriteLine('ok'); [Console]::Out.Flush()
}
