#!/usr/bin/env python3
"""Test: Chat send/receive. Run: python3 tests/test_chat.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, chat

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    t0 = time.time()
    resp = chat.send_message(page, "1+1=?")
    elapsed = time.time() - t0
    assert len(resp) > 0, "Empty response"
    print(f"✅ Response in {elapsed:.1f}s ({len(resp)} chars): {resp[:80]}")

    path = chat.save_response(resp, "test_chat.md", "1+1=?", BASE)
    print(f"✅ Saved to {path}")

    gb.close_page()
print("✅ Chat test passed")
