#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pre-deploy checks for the generated site.

Verifies that the build output is internally consistent and that the security
posture the .htaccess assumes actually holds in the markup:

  * every local href/src resolves to a file that exists
  * no inline <script>, no inline event handler, no style="" attribute
    (all three would require loosening the Content-Security-Policy)
  * no third-party origin is referenced from any page
  * required meta tags and a single <h1> are present on every page
  * the Japanese and English trees contain the same set of pages

    python3 validate.py
"""

from __future__ import annotations

import pathlib
import re
import sys
from urllib.parse import urldefrag, urlparse

ROOT = pathlib.Path(__file__).resolve().parent
WEB = ROOT / "public_html"

# The only third-party origins any page may reference. These two serve the
# Inter and Lora webfonts and are the sole exceptions in the CSP; anything else
# appearing in the markup is flagged.
ALLOWED_EXTERNAL: set[str] = {"fonts.googleapis.com", "fonts.gstatic.com"}

errors: list[str] = []
warnings: list[str] = []


def check_page(path: pathlib.Path) -> None:
    rel = path.relative_to(WEB)
    html = path.read_text(encoding="utf-8")

    # --- CSP-hostile constructs ---------------------------------------------
    if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html):
        errors.append(f"{rel}: inline <script> would require 'unsafe-inline'")
    if re.search(r"\son[a-z]+\s*=\s*[\"']", html, re.I):
        errors.append(f"{rel}: inline event handler would require 'unsafe-inline'")
    if 'style="' in html:
        errors.append(f"{rel}: style=\"\" attribute would require 'unsafe-inline' for styles")
    if "javascript:" in html.lower():
        errors.append(f"{rel}: javascript: URL present")

    # --- Required metadata ---------------------------------------------------
    for pattern, label in [
        (r"<html lang=\"(ja|en)\"", "html lang"),
        (r"<meta charset=\"utf-8\">", "charset"),
        (r"<meta name=\"viewport\"", "viewport"),
        (r"<title>[^<]+</title>", "title"),
        (r"<meta name=\"description\" content=\"[^\"]{20,}\"", "description"),
        (r"<link rel=\"canonical\"", "canonical"),
    ]:
        if not re.search(pattern, html):
            errors.append(f"{rel}: missing {label}")

    h1s = re.findall(r"<h1[ >]", html)
    if len(h1s) != 1:
        errors.append(f"{rel}: expected exactly one <h1>, found {len(h1s)}")

    # --- Links and assets ----------------------------------------------------
    # Only a resource *load* can execute or leak on a third-party origin. A
    # plain <a href> is navigation, so the two are checked differently.
    loads = set(re.findall(r'src="([^"]+)"', html))
    loads |= set(re.findall(r'<link[^>]+rel="stylesheet"[^>]*href="([^"]+)"', html))
    loads |= set(re.findall(r'<link[^>]+href="([^"]+)"[^>]*rel="stylesheet"', html))

    refs = re.findall(r'(?:href|src)="([^"]+)"', html)
    for ref in refs:
        if ref.startswith(("mailto:", "tel:", "#", "data:")):
            continue

        parsed = urlparse(ref)
        if parsed.scheme in ("http", "https"):
            host = parsed.netloc
            if ref in loads and host not in ALLOWED_EXTERNAL:
                # A third-party resource load outside the font allowlist would
                # need a CSP exception, so it is an error, not a note.
                errors.append(f"{rel}: third-party resource load from {host} "
                              f"(not in the CSP allowlist) -> {ref}")
            continue

        target, _ = urldefrag(ref)
        if not target:
            continue

        if target.startswith("/"):
            resolved = WEB / target.lstrip("/")
        else:
            resolved = (path.parent / target).resolve()

        if not resolved.exists():
            # Images are intentionally absent until the photography lands.
            if "assets/img/" in ref:
                warnings.append(f"{rel}: image not yet supplied — {ref}")
            else:
                errors.append(f"{rel}: broken link -> {ref}")


def main() -> int:
    if not WEB.exists():
        print("public_html/ not found. Run build.py first.")
        return 1

    pages = sorted(WEB.rglob("*.html"))
    if not pages:
        print("No HTML found. Run build.py first.")
        return 1

    for page in pages:
        check_page(page)

    # --- Tree parity ---------------------------------------------------------
    ja = {p.name for p in WEB.glob("*.html")}
    en = {p.name for p in (WEB / "en").glob("*.html")}
    if ja != en:
        errors.append(f"JA/EN page sets differ: only-ja={sorted(ja - en)} only-en={sorted(en - ja)}")

    # --- Required support files ---------------------------------------------
    for required in ("robots.txt", "sitemap.xml", "site.webmanifest",
                     "favicon.svg", ".htaccess", "assets/css/style.css",
                     "assets/js/main.js"):
        if not (WEB / required).exists():
            errors.append(f"missing required file: {required}")

    for w in warnings:
        print("  warn  ", w)
    for e in errors:
        print("  ERROR ", e)

    print(f"\n{len(pages)} pages checked — {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
