# Runs a real analysis command and photographs ONLY its own window (adapted from docs/evidence/capture.ps1).
# Usage: conhost.exe pwsh -NoProfile -File analysis/capture.ps1 -Step run|tests|graph
param([ValidateSet('run', 'tests', 'graph')][string]$Step)
Set-Location (Join-Path $PSScriptRoot '..')
$env:PYTHONUTF8 = '1'
$env:UV_LINK_MODE = 'copy'
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type -Namespace W -Name Api -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
public struct RECT { public int Left, Top, Right, Bottom; }
'@
[void][W.Api]::SetProcessDPIAware()

function Save-Window([IntPtr]$h, [string]$name) {
    $r = New-Object W.Api+RECT
    [void][W.Api]::GetWindowRect($h, [ref]$r)
    $bmp = New-Object Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
    $g = [Drawing.Graphics]::FromImage($bmp)
    $dc = $g.GetHdc(); [void][W.Api]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc)
    $bmp.Save((Join-Path $PWD "screens/$name")); $g.Dispose(); $bmp.Dispose()
}

if ($Step -eq 'graph') {
    $image = [Drawing.Image]::FromFile((Join-Path $PWD 'debate.png'))
    $form = New-Object Windows.Forms.Form -Property @{ Text = 'debate.png'; StartPosition = 'CenterScreen' }
    $form.ClientSize = New-Object Drawing.Size 960, 624
    $form.Controls.Add((New-Object Windows.Forms.PictureBox -Property @{ Dock = 'Fill'; SizeMode = 'Zoom'; Image = $image }))
    $form.Show()
    1..20 | ForEach-Object { [Windows.Forms.Application]::DoEvents(); Start-Sleep -Milliseconds 100 }
    Save-Window $form.Handle 'step5-graph.png'
    $form.Close(); $image.Dispose()
    return
}

$Host.UI.RawUI.WindowTitle = "HW04 analysis $Step"
[Console]::SetWindowSize(110, 45); [Console]::BufferWidth = 110
Clear-Host
$cmd = if ($Step -eq 'run') { 'uv run --quiet analysis/analyze.py | Select-Object -Last 40' }
       else { 'uv run --quiet tests/test_analysis.py -v' }
Write-Host "PS HW04-Catch-the-Fake> $cmd"
Invoke-Expression "$cmd 2>&1" | ForEach-Object { Write-Host "$_" }
Write-Host "(exit code $LASTEXITCODE)"
Start-Sleep 2
Save-Window ([W.Api]::GetConsoleWindow()) "step5-analysis-$Step.png"
