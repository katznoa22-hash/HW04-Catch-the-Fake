# Runs inside its own console window: opens one player session in its folder.
param([Parameter(Mandatory)][ValidateSet('agent-a', 'agent-b')][string]$Agent)
Set-Location (Join-Path $PSScriptRoot "../$Agent")
Add-Type -Namespace W -Name Con -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();'
# remember this window so snap-window.ps1 can photograph it and nothing else
[W.Con]::GetConsoleWindow().ToInt64() | Set-Content (Join-Path ([IO.Path]::GetTempPath()) "hw04-$Agent.hwnd")
try { [Console]::SetWindowSize(115, 48) } catch {}
$env:CLAUDE_CODE_DISABLE_AUTO_MEMORY = '1'
claude --name $Agent --model sonnet --permission-mode default --strict-mcp-config
