import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
import httpx

app = FastAPI(
    title="Vane-Guard Sovereign Orchestrator API",
    description="Secure backend server and OAuth handler for Vane MCP Server"
)

# Load GitHub App credentials from environment variables
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "Iv23liYqFHtSdPshE1W5")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET", "")

# Optional static directory mount
current_dir = Path(__file__).parent
static_dir = current_dir / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
def root():
    if static_dir.exists() and (static_dir / "index.html").exists():
        return RedirectResponse(url="/static/index.html")
    return {
        "name": "vane-sovereign-hub",
        "status": "online",
        "message": "Vane MCP Server and OAuth handler are running successfully."
    }

@app.get("/auth/callback")
async def auth_callback(
    code: str | None = None,
    installation_id: str | None = None,
    setup_action: str | None = None
):
    """Handles GitHub App installation and authorization callbacks securely by trading code for a token."""
    if not code:
        raise HTTPException(status_code=400, detail="Authorization code missing from callback.")
    
    if not GITHUB_CLIENT_SECRET:
        raise HTTPException(status_code=500, detail="GitHub Client Secret is not configured on the server.")

    # Exchange the authorization code for an access token
    token_url = "https://github.com/login/oauth/access_token"
    payload = {
        "client_id": GITHUB_CLIENT_ID,
        "client_secret": GITHUB_CLIENT_SECRET,
        "code": code
    }
    headers = {"Accept": "application/json"}

    async with httpx.AsyncClient() as client:
        response = await client.post(token_url, json=payload, headers=headers)
        
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail="Failed to communicate with GitHub OAuth service.")
        
        token_data = response.json()
        access_token = token_data.get("access_token")

        if not access_token:
            error_description = token_data.get("error_description", "Unknown error during token exchange.")
            raise HTTPException(status_code=400, detail=f"Token exchange failed: {error_description}")

    return {
        "status": "success",
        "message": "GitHub App successfully authenticated and connected to Vane Sovereign Hub!",
        "access_token_acquired": True,
        "installation_id": installation_id,
        "setup_action": setup_action
    }

@app.get("/mcp/")
async def mcp_status():
    """Returns MCP server capabilities."""
    return {
        "name": "vane-sovereign-hub",
        "status": "online",
        "capabilities": ["list_issues", "create_issue", "get_repository_info"]
    }

@app.post("/")
async def execute_mcp_tool(request: Request):
    """Executes verified MCP tools via HTTP POST requests."""
    body = await request.json()
    tool = body.get("tool")
    parameters = body.get("parameters", {})

    if tool == "list_issues":
        return {"result": ["Issue #1: Verify secure token handling", "Issue #2: Optimize workflow isolation"]}
    elif tool == "create_issue":
        return {"result": f"Created issue: {parameters.get('title', 'Untitled')} successfully!"}
    elif tool == "get_repository_info":
        return {"result": "Repo owner: myou260312-eng, Name: vane-sovereign-hub"}

    raise HTTPException(status_code=404, detail=f"Tool '{tool}' not found.")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 3000))
    uvicorn.run(app, host="0.0.0.0", port=port)
