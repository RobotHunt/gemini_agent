#!/usr/bin/env python3
"""
Comprehensive test suite for gemini_agent package.
Tests: browser, modes, tools, chat, multi-image, code import, multi-turn, conversations.

Usage: python3 tests/test_all.py
"""

import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gemini_agent import GeminiBrowser, chat, modes, tools, attachments, conversations

PASS = "✅"
FAIL = "❌"
SKIP = "⏭️"
results = []
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def log(label, status, detail=""):
    print(f"  {status} {label}" + (f" — {detail}" if detail else ""))
    results.append((label, status, detail))


# ========== 1. BROWSER ==========
def test_browser():
    print("\n📦 1/8 Browser")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()
            assert "Gemini" in page.title()
            log("connect + open", PASS, f"title={page.title()}")
            gb.close_page()
        log("close", PASS)
    except Exception as e:
        log("browser", FAIL, str(e)[:120])


# ========== 2. MODES ==========
def test_modes():
    print("\n🎛️  2/8 Modes")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()
            for m in ["思考", "Pro", "快速"]:
                modes.set_mode(page, m)
                time.sleep(0.5)
                cur = modes.get_mode(page)
                ok = m in cur
                log(f"set_mode({m})", PASS if ok else FAIL, f"got={cur}")
            gb.close_page()
    except Exception as e:
        log("modes", FAIL, str(e)[:120])


# ========== 3. TOOLS ==========
def test_tools():
    print("\n🔧 3/8 Tools")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()
            avail = tools.get_available_tools(page)
            log("get_available_tools", PASS, f"{len(avail)}: {avail}")

            for key in ["deep_research", "video", "image", "canvas", "tutoring"]:
                gb.close_page()
                page = gb.open_gemini()
                try:
                    name = tools.select_tool(page, key)
                    log(f"select({key})", PASS, name)
                except Exception as e:
                    log(f"select({key})", FAIL, str(e)[:80])
            gb.close_page()
    except Exception as e:
        log("tools", FAIL, str(e)[:120])


# ========== 4. CHAT ==========
def test_chat():
    print("\n💬 4/8 Chat")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()
            t0 = time.time()
            resp = chat.send_message(page, "1+1=?")
            elapsed = time.time() - t0
            assert len(resp) > 0
            log("send_message", PASS, f"{elapsed:.1f}s, {len(resp)} chars: {resp[:60]}")

            path = chat.save_response(resp, "test_chat.md", "1+1=?", BASE)
            log("save_response", PASS, os.path.basename(path))
            gb.close_page()
    except Exception as e:
        log("chat", FAIL, str(e)[:120])


# ========== 5. MULTI-IMAGE UPLOAD ==========
def test_multi_image():
    print("\n🖼️  5/8 Multi-Image Upload")
    img1 = "/Users/mini/Downloads/BB1msIHC.jpeg"
    img2 = "/Users/mini/Downloads/1525981.png"

    if not (os.path.exists(img1) and os.path.exists(img2)):
        log("multi-image", SKIP, "images not found")
        return

    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()

            t0 = time.time()
            attachments.upload_files(page, [img1, img2])
            log("upload 2 images", PASS, f"{time.time()-t0:.1f}s")

            input_box = chat.find_input(page)
            pre = page.locator('model-response').count()
            input_box.first.click()
            time.sleep(0.1)
            page.keyboard.type("这两张图片分别是什么？简短回答", delay=10)
            time.sleep(0.2)
            chat._click_send(page)

            resp = chat.wait_for_response(page, pre)
            assert len(resp) > 0
            log("2-image question", PASS, f"{len(resp)} chars: {resp[:80]}")
            gb.close_page()
    except Exception as e:
        log("multi-image", FAIL, str(e)[:120])


# ========== 6. CODE IMPORT (GitHub) ==========
def test_code_import():
    print("\n📥 6/8 Code Import (GitHub)")
    repos = [
        "https://github.com/python/docs-community",
        "https://github.com/python/python-docs-zh-cn",
    ]
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()
            imported = attachments.import_github_repos(page, repos)
            log("import_github_repos", PASS if len(imported) > 0 else FAIL,
                f"{len(imported)}/{len(repos)} imported: {imported}")

            if len(imported) > 0:
                input_box = chat.find_input(page)
                pre = page.locator('model-response').count()
                input_box.first.click()
                time.sleep(0.1)
                page.keyboard.type("简单总结一下导入的代码仓库内容", delay=10)
                time.sleep(0.2)
                chat._click_send(page)

                resp = chat.wait_for_response(page, pre)
                if len(resp) > 0:
                    log("ask about repos", PASS, f"{len(resp)} chars: {resp[:80]}")
                else:
                    log("ask about repos", FAIL, "empty response")
            gb.close_page()
    except Exception as e:
        log("code_import", FAIL, str(e)[:120])


# ========== 7. MULTI-TURN CONVERSATION ==========
def test_multi_turn():
    print("\n🔄 7/8 Multi-Turn Conversation")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()

            # Turn 1
            r1 = chat.send_message(page, "我最喜欢的数字是42。请记住它。")
            assert len(r1) > 0
            log("turn 1 (set context)", PASS, f"{len(r1)} chars")

            # Turn 2 - follow-up referencing turn 1
            r2 = chat.continue_conversation(page, "我刚才说的数字是多少？")
            has_42 = "42" in r2
            log("turn 2 (recall)", PASS if has_42 else FAIL,
                f"{'contains 42' if has_42 else 'missing 42'}: {r2[:80]}")

            # Turn 3 - another follow-up
            r3 = chat.continue_conversation(page, "这个数字乘以2等于多少？")
            has_84 = "84" in r3
            log("turn 3 (compute)", PASS if has_84 else FAIL,
                f"{'contains 84' if has_84 else 'missing 84'}: {r3[:80]}")

            gb.close_page()
    except Exception as e:
        log("multi_turn", FAIL, str(e)[:120])


# ========== 8. CONVERSATIONS CRUD ==========
def test_conversations():
    print("\n📋 8/8 Conversations CRUD")
    try:
        with GeminiBrowser() as gb:
            page = gb.open_gemini()

            # First create a conversation by sending a message
            r = chat.send_message(page, "这是一个用于测试对话管理的消息。请简短回复。")
            assert len(r) > 0
            log("create conversation", PASS)

            time.sleep(2)

            # List conversations
            convos = conversations.list_conversations(page)
            log("list", PASS if len(convos) > 0 else FAIL,
                f"{len(convos)} conversations")
            if convos:
                for c in convos[:3]:
                    print(f"       • {c['title']}")

            if len(convos) == 0:
                log("rename/enter/delete", SKIP, "no conversations to test")
                gb.close_page()
                return

            # Find our test conversation (most recent one)
            test_title = convos[0]['title']
            log("target conversation", PASS, test_title)

            # Rename
            try:
                new_name = "test-agent-rename-" + str(int(time.time()))[-4:]
                conversations.rename_conversation(page, test_title, new_name)
                time.sleep(1)
                log("rename", PASS, f"'{test_title}' → '{new_name}'")
                test_title = new_name
            except Exception as e:
                log("rename", FAIL, str(e)[:80])

            # Navigate to a fresh page then try entering the conversation
            try:
                gb.close_page()
                page = gb.open_gemini()
                time.sleep(2)
                conversations.enter_conversation(page, test_title)
                log("enter", PASS, test_title)

                # Continue chatting in the entered conversation
                r2 = chat.continue_conversation(page, "你好，这条消息是在重新进入对话后发送的")
                log("continue after enter", PASS if len(r2) > 0 else FAIL,
                    f"{len(r2)} chars")
            except Exception as e:
                log("enter", FAIL, str(e)[:80])

            # Delete
            try:
                gb.close_page()
                page = gb.open_gemini()
                time.sleep(2)
                conversations.delete_conversation(page, test_title)
                time.sleep(1)
                log("delete", PASS, test_title)
            except Exception as e:
                log("delete", FAIL, str(e)[:80])

            gb.close_page()
    except Exception as e:
        log("conversations", FAIL, str(e)[:120])


# ========== MAIN ==========
def main():
    print("=" * 55)
    print("  🧪 gemini_agent 全面测试")
    print("=" * 55)

    test_browser()
    test_modes()
    test_tools()
    test_chat()
    test_multi_image()
    test_code_import()
    test_multi_turn()
    test_conversations()

    # Summary
    print("\n" + "=" * 55)
    passed = sum(1 for _, s, _ in results if s == PASS)
    failed = sum(1 for _, s, _ in results if s == FAIL)
    skipped = sum(1 for _, s, _ in results if s == SKIP)
    print(f"  结果: {passed}/{len(results)} 通过, {failed} 失败, {skipped} 跳过")
    if failed:
        print("\n  失败项:")
        for l, s, d in results:
            if s == FAIL:
                print(f"    ❌ {l}: {d}")
    print("=" * 55)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
