"""
Conversations — list, rename, enter, and delete Gemini conversations.
"""

from playwright.sync_api import Page
import time


def _ensure_sidebar_open(page: Page):
    """Ensure the sidebar is open so conversations are visible."""
    # Check if sidebar is expanded
    # Look for the nav element
    is_open = page.evaluate('''() => {
        const nav = document.querySelector('mat-sidenav, [role="navigation"]');
        if (!nav) return true; // Can't find it, assume open or different layout
        const rect = nav.getBoundingClientRect();
        return rect.width > 50 && nav.style.visibility !== 'hidden';
    }''')

    if not is_open:
        # Click menu button to toggle
        menu_btn = page.locator('button[data-test-id="navigation-menu-button"]')
        if menu_btn.count() == 0:
            menu_btn = page.locator('button[aria-label*="Menu"], button[aria-label*="菜单"]')
        
        if menu_btn.count() > 0 and menu_btn.first.is_visible():
            menu_btn.first.click()
            time.sleep(1)


def list_conversations(page: Page, max_count: int = 20) -> list:
    """
    Return a list of conversation titles from the sidebar.
    Each item is a dict with 'title' and 'index'.
    """
    _ensure_sidebar_open(page)
    
    items = page.evaluate('''(maxCount) => {
        const results = [];
        // Use conversation links directly
        const links = document.querySelectorAll('a[href*="/app/"]');
        let count = 0;
        
        for (const link of links) {
            if (count >= maxCount) break;
            
            // The title is usually inside the link or a child div
            let title = link.textContent?.trim() || '';
            // Clean up newlines and extra spaces
            title = title.replace(/\\s+/g, ' ');
            
            if (title && title !== 'Gemini' && !title.includes('Upgrade')) {
                 results.push({title: title, index: count});
                 count++;
            }
        }
        return results;
    }''', max_count)
    return items


def _open_conversation_menu(page: Page, title: str):
    """Hover over a conversation and click the 3-dot menu."""
    _ensure_sidebar_open(page)
    
    # Use Playwright's locator filtering to find the list item containing the title
    # Then find the button within that item
    
    # Try common container classes for list items
    # Found in debug: div.conversation-items-container
    for container_sel in ['.conversation-items-container', '.mat-mdc-list-item', 'li', '[role="listitem"]']:
        # Filter for items containing the title text
        items = page.locator(container_sel).filter(has_text=title)
        
        count = items.count()
        for i in range(count):
            item = items.nth(i)
            # Find the button inside - handle both data-test and data-test-id
            btn = item.locator('button[data-test="actions-menu-button"], button[data-test-id="actions-menu-button"]')
            if btn.count() == 0:
                 # Fallback: look for button with aria-label containing "更多选项" or "More options"
                 btn = item.locator('button[aria-label*="更多选项"], button[aria-label*="More options"]')
            
            if btn.count() > 0:
                try:
                    # Hover the CONTAINER to reveal the button
                    item.hover()
                    time.sleep(0.3)
                    btn.first.click()
                    time.sleep(0.5)
                    return True
                except Exception:
                    continue

    raise ValueError(f"Conversation '{title}' not found in sidebar")


def rename_conversation(page: Page, title: str, new_title: str) -> bool:
    """Rename a conversation via 3-dot menu → 重命名."""
    _open_conversation_menu(page, title)

    # Find rename in the context menu
    rename_opt = None
    for text in ["重命名", "Rename"]:
        loc = page.get_by_text(text, exact=True)
        if loc.count() > 0:
            rename_opt = loc.first
            break

    if not rename_opt:
        # Try menu items
        menu_items = page.locator('[role="menuitem"]')
        for i in range(menu_items.count()):
            item = menu_items.nth(i)
            if "重命名" in item.inner_text() or "Rename" in item.inner_text():
                rename_opt = item
                break

    if not rename_opt:
        page.keyboard.press("Escape")
        raise RuntimeError("Rename option not found")

    rename_opt.click()
    time.sleep(0.5)

    # The title becomes editable - find the input
    # Try various selectors
    edit = None
    for sel in [
        'input[aria-label*="重命名"]',
        'input[aria-label*="Rename"]',
        'input[type="text"][value]',
        '.editing-title input',
        'input.rename-input',
    ]:
        loc = page.locator(sel)
        if loc.count() > 0 and loc.first.is_visible():
            edit = loc.first
            break

    if not edit:
        # Try focused element
        edit = page.locator(':focus')
        if edit.count() == 0:
            raise RuntimeError("Rename input not found")

    edit.fill("")
    edit.fill(new_title)
    time.sleep(0.2)
    page.keyboard.press("Enter")
    time.sleep(0.5)
    return True


def enter_conversation(page: Page, title: str) -> bool:
    """Click on a conversation in the sidebar to enter it."""
    # Find sidebar links containing the title
    links = page.evaluate('''(title) => {
        const all = document.querySelectorAll('a[href*="/app/"]');
        for (const a of all) {
            if (a.textContent.includes(title)) {
                a.click();
                return true;
            }
        }
        return false;
    }''', title)

    if links:
        time.sleep(3)
        return True

    raise ValueError(f"Conversation '{title}' not found")


def delete_conversation(page: Page, title: str) -> bool:
    """Delete a conversation via 3-dot menu → 删除."""
    _open_conversation_menu(page, title)

    # Find delete option
    delete_opt = None
    for text in ["删除", "Delete"]:
        loc = page.get_by_text(text, exact=True)
        if loc.count() > 0:
            delete_opt = loc.first
            break

    if not delete_opt:
        menu_items = page.locator('[role="menuitem"]')
        for i in range(menu_items.count()):
            item = menu_items.nth(i)
            t = item.inner_text()
            if "删除" in t or "Delete" in t:
                delete_opt = item
                break

    if not delete_opt:
        page.keyboard.press("Escape")
        raise RuntimeError("Delete option not found")

    delete_opt.click()
    time.sleep(0.5)

    # Confirm deletion dialog
    for text in ["删除", "确认", "确定", "Delete"]:
        btn = page.get_by_role("button", name=text)
        if btn.count() > 0 and btn.first.is_visible():
            btn.first.click()
            time.sleep(1)
            return True

    # Try any visible primary button in dialog
    dialog_btns = page.locator('mat-dialog-container button')
    for i in range(dialog_btns.count()):
        b = dialog_btns.nth(i)
        if b.is_visible() and ("删除" in b.inner_text() or "Delete" in b.inner_text()):
            b.click()
            time.sleep(1)
            return True

    return True  # No confirmation needed
