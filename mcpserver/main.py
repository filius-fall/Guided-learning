from mcp.server.fastmcp import FastMCP
from git import Repo, GitCommandError
import subprocess
import os


# Locate repo root automatically
def find_repo_root(path):
    current = os.path.abspath(path)
    while current != os.path.dirname(current):
        if os.path.isdir(os.path.join(current, ".git")):
            return current
        current = os.path.dirname(current)
    raise RuntimeError("No git repository found")


REPO_PATH = find_repo_root(os.getcwd())
repo = Repo(REPO_PATH)

mcp = FastMCP("git-tools-mcp")


@mcp.tool()
def get_last_commit_diff() -> str:
    """Return diff of the latest commit."""
    try:
        commit = repo.head.commit
        if commit.parents:
            diffs = commit.diff(commit.parents[0], create_patch=True)
        else:
            # For initial commit, diff against empty tree
            diffs = commit.diff(
                "4b825dc642cb6eb9a060e54bf8d69288fbee4904", create_patch=True
            )
        return "\n\n".join(d.diff.decode(errors="ignore") for d in diffs)
    except Exception as e:
        return f"Error getting diff: {e}"


@mcp.tool()
def precommit_and_commit(message: str) -> str:
    """Format the code with Black, stage, and commit using the message."""
    try:
        subprocess.run(["black", REPO_PATH], check=True)
        repo.git.add(A=True)
        commit = repo.index.commit(message)
        return f"Committed: {commit.hexsha}"
    except (subprocess.CalledProcessError, GitCommandError) as e:
        return f"Error: {e}"


@mcp.tool()
def push_to_remote(remote_name: str = "origin", branch: str = "main") -> str:
    """Push commits to a remote."""
    try:
        remote = repo.remote(remote_name)
        result = remote.push(branch)
        status = "; ".join(str(r.summary) for r in result)
        return f"Pushed to {remote_name}/{branch}: {status}"
    except GitCommandError as e:
        return f"Push failed: {e}"
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    import uvicorn

    print("🌐 Starting MCP Tool Tester on http://localhost:8004")
    print("Visit the URL in your browser to test your MCP tools!")
    uvicorn.run("main:mcp", host="127.0.0.1", port=8004, reload=True)
