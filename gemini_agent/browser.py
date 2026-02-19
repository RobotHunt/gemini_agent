"""
Browser management — CDP connection and Gemini page lifecycle.
Optimized for speed with reduced wait times.
"""

from playwright.sync_api import sync_playwright, Page, BrowserContext
import time

CDP_URL = "http://localhost:9222"
PAGE_LOAD_WAIT = 6  # reduced from 8


def check_chrome_ready(cdp_url: str = CDP_URL) -> bool:
    """Check if Chrome debug port is reachable."""
    import urllib.request
    try:
        urllib.request.urlopen(f"{cdp_url}/json/version", timeout=3)
        return True
    except Exception:
        return False


class GeminiBrowser:
    """Manages CDP connection to Chrome and Gemini page lifecycle."""

    def __init__(self, cdp_url: str = CDP_URL, load_wait: int = PAGE_LOAD_WAIT):
        self.cdp_url = cdp_url
        self.load_wait = load_wait
        self._pw = None
        self._browser = None
        self._context = None
        self._page = None

    def connect(self) -> "GeminiBrowser":
        """Connect to Chrome via CDP."""
        if not check_chrome_ready(self.cdp_url):
            raise ConnectionError(
                f"Chrome debug port not reachable at {self.cdp_url}. "
                "Run ./start_chrome.sh first."
            )
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.connect_over_cdp(self.cdp_url)
        self._context = self._browser.contexts[0]
        
        # Anti-detection: Hide navigator.webdriver
        self._context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        return self

    def open_gemini(self, url: str = "https://gemini.google.com/app") -> Page:
        """Open a new Gemini page or reuse existing one."""
        if not self._context:
            self.connect()

        # Try to find an existing Gemini page
        for page in self._context.pages:
            if url in page.url:
                self._page = page
                print(f"🔄 Reusing existing Gemini tab: {page.url}")
                break
        
        if not self._page:
            self._page = self._context.new_page()
            self._page.goto(url, wait_until="domcontentloaded")
        # Wait for the input box to appear instead of fixed sleep
        try:
            self._page.locator('div.ql-editor[role="textbox"]').wait_for(
                state="visible", timeout=self.load_wait * 1000
            )
        except Exception:
            time.sleep(self.load_wait)
        return self._page

    @property
    def page(self) -> Page:
        return self._page

    @property
    def context(self) -> BrowserContext:
        return self._context

    def close_page(self):
        if self._page:
            self._page.close()
            self._page = None

    def close(self):
        self.close_page()
        if self._pw:
            self._pw.stop()
            self._pw = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, *args):
        self.close()
