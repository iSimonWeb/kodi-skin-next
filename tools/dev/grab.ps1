# Saves the screen Kodi is on (the primary one when its window can't be found),
# at its native resolution, as a PNG. Run by grab.sh.
param([Parameter(Mandatory = $true)][string]$out)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @"
using System.Runtime.InteropServices;
public static class Dpi { [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(System.IntPtr context); }
"@
# Per monitor (-4, v2): with less, a scaled display reports and captures
# logical pixels, and a second one with another scale comes out shifted.
[Dpi]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null
$window = Get-Process kodi -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
$screen = if ($window) { [System.Windows.Forms.Screen]::FromHandle($window.MainWindowHandle) }
  else { [System.Windows.Forms.Screen]::PrimaryScreen }
$bounds = $screen.Bounds
$bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
