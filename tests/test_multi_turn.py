#!/usr/bin/env python3
"""Test: Multi-turn conversation. Run: python3 tests/test_multi_turn.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, chat

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    # Turn 1
    r1 = chat.send_message(page, "我最喜欢的数字是42。请记住。")
    assert len(r1) > 0
    print(f"✅ Turn 1 ({len(r1)} chars)")

    # Turn 2 — recall
    r2 = chat.continue_conversation(page, "我刚才说的数字是多少？")
    assert "42" in r2, f"Expected 42 in response: {r2[:80]}"
    print(f"✅ Turn 2: contains 42 — {r2[:60]}")

    # Turn 3 — compute
    r3 = chat.continue_conversation(page, "那个数字乘以2等于多少？")
    assert "84" in r3, f"Expected 84 in response: {r3[:80]}"
    print(f"✅ Turn 3: contains 84 — {r3[:60]}")

    gb.close_page()
print("✅ Multi-turn test passed")
