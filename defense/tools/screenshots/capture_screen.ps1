<#
Captures the whole primary screen every few seconds, for screens that block the PrintScreen key
(the Windows exam client in lockdown). It presses no key, so the client records no violation.

  powershell -NoProfile -ExecutionPolicy Bypass -File tools/screenshots/capture_screen.ps1 -Minutes 20

Start it, then sign in to the exam client and walk through the screens slowly (about 5 seconds each).
Frames identical to the previous one are skipped. Pick the good frames afterwards and rename them.
#>
param(
    [string]$Out = (Join-Path $PSScriptRoot 'out\exam-client'),
    [double]$IntervalSeconds = 2,
    [double]$Minutes = 20
)

Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
public static class Dpi { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
'@
[Dpi]::SetProcessDPIAware() | Out-Null   # capture at real pixel size on scaled displays

New-Item -ItemType Directory -Force -Path $Out | Out-Null
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$sha = [System.Security.Cryptography.SHA1]::Create()
$last = $null
$end = (Get-Date).AddMinutes($Minutes)
$n = 0
Write-Host "Capturing $($bounds.Width)x$($bounds.Height) to $Out until $($end.ToString('HH:mm:ss')). Ctrl+C to stop."

while ((Get-Date) -lt $end) {
    $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $ms = New-Object System.IO.MemoryStream
    $bmp.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
    $hash = [System.BitConverter]::ToString($sha.ComputeHash($ms.ToArray()))
    if ($hash -ne $last) {
        $n++
        $file = Join-Path $Out ('{0:D3}-{1}.png' -f $n, (Get-Date -Format 'HHmmss'))
        [System.IO.File]::WriteAllBytes($file, $ms.ToArray())
        $last = $hash
    }
    $ms.Dispose(); $g.Dispose(); $bmp.Dispose()
    Start-Sleep -Milliseconds ([int]($IntervalSeconds * 1000))
}
Write-Host "Saved $n frames to $Out"
