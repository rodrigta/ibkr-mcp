# IBKR MCP Setup Guide

## 1. IB Gateway API settings

In IB Gateway on Windows:

1. **Configure → Settings → API → Settings**
2. Enable **ActiveX and Socket Clients**
3. Set socket port:
   - **4001** for live
   - **4002** for paper
4. **Uncheck** "Allow connections from localhost only" (required for Docker `host.docker.internal`)
5. Add **127.0.0.1** to Trusted IPs
6. Check **Download open orders on connection**
7. For live: optionally enable **Read-Only API** as an extra safety layer

Log into the correct account before starting the MCP server.

## 2. Install launchers

From the repo root in PowerShell:

```powershell
.\scripts\Install-IbkrMcpLaunchers.ps1
```

This copies `ibkr-mcp-live.cmd` and `ibkr-mcp-paper.cmd` to `%LOCALAPPDATA%` with your repo path embedded.

## 3. Claude Desktop MCP config

**Microsoft Store Claude** (your install) uses:

```
C:\Users\rodri\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude\claude_desktop_config.json
```

**Standalone/desktop installer** uses:

```
%APPDATA%\Claude\claude_desktop_config.json
```

Edit the file that matches your Claude install. Add under `mcpServers` (inside the object, not at root level):

```json
"ibkr-live": {
  "command": "C:\\Users\\rodri\\AppData\\Local\\ibkr-mcp-live.cmd",
  "args": []
},
"ibkr-paper": {
  "command": "C:\\Users\\rodri\\AppData\\Local\\ibkr-mcp-paper.cmd",
  "args": []
}
```

Restart Claude Desktop after saving. Enable only the server matching the Gateway instance you have running (live or paper).

Cursor is not required — Claude Desktop launches the `.cmd` launchers directly.

## 4. Verify

1. Start IB Gateway (live or paper)
2. Restart Cursor or reload MCP servers
3. Call `ibkr_health_check` — expect `"success": true` and `"connected": true`

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Server disconnected immediately | Ensure Docker Desktop is running |
| Connection refused | IB Gateway not running or wrong port |
| Access denied / not connected | Uncheck localhost-only; add 127.0.0.1 to Trusted IPs |
| Client ID conflict | Change `IBKR_CLIENT_ID` in `.cmd` file (default 11) |
| Order rejected on live | Expected — use `ibkr-paper` launcher for trading |
| Slow first start | Docker runs `pip install` on each container start |

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IBKR_HOST` | `localhost` | Gateway host (`host.docker.internal` in Docker) |
| `IBKR_PORT` | `4002` | 4001 live, 4002 paper |
| `IBKR_CLIENT_ID` | `11` | Unique API client ID |
| `IBKR_ACCOUNT` | (auto) | Optional account filter |
| `IBKR_TRADING_ENABLED` | `false` | `true` only on paper launcher |
