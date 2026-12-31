"""Check the offline preview with the hosted runner's Chrome installation."""
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path(__file__).resolve().parents[1] / "site"
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
    for width, height in [(390, 844), (1440, 900)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto((site / "index.html").as_uri())
        for i, status in enumerate(["MATCH", "STALE", "UNKNOWN"]):
            page.locator(".steps button").nth(i).click()
            assert page.locator(".result strong").inner_text() == status
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator(".steps button").nth(1).click()
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        page.screenshot(path=site / f"preview-{width}.png", full_page=True)
        page.locator("video").evaluate("v => v.play()")
        page.wait_for_function("document.querySelector('video').currentTime > 0.1", timeout=10000)
        print("Playback and terminal verified", width)
        page.close()
    browser.close()
