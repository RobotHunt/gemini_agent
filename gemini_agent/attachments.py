"""
Attachments — upload files and import GitHub repos to Gemini.
"""

from playwright.sync_api import Page
import time
from typing import List, Union


def _open_plus_menu(page: Page):
    """Click the + button to open the attachment menu."""
    # Ensure we are in Quick mode as upload menu might be hidden in other modes
    try:
        from . import modes
        modes.set_mode(page, "快速")
        time.sleep(1)
    except Exception:
        pass  # ignore if mode switching fails, try anyway

    btn = page.locator('button[aria-label="打开文件上传菜单"]')
    if btn.count() == 0:
        raise RuntimeError("Upload menu button (+) not found. Ensure you are in '快速' mode.")
    btn.first.click()
    time.sleep(0.5)


def upload_files(page: Page, file_paths: Union[str, List[str]]) -> bool:
    """
    Upload one or more files via the + menu → 上传文件.
    Supports images, documents, data files, code files.
    Multiple files can be selected at once.
    """
    if isinstance(file_paths, str):
        file_paths = [file_paths]

    _open_plus_menu(page)

    upload_btn = page.get_by_text("上传文件")
    if upload_btn.count() == 0:
        page.keyboard.press("Escape")
        raise RuntimeError("'上传文件' menu item not found")

    with page.expect_file_chooser(timeout=5000) as fc_info:
        upload_btn.first.click()

    file_chooser = fc_info.value
    file_chooser.set_files(file_paths)
    time.sleep(2)  # wait for upload processing
    return True


def import_github_repos(page: Page, urls: Union[str, List[str]]) -> List[str]:
    """
    Import GitHub repos via + menu → 导入代码.
    Accepts one or more GitHub URLs. Each URL is submitted one at a time
    (Gemini's UI supports one repo per import action).
    Returns list of successfully imported URLs.
    """
    if isinstance(urls, str):
        urls = [urls]

    imported = []
    for url in urls:
        _open_plus_menu(page)

        code_btn = page.locator('[data-test="code-import-button"]')
        if code_btn.count() == 0:
            code_btn = page.get_by_text("导入代码")
        if code_btn.count() == 0:
            page.keyboard.press("Escape")
            continue

        code_btn.first.click()
        time.sleep(1)

        # Find the GitHub URL input
        url_input = page.locator('input[aria-label="GitHub 代码库或分支网址"]')
        if url_input.count() == 0:
            url_input = page.locator('input[placeholder*="github.com"]')
        if url_input.count() == 0:
            page.keyboard.press("Escape")
            continue

        url_input.first.fill(url)
        time.sleep(0.3)

        # Click the confirm/import button in the dialog
        # Look for a primary action button
        confirm = page.locator('mat-dialog-container button.mat-mdc-button-base')
        for i in range(confirm.count()):
            btn = confirm.nth(i)
            text = btn.inner_text().strip()
            if text in ["导入", "Import", "确认", "确定"]:
                btn.click()
                time.sleep(3)
                imported.append(url)
                break
        else:
            # Try pressing Enter on the input
            url_input.first.press("Enter")
            time.sleep(3)
            imported.append(url)

    return imported
