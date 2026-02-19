#!/usr/bin/env python3
"""Test: Conversation CRUD (list/rename/enter/delete).
Run: python3 tests/test_conversations.py"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gemini_agent import GeminiBrowser, chat, conversations

with GeminiBrowser() as gb:
    page = gb.open_gemini()

    # Step 1: Create a conversation
    print("Creating test conversation...")
    r = chat.send_message(page, "你好，这是测试对话管理的消息，请回复OK")
    assert len(r) > 0
    print(f"✅ Conversation created")
    time.sleep(2)

    # Step 2: List conversations
    convos = conversations.list_conversations(page)
    print(f"✅ Listed {len(convos)} conversations")
    if convos:
        for c in convos[:3]:
            print(f"   • {c['title']}")

    if not convos:
        print("⚠️  No conversations found — sidebar may not be visible")
        gb.close_page()
        sys.exit(0)

    test_title = convos[0]["title"]
    print(f"   Target: '{test_title}'")

    # Step 3: Rename
    new_name = f"agent-test-{int(time.time()) % 10000}"
    try:
        conversations.rename_conversation(page, test_title, new_name)
        print(f"✅ Renamed: '{test_title}' → '{new_name}'")
        test_title = new_name
    except Exception as e:
        print(f"❌ Rename failed: {e}")

    time.sleep(1)

    # Step 4: Enter conversation and continue chat
    try:
        gb.close_page()
        page = gb.open_gemini()
        time.sleep(2)
        conversations.enter_conversation(page, test_title)
        print(f"✅ Entered: '{test_title}'")

        r2 = chat.continue_conversation(page, "这是在重新进入对话后发的消息")
        print(f"✅ Continued chat ({len(r2)} chars)")
    except Exception as e:
        print(f"❌ Enter/continue failed: {e}")

    time.sleep(1)

    # Step 5: Delete
    try:
        gb.close_page()
        page = gb.open_gemini()
        time.sleep(2)
        conversations.delete_conversation(page, test_title)
        print(f"✅ Deleted: '{test_title}'")
    except Exception as e:
        print(f"❌ Delete failed: {e}")

    gb.close_page()
print("✅ Conversations test done")
