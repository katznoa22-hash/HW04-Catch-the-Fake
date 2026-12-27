# Photographs both agent windows during the game into a folder OUTSIDE the repository
# (a faker's window shows its secret key). Exits when the scoreboard reaches -Rows,
# a new pause file appears, a window closes, or time runs out.
param([int]$Rows, [string]$Out, [int]$Minutes = 55)
$root = Resolve-Path (Join-Path $PSScriptRoot '../..')
Set-Location $root
New-Item -ItemType Directory -Force $Out | Out-Null
$seen = @{}
function Get-Stage {
    Get-ChildItem agent-a/turns, agent-b/turns, agent-a/keys, agent-b/keys, revealed, docs/evidence/step3 -File -ErrorAction Ignore |
        Where-Object Name -ne '.gitkeep'
}
Get-Stage | ForEach-Object { $seen[$_.FullName] = 1 }
$lines = @(Get-Content scoreboard.csv).Count
$deadline = (Get-Date).AddMinutes($Minutes)
$tick = 0
while ((Get-Date) -lt $deadline) {
    Start-Sleep 5
    $tick++
    $events = @(Get-Stage | Where-Object { -not $seen[$_.FullName] })
    $now = @(Get-Content scoreboard.csv).Count
    $labels = @($events | ForEach-Object { $seen[$_.FullName] = 1; "$($_.Directory.Parent.Name)_$($_.Name)" })
    if ($now -ne $lines) { $labels += "scoreboard-$($now - 1)"; $lines = $now }
    if ($labels) { Start-Sleep 6 } elseif ($tick % 6) { continue }
    $label = if ($labels) { $labels[0] } else { 'periodic' }
    foreach ($agent in 'agent-a', 'agent-b') {
        try { & tools/snap-window.ps1 -Agent $agent -Label "$(Get-Date -Format HHmmss)-$label" -OutDir $Out | Out-Null }
        catch { "window of $agent is closed"; exit 0 }
    }
    if ($events | Where-Object Name -like 'PAUSE-*') { "PAUSE: $($events.Name -join ' ')"; exit 0 }
    if ($now - 1 -ge $Rows) { Start-Sleep 30; "rows=$($now - 1)"; exit 0 }
}
"timeout rows=$($lines - 1)"
