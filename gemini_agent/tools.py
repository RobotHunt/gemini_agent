"""
Tools — select Gemini tools (Deep Research, Video, Image, Canvas, 学习辅导).
Note: Tools are only available in 快速 mode.
"""

from playwright.sync_api import Page
import time

TOOL_NAMES = {
    "deep_research": "Deep Research",
    "video":         "制作视频",
    "image":         "生成图片",
    "canvas":        "Canvas",
    "tutoring":      "学习辅导",
    "深度研究":       "Deep Research",
    "制作视频":       "制作视频",
    "生成图片":       "生成图片",
    "学习辅导":       "学习辅导",
}


def _find_tools_button(page: Page):
    """Find the tools button with fallbacks."""
    # Primary
    btn = page.locator('button.toolbox-drawer-button')
    if btn.count() > 0 and btn.first.is_visible():
        return btn.first

    # Fallback by text
    all_btns = page.locator('button')
    for i in range(all_btns.count()):
        b = all_btns.nth(i)
        try:
            if b.is_visible() and b.inner_text().strip() == "工具":
                return b
        except Exception:
            continue

    return None


def select_tool(page: Page, tool: str) -> str:
    """
    Open tools panel and select a tool by name.
    Tools are only available in 快速 mode.
    """
    target = TOOL_NAMES.get(tool, tool)

    btn = _find_tools_button(page)
    if not btn:
        raise RuntimeError("Tools button (工具) not found. Ensure you are in 快速 mode.")

    btn.click()
    time.sleep(1)

    items = page.locator('.mat-mdc-list-item[class*="toolbox-drawer-item"]')
    for i in range(items.count()):
        item = items.nth(i)
        text = item.inner_text().strip()
        if target in text:
            item.click()
            time.sleep(1)
            return target

    page.keyboard.press("Escape")
    raise ValueError(f"Tool '{tool}' not found")


def get_available_tools(page: Page) -> list:
    """Open tools panel and return list of available tool names."""
    btn = _find_tools_button(page)
    if not btn:
        return []

    btn.click()
    time.sleep(1)

    items = page.locator('.mat-mdc-list-item[class*="toolbox-drawer-item"]')
    names = [items.nth(i).inner_text().strip() for i in range(items.count())]

    page.keyboard.press("Escape")
    return names
