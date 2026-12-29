"""Capture the local editor for the README using Playwright and Chromium."""
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"


def capture(page, url):
    def preview_only(route):
        request = route.request
        if request.method == "GET" or urlsplit(request.url).path == "/preview":
            route.continue_()
        else:
            route.abort()

    def save(name):
        page.mouse.move(0, 0)
        page.screenshot(path=OUT / f"{name}.png", full_page=True, animations="disabled")

    page.route("**/*", preview_only)
    # Documentation images show the connected state.
    page.route("**/status", lambda route: route.fulfill(json={
        "ready": True, "text": "USB ready",
        "hint": "SONiX Gaming Keyboard · Settings 03 · Display 02"}))
    page.goto(url)
    expect(page.locator("#state")).not_to_have_text("Checking USB")
    page.locator("#mood").select_option("done")
    page.locator("#petTitle").fill("CODEX")
    with page.expect_response(lambda r: r.url.endswith("/preview") and
                              "BUILD PASSED" in (r.request.post_data or "")) as response:
        page.locator("#petMessage").fill("BUILD PASSED")
    assert response.value.ok
    expect(page.locator("#estimate")).to_contain_text("Est. upload")
    page.locator("#petMessage").blur()
    expect(page.locator("#frame")).to_have_text("2 / 4")
    save("screen")
    page.locator('[data-page="effect"]').click()
    page.get_by_role("button", name="Rainbow", exact=True).click()
    page.wait_for_timeout(350)
    save("lighting")
    page.locator('[data-page="base"]').click()
    page.locator("#quick").select_option("kde")
    page.locator("#quick").blur()
    save("keymap")
    page.locator('[data-page="settings"]').click()
    expect(page.locator("#osInfo")).not_to_be_empty()
    save("settings")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    app = subprocess.Popen(
        [sys.executable, "-B", "-u", "source", "--no-browser"],
        cwd=ROOT, stdout=subprocess.PIPE, text=True, errors="replace",
    )
    try:
        print(app.stdout.readline().strip())
        url = app.stdout.readline().split()[0]
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=sys.argv[1] if len(sys.argv) > 1 else None)
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            capture(page, url)
            browser.close()
    finally:
        app.terminate()
        app.wait()


if __name__ == "__main__":
    main()
