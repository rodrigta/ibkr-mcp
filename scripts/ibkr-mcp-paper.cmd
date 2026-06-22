@echo off
setlocal
set "IBKR_PORT=4002"
set "IBKR_TRADING_ENABLED=true"
set "IBKR_CLIENT_ID=11"
set "REPO_PATH=__REPO_PATH__"
docker rm -f ibkr-mcp-paper >nul 2>&1
docker run --rm -i --name=ibkr-mcp-paper ^
  --add-host=host.docker.internal:host-gateway ^
  -e IBKR_HOST=host.docker.internal ^
  -e IBKR_PORT=%IBKR_PORT% ^
  -e IBKR_CLIENT_ID=%IBKR_CLIENT_ID% ^
  -e IBKR_TRADING_ENABLED=%IBKR_TRADING_ENABLED% ^
  -v "%REPO_PATH%:/app" ^
  python:3.12-slim sh -c "pip install -q /app && python -m ibkr_mcp.server"
