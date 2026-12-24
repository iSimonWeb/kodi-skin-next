# Saves what Kodi's window covers, at its native resolution, as a PNG: the
# whole display when full screen, its inside when windowed (ratio.sh). Without
# a Kodi window it saves nothing: the screen would show someone's desktop.
# Run by grab.sh.
param([Parameter(Mandatory = $true)][string]$out)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class Client {
  [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct Point { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr context);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr window, out Rect rect);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr window, ref Point point);
}
"@
# Per monitor (-4, v2): with less, a scaled display reports and captures
# logical pixels, and a second one with another scale comes out shifted.
[Client]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null
$window = Get-Process kodi -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $window) { exit 1 }
$inner = New-Object Client+Rect
$corner = New-Object Client+Point
[Client]::GetClientRect($window.MainWindowHandle, [ref]$inner) | Out-Null
[Client]::ClientToScreen($window.MainWindowHandle, [ref]$corner) | Out-Null
if ($inner.Right -eq 0) { exit 1 }
$bmp = New-Object System.Drawing.Bitmap $inner.Right, $inner.Bottom
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($corner.X, $corner.Y, 0, 0, $bmp.Size)
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
