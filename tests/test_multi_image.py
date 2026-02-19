#!/usr/bin/env python3
"""Test: Multi-image upload. Run: python3 tests/test_multi_image.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, chat, attachments

IMAGES = [
    "/Users/mini/Downloads/BB1msIHC.jpeg",
    "/Users/mini/Downloads/1525981.png",
]

for img in IMAGES:
    assert os.path.exists(img), f"Image not found: {img}"

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    attachments.upload_files(page, IMAGES)
    print(f"✅ Uploaded {len(IMAGES)} images")

    input_box = chat.find_input(page)
    pre = page.locator('model-response').count()
    input_box.first.click()
    time.sleep(0.1)
    page.keyboard.type("这两张图片分别是什么？简短回答", delay=10)
    time.sleep(0.2)
    chat._click_send(page)

    resp = chat.wait_for_response(page, pre)
    assert len(resp) > 0, "Empty response"
    print(f"✅ Response ({len(resp)} chars): {resp[:120]}")

    gb.close_page()
print("✅ Multi-image test passed")
