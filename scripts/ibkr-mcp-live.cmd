@echo off
setlocal
set "IBKR_PORT=4001"
set "IBKR_TRADING_ENABLED=false"
set "IBKR_CLIENT_ID=11"
set "REPO_PATH=__REPO_PATH__"
docker rm -f ibkr-mcp-live >nul 2>&1
docker run --rm -i --name=ibkr-mcp-live ^
  --add-host=host.docker.internal:host-gateway ^
  -e IBKR_HOST=host.docker.internal ^
  -e IBKR_PORT=%IBKR_PORT% ^
  -e IBKR_CLIENT_ID=%IBKR_CLIENT_ID% ^
  -e IBKR_TRADING_ENABLED=%IBKR_TRADING_ENABLED% ^
  -v "%REPO_PATH%:/app" ^
  python:3.12-slim sh -c "pip install -q /app && python -m ibkr_mcp.server"
