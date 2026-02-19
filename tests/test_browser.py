#!/usr/bin/env python3
"""Test: Browser connection. Run: python3 tests/test_browser.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser

with GeminiBrowser() as gb:
    page = gb.open_gemini()
    print(f"✅ Connected: title={page.title()}, url={page.url}")
    gb.close_page()
    print("✅ Page closed")
print("✅ Browser test passed")
