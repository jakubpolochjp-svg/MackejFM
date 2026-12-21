"""Capture matched WebGL menu views on software rendering. No driving benchmark."""
import json
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


class GameFiles(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        target = Path(super().translate_path(path)).resolve()
        if target == ROOT / "Frydek-Mistek.html" or target.is_relative_to(ROOT / "fm-data"):
            return str(target)
        return str(ROOT / "404.invalid")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)


def capture(browser, url, mode):
    page = browser.new_page(viewport={"width": 960, "height": 540}, timezone_id="UTC")
    # Fix local game time across both runs. RAF and performance.now still advance.
    page.clock.set_fixed_time("2026-12-21T19:30:00Z")
    page.set_default_timeout(480000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(f"{url}#squarebench=1&pilot=0&squaregfx2=1&squaregfx5={mode}",
              wait_until="domcontentloaded")
    page.wait_for_function("!document.querySelector('#menu').inert")
    page.add_style_tag(content="body > *:not(#stage){display:none!important}")
    page.wait_for_timeout(3000)
    page.screenshot(path=OUT / f"plaza{mode}.png")
    result = page.evaluate("FM_SQUARE_BENCH(15)")
    result.update(gameHour=19.5, browser=browser.version, software="SwiftShader", errors=errors)
    (OUT / f"plaza{mode}.json").write_text(json.dumps(result, indent=2))
    print(result, flush=True)
    page.close()
    if errors:
        raise RuntimeError(errors)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), GameFiles) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
        try:
            for mode in (1, 0):
                capture(browser, f"http://127.0.0.1:{server.server_port}/Frydek-Mistek.html", mode)
        finally:
            browser.close()
            server.shutdown()
