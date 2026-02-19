#!/usr/bin/env python3
"""Test: GitHub code import. Run: python3 tests/test_code_import.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, chat, attachments

REPOS = [
    "https://github.com/python/docs-community",
    "https://github.com/python/python-docs-zh-cn",
]

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    imported = attachments.import_github_repos(page, REPOS)
    print(f"✅ Imported {len(imported)}/{len(REPOS)} repos: {imported}")

    if imported:
        input_box = chat.find_input(page)
        pre = page.locator('model-response').count()
        input_box.first.click()
        time.sleep(0.1)
        page.keyboard.type("简单总结一下导入的代码仓库", delay=10)
        time.sleep(0.2)
        chat._click_send(page)

        resp = chat.wait_for_response(page, pre)
        print(f"✅ Response ({len(resp)} chars): {resp[:120]}")

    gb.close_page()
print("✅ Code import test passed")
