# Runs inside its own console window: opens one player session in its folder.
param([Parameter(Mandatory)][ValidateSet('agent-a', 'agent-b')][string]$Agent, [string]$PromptFile)
Set-Location (Join-Path $PSScriptRoot "../$Agent")
Add-Type -Namespace W -Name Con -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();'
# remember this window so snap-window.ps1 can photograph it and nothing else
[W.Con]::GetConsoleWindow().ToInt64() | Set-Content (Join-Path $PSScriptRoot "../docs/evidence/step2/.hwnd-$Agent")
try { [Console]::SetWindowSize(115, 48) } catch {}
# never start on API billing: require the Claude subscription login
$auth = claude auth status | ConvertFrom-Json
if (-not $auth.loggedIn -or $auth.authMethod -ne 'claude.ai') { Write-Host 'Not logged in with a Claude subscription. Run: claude auth login --claudeai'; return }
$env:CLAUDE_CODE_DISABLE_AUTO_MEMORY = '1'
$options = @('--name', $Agent, '--model', 'claude-sonnet-5-6', '--effort', 'medium', '--permission-mode', 'default', '--strict-mcp-config')
# optional first message, read relative to the project root
if ($PromptFile) { claude @options (Get-Content (Join-Path $PSScriptRoot "../$PromptFile") -Raw) }
else { claude @options }
