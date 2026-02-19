"""
Chat — send messages to Gemini and extract responses.
Optimized for speed with reduced delays and aggressive polling.
"""

from playwright.sync_api import Page
import time
import os

MAX_WAIT_SECS = 90
POLL_INTERVAL = 1  # reduced from 2s to 1s


def find_input(page: Page):
    """Find and return the Gemini input box (Quill.js editor)."""
    loc = page.locator('div.ql-editor[role="textbox"]')
    loc.wait_for(state="visible", timeout=15000)
    return loc


def send_message(page: Page, text: str) -> str:
    """
    Type a message and send. Returns response text.
    """
    input_box = find_input(page)
    pre_count = page.locator('model-response').count()

    import random
    input_box.first.click()
    time.sleep(0.1 + random.random() * 0.2)
    # Use fill for speed when possible, fallback to keyboard.type for CJK
    # Add slight random jitter to typing speed
    delay = 10 + random.randint(0, 20)
    page.keyboard.type(text, delay=delay)
    time.sleep(0.2 + random.random() * 0.3)

    _click_send(page)
    return wait_for_response(page, pre_count)


def continue_conversation(page: Page, text: str) -> str:
    """
    Send a follow-up message in an existing conversation.
    Same as send_message but semantically named for multi-turn use.
    """
    return send_message(page, text)


def _click_send(page: Page):
    """Click the send button."""
    for label in ["发送", "Send"]:
        btn = page.locator(f'button[aria-label*="{label}"]')
        if btn.count() > 0 and btn.first.is_visible():
            btn.first.click()
            return
    page.keyboard.press("Enter")


def wait_for_response(page: Page, pre_count: int = 0,
                      max_wait: int = MAX_WAIT_SECS,
                      poll: int = POLL_INTERVAL) -> str:
    """
    Poll until Gemini's response stabilizes.
    Uses aggressive polling (1s) with stability check.
    """
    answer = ""
    stable = 0

    for i in range(max_wait // poll):
        time.sleep(poll)
        try:
            if page.locator('model-response').count() <= pre_count:
                continue
            mrt = page.locator('.model-response-text')
            if mrt.count() == 0:
                continue
            current = mrt.last.inner_text().strip()
        except Exception:
            continue

        if len(current) > 0 and current == answer:
            stable += 1
            if stable >= 2:  # reduced from 3 to 2 for speed
                return answer
        else:
            answer = current
            stable = 0

    return answer


def save_response(text: str, filename: str, title: str = "",
                  base_dir: str = None) -> str:
    """Save response text to a Markdown file."""
    if not filename.endswith('.md'):
        filename += '.md'
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(base_dir)
    path = os.path.join(base_dir, filename)
    with open(path, "w", encoding="utf-8") as f:
        if title:
            f.write(f"# {title}\n\n")
        f.write(f"## Gemini 回复\n\n{text}\n")
    return path
