from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp('http://localhost:9222')
    context = browser.contexts[0]
    page = context.new_page()
    page.goto('https://gemini.google.com/app', wait_until='domcontentloaded')
    time.sleep(5)
    
    # Inspect first conversation item
    html = page.evaluate('''() => {
        const links = document.querySelectorAll('a[href*="/app/"]');
        if (links.length > 0) {
            const link = links[0];
            // Walk up to find the main container (li or mat-list-item)
            let el = link;
            while (el && !el.tagName.toLowerCase().includes('list-item') && el.tagName !== 'LI') {
                el = el.parentElement;
                if (!el || el === document.body) break;
            }
            // If walked too far up, fallback to link parent
            if (!el || el === document.body) el = link.parentElement;
            
            return {
                foundTag: el.tagName,
                outerHTML: el.outerHTML
            };
        }
        return 'No links found';
    }''')
    
    print("--- HTML OUTPUT ---")
    if isinstance(html, dict):
        print(f"Tag: {html['foundTag']}")
        print(html['outerHTML'][:3000])
    else:
        print(html)
    print("-------------------")
    page.close()
