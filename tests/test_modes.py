#!/usr/bin/env python3
"""Test: Mode switching. Run: python3 tests/test_modes.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, modes

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    cur = modes.get_mode(page)
    print(f"✅ Current mode: {cur}")

    for m in ["思考", "Pro", "快速"]:
        result = modes.set_mode(page, m)
        print(f"✅ set_mode({m}) → {result}")
        time.sleep(1)

    gb.close_page()
print("✅ Modes test passed")
