#!/usr/bin/env python3
"""
Simple test script to interact with the MCP server tools directly.
This simulates what an AI assistant would do when calling MCP tools.
"""

import asyncio
import sys
import os

# Add the current directory to Python path so we can import main
sys.path.insert(0, os.path.dirname(__file__))

from main import get_last_commit_diff, precommit_and_commit, push_to_remote


async def test_tools():
    """Test all available MCP tools."""
    print("🧪 Testing MCP Tools")
    print("=" * 50)

    # Test 1: Get last commit diff
    print("\n1️⃣ Testing get_last_commit_diff...")
    try:
        diff = await get_last_commit_diff()
        print("✅ Success!")
        print(f"Diff preview: {diff[:200]}..." if len(diff) > 200 else diff)
    except Exception as e:
        print(f"❌ Error: {e}")

    # Test 2: Test commit (with a safe test message)
    print("\n2️⃣ Testing precommit_and_commit...")
    try:
        # Only test if there are changes to commit
        result = await precommit_and_commit("Test commit from MCP tool tester")
        print("✅ Success!")
        print(f"Result: {result}")
    except Exception as e:
        print(f"❌ Error (expected if no changes): {e}")

    # Test 3: Available tools info
    print("\n3️⃣ Available tools:")
    print("  • get_last_commit_diff: Return diff of the latest commit")
    print("  • precommit_and_commit: Format code with Black, stage, and commit")
    print("  • push_to_remote: Push commits to a remote")

    print("\n" + "=" * 50)
    print("🎉 MCP Server test complete!")


if __name__ == "__main__":
    asyncio.run(test_tools())
