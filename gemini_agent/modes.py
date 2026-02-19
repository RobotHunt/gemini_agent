"""
Modes — switch between 快速 / 思考 / Pro modes.
"""

from playwright.sync_api import Page
import time

MODES = {
    "快速": "快速", "思考": "思考", "pro": "Pro", "Pro": "Pro",
    "quick": "快速", "think": "思考",
}


def get_mode(page: Page) -> str:
    """Get the current mode name."""
    btn = page.locator('button[aria-label="打开模式选择器"]')
    if btn.count() == 0:
        raise RuntimeError("Mode selector button not found")
    return btn.first.inner_text().strip()


def set_mode(page: Page, mode: str) -> str:
    """
    Set the Gemini mode. Returns the mode that was set.
    Handles the UI re-render after mode change.
    """
    target = MODES.get(mode, mode)

    # Check if already in target mode
    current = get_mode(page)
    if target in current:
        return target

    btn = page.locator('button[aria-label="打开模式选择器"]')
    btn.first.click()
    time.sleep(0.8)

    # Find and click the target mode option
    options = page.locator('[role="menuitemradio"]')
    for i in range(options.count()):
        opt = options.nth(i)
        text = opt.inner_text()
        if target in text:
            opt.click()
            # Wait for UI to settle after mode change
            time.sleep(2)
            # Re-verify
            try:
                new_mode = get_mode(page)
                return new_mode
            except Exception:
                return target

    page.keyboard.press("Escape")
    raise ValueError(f"Mode '{mode}' not found. Available: 快速, 思考, Pro")
