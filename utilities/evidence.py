import json
from html import escape


def save_evidence(folder, history, playwright, screenshot, logger):
    report = json.dumps(history, indent=2)
    (folder / "requests.json").write_text(report, encoding="utf-8")
    if not screenshot:
        return
    try:
        with playwright.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 850, "height": 400})
            page.set_content(
                "<body style='background:#102337;color:#dceaf4;padding:28px'>"
                "<h1 style='color:#70e0bc'>Orders API · Request history</h1>"
                f"<pre style='font-size:18px;white-space:pre-wrap'>{escape(report)}</pre>"
            )
            page.screenshot(path=folder / "response.png", full_page=True)
    except Exception:
        logger.exception("Screenshot unavailable. Check the Chromium installation.")
