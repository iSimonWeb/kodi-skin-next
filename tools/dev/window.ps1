# Moves a windowed Kodi to LEFT, TOP, WIDTH by HEIGHT inside its frame, and
# prints where it was, in the same terms. film.py films it on the main display:
# one on a USB dock may take frames too slowly, and Kodi draws no faster than
# its display. Kodi goes full screen on the display its window is on, so
# put the window back before toggling that.
param([int]$left = 40, [int]$top = 40, [int]$width = 1920, [int]$height = 1080)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Window {
  [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr context);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Rect rect);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr window, out Rect rect);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr window, IntPtr after, int x, int y, int width, int height, uint flags);
}
"@
# Per monitor (-4, v2), as in grab.ps1.
[Window]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null
$kodi = Get-Process kodi -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $kodi) { exit 1 }
$handle = $kodi.MainWindowHandle
$noZOrderNoActivate = 0x14
# Crossing to a display with another scale resizes the frame, hence the retries.
foreach ($try in 1..5) {
  $outer = New-Object Window+Rect
  $inner = New-Object Window+Rect
  [Window]::GetWindowRect($handle, [ref]$outer) | Out-Null
  [Window]::GetClientRect($handle, [ref]$inner) | Out-Null
  if ($try -eq 1) { "$($outer.Left) $($outer.Top) $($inner.Right) $($inner.Bottom)" }
  if ($inner.Right -eq $width -and $inner.Bottom -eq $height -and $outer.Left -eq $left -and $outer.Top -eq $top) { exit 0 }
  $frameWidth = $outer.Right - $outer.Left - $inner.Right
  $frameHeight = $outer.Bottom - $outer.Top - $inner.Bottom
  [Window]::SetWindowPos($handle, [IntPtr]::Zero, $left, $top,
    $width + $frameWidth, $height + $frameHeight, $noZOrderNoActivate) | Out-Null
  Start-Sleep -Milliseconds 700
}
exit 1
