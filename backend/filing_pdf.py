"""
filing_pdf.py — turns one SEC filing document (HTML) into a PDF for download.

LOCAL ONLY: api.py serves it only to the local launcher's backend. Headless
Chromium (Playwright) prints the page, so tables and images look as they do in
the reader. JavaScript stays off: the HTML is outside content. Each PDF is
cached next to the HTTP cache, because filings never change and a long 10-K
takes several seconds to print.
"""

from __future__ import annotations

from pathlib import Path

from marketdata.http_cache import DEFAULT_CACHE_DIR

_PDF_DIR = DEFAULT_CACHE_DIR / "filing_pdfs"


def filing_pdf(cache_key: str, html: str) -> bytes:
    """The PDF of ``html``; ``cache_key`` must be a safe file stem."""
    path: Path = _PDF_DIR / f"{cache_key}.pdf"
    if path.exists():
        return path.read_bytes()

    from playwright.sync_api import sync_playwright  # noqa: PLC0415 — heavy, local-only

    with sync_playwright() as p:
        try:
            # The installed Google Chrome: Playwright's own headless shell is
            # not always downloaded on this PC.
            browser = p.chromium.launch(channel="chrome")
        except Exception:  # noqa: BLE001
            browser = p.chromium.launch()
        try:
            page = browser.new_context(java_script_enabled=False).new_page()
            page.set_content(html, wait_until="load", timeout=60_000)
            pdf = page.pdf(
                format="Letter", print_background=True,
                margin={"top": "0.5in", "bottom": "0.5in", "left": "0.5in", "right": "0.5in"},
            )
        finally:
            browser.close()

    _PDF_DIR.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pdf)
    return pdf
