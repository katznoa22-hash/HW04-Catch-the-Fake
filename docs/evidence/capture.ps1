# Runs a real command in this console, saves its output, then photographs ONLY this console window.
# Usage: conhost.exe pwsh -NoProfile -File docs/evidence/capture.ps1 -Step tests|scoring|hash
param([ValidateSet('tests', 'scoring', 'hash')][string]$Step)
Set-Location (Join-Path $PSScriptRoot '../..')
$env:PYTHONUTF8 = '1'
$Host.UI.RawUI.WindowTitle = "HW04 $Step (SYNTHETIC test data)"
[Console]::SetWindowSize(110, 40)
Clear-Host

function Show-Run([string]$cmd) {
    "PS HW04-Catch-the-Fake> $cmd"
    Invoke-Expression "$cmd 2>&1" | ForEach-Object { "$_" }
    "(exit code $LASTEXITCODE)"
}

$fx = 'tests/fixtures/SYNTHETIC'
$out = & {
    if ($Step -eq 'tests') { Show-Run 'uv run --offline tests/run_tests.py' }
    if ($Step -eq 'scoring') {
        Show-Run "uv run --offline tools/score_turn.py ${fx}_key.json ${fx}_answer_partial.json --out docs/evidence/SYNTHETIC_result.json | Select-String -NotMatch '^\s*[\[\]{}],?$|flags|approv|model_rev|_sha256' | Select-Object -First 34"
    }
    if ($Step -eq 'hash') {
        $key = "${fx}_key.json"
        $hash = uv run --offline tools/keyhash.py $key
        Show-Run "uv run --offline tools/keyhash.py $key"
        Show-Run "uv run --offline tools/keyhash.py $key --expect $hash"
        $tmp = Join-Path ([IO.Path]::GetTempPath()) 'SYNTHETIC_changed.json'
        (Get-Content $key -Raw).Replace('81 squares', '82 squares') | Set-Content $tmp -NoNewline
        '# one character changed in a temporary copy of the key:'
        Show-Run "uv run --offline tools/keyhash.py `$tmp --expect $hash"
        Remove-Item $tmp
    }
}
$out | Set-Content "docs/evidence/$Step-output.txt" -Encoding utf8
$out | ForEach-Object { Write-Host $_ }
Start-Sleep 2

Add-Type -AssemblyName System.Drawing
Add-Type -Namespace W -Name Api -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
public struct RECT { public int Left, Top, Right, Bottom; }
'@
[void][W.Api]::SetProcessDPIAware()
$h = [W.Api]::GetConsoleWindow()
$r = New-Object W.Api+RECT
[void][W.Api]::GetWindowRect($h, [ref]$r)
$bmp = New-Object Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
$g = [Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc(); [void][W.Api]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc)
$bmp.Save((Join-Path $PWD "screens/step1-$Step.png")); $g.Dispose(); $bmp.Dispose()
