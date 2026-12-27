# Photographs ONLY the console window of one agent session into screens/.
param([Parameter(Mandatory)][ValidateSet('agent-a', 'agent-b')][string]$Agent, [string]$Label = 'session', [string]$OutDir)
Add-Type -AssemblyName System.Drawing
Add-Type -Namespace W -Name Api -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);
[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int show);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
public struct RECT { public int Left, Top, Right, Bottom; }
'@
[void][W.Api]::SetProcessDPIAware()
$h = [IntPtr][long](Get-Content (Join-Path $PSScriptRoot "../docs/evidence/step2/.hwnd-$Agent"))
if (-not [W.Api]::IsWindow($h)) { throw "window of $Agent is not open" }
# a minimized window has nothing to draw: restore it without taking the focus
if ([W.Api]::IsIconic($h)) { [void][W.Api]::ShowWindow($h, 4); Start-Sleep 2 }
$r = New-Object W.Api+RECT
[void][W.Api]::GetWindowRect($h, [ref]$r)
$bmp = New-Object Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
$g = [Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc(); [void][W.Api]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc)
if (-not $OutDir) { $OutDir = Join-Path $PSScriptRoot '../screens' }
$out = Join-Path $OutDir "$Label-$Agent.png"
$bmp.Save($out); $g.Dispose(); $bmp.Dispose()
"saved $out"
