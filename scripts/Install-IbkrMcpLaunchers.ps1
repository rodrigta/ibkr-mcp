# Install IBKR MCP launchers to %LOCALAPPDATA% for Cursor MCP config.
param(
    [string]$RepoPath = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

$ErrorActionPreference = "Stop"
$dest = $env:LOCALAPPDATA

$launchers = @("ibkr-mcp-live.cmd", "ibkr-mcp-paper.cmd")

foreach ($name in $launchers) {
    $src = Join-Path $PSScriptRoot $name
    $content = Get-Content $src -Raw
    $content = $content -replace "__REPO_PATH__", $RepoPath.Replace("\", "/")
    $out = Join-Path $dest $name
    Set-Content -Path $out -Value $content -Encoding ASCII
    Write-Host "Installed $out"
}

Write-Host ""
Write-Host "Add to Claude Desktop config:"
Write-Host "  Store app: $env:LOCALAPPDATA\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json"
Write-Host "  Standalone: $env:APPDATA\Claude\claude_desktop_config.json"
Write-Host @"
{
  "mcpServers": {
    "ibkr-live": {
      "command": "$($dest.Replace('\', '\\'))\\ibkr-mcp-live.cmd",
      "args": []
    },
    "ibkr-paper": {
      "command": "$($dest.Replace('\', '\\'))\\ibkr-mcp-paper.cmd",
      "args": []
    }
  }
}
"@
