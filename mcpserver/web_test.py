#!/usr/bin/env python3
"""
Simple web interface to test MCP tools via browser.
Run this and visit http://localhost:8002 to test your MCP tools.
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import asyncio
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from main import mcp

app = FastAPI(
    title="MCP Tool Tester", description="Test your MCP tools via web interface"
)


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the test interface."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>MCP Tool Tester</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #333; text-align: center; }
            .tool { margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 5px; background: #fafafa; }
            .tool h3 { margin-top: 0; color: #2c5aa0; }
            button { background: #2c5aa0; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #1e3d6f; }
            .result { margin-top: 15px; padding: 15px; background: #e8f4fd; border-left: 4px solid #2c5aa0; border-radius: 3px; }
            .error { background: #ffeaea; border-left-color: #d32f2f; }
            input[type="text"] { width: 300px; padding: 8px; margin: 5px; border: 1px solid #ddd; border-radius: 3px; }
            pre { background: #f8f8f8; padding: 10px; border-radius: 3px; overflow-x: auto; white-space: pre-wrap; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧪 MCP Tool Tester</h1>
            <p>Test your MCP server tools directly from the browser!</p>
            
            <div class="tool">
                <h3>📊 get_last_commit_diff</h3>
                <p>Get the diff of the latest commit in your repository.</p>
                <button onclick="testTool('get_last_commit_diff')">Test Tool</button>
                <div id="result_get_last_commit_diff"></div>
            </div>
            
            <div class="tool">
                <h3>💾 precommit_and_commit</h3>
                <p>Format code with Black, stage, and commit with a message.</p>
                <input type="text" id="commit_message" placeholder="Enter commit message" value="Test commit from web interface">
                <button onclick="testCommit()">Test Tool</button>
                <div id="result_precommit_and_commit"></div>
            </div>
            
            <div class="tool">
                <h3>🚀 push_to_remote</h3>
                <p>Push commits to a remote repository.</p>
                <input type="text" id="remote_name" placeholder="Remote name" value="origin">
                <input type="text" id="branch_name" placeholder="Branch name" value="main">
                <button onclick="testPush()">Test Tool</button>
                <div id="result_push_to_remote"></div>
            </div>
        </div>

        <script>
            async function testTool(toolName, params = {}) {
                const resultDiv = document.getElementById(`result_${toolName}`);
                resultDiv.innerHTML = '<p>🔄 Testing...</p>';
                
                try {
                    const response = await fetch(`/test/${toolName}`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(params)
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        resultDiv.innerHTML = `<div class="result">✅ Success!<pre>${result.data}</pre></div>`;
                    } else {
                        resultDiv.innerHTML = `<div class="result error">❌ Error: ${result.error}</div>`;
                    }
                } catch (error) {
                    resultDiv.innerHTML = `<div class="result error">❌ Network Error: ${error.message}</div>`;
                }
            }
            
            function testCommit() {
                const message = document.getElementById('commit_message').value;
                testTool('precommit_and_commit', { message });
            }
            
            function testPush() {
                const remote = document.getElementById('remote_name').value;
                const branch = document.getElementById('branch_name').value;
                testTool('push_to_remote', { remote_name: remote, branch });
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/test/{tool_name}")
async def test_tool(tool_name: str, request: Request):
    """Test a specific MCP tool."""
    try:
        params = await request.json()

        if tool_name == "get_last_commit_diff":
            result = await mcp.call_tool("get_last_commit_diff", {})
        elif tool_name == "precommit_and_commit":
            message = params.get("message", "Test commit")
            result = await mcp.call_tool("precommit_and_commit", {"message": message})
        elif tool_name == "push_to_remote":
            remote_name = params.get("remote_name", "origin")
            branch = params.get("branch", "main")
            result = await mcp.call_tool(
                "push_to_remote", {"remote_name": remote_name, "branch": branch}
            )
        else:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}

        return {"success": True, "data": result}

    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    import uvicorn

    print("🌐 Starting MCP Tool Tester on http://localhost:8002")
    print("Visit the URL in your browser to test your MCP tools!")
    uvicorn.run(app, host="0.0.0.0", port=8002)
