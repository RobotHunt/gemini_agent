#!/usr/bin/env python3
"""Test: Tool selection. Run: python3 tests/test_tools.py
Note: Tools only work in 快速 mode."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, tools, modes

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    # Ensure we're in 快速 mode (tools only available there)
    modes.set_mode(page, "快速")
    time.sleep(1)

    avail = tools.get_available_tools(page)
    print(f"✅ Available tools: {avail}")

    # Test one tool (to minimize page opens)
    name = tools.select_tool(page, "deep_research")
    print(f"✅ Selected: {name}")

    gb.close_page()
print("✅ Tools test passed")
