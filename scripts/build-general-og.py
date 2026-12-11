#!/usr/bin/env python3
"""Render the general social card (assets/images/og-image.png).

The card is the Open Graph image every page except /people.html unfurls as.
The original was a hand-designed PNG (#495) with no source file. This
regenerates it from an HTML template so it stays editable. The December 2026
layout is a flat light ground, solid EU blue on "Net" and "Sec", and a footer
carrying the COST logo and the EU emblem, both mandatory on NetSec graphics.

Reuses the headless-Chrome + CDP capture from build-og-cards.py, the same as
build-directory-og.py, for an exact 1200x630 PNG.

  python3 scripts/build-general-og.py

Run from the repo root. Stdlib only; needs Google Chrome / Chromium.
"""
from __future__ import annotations

import importlib.util
import math
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "images" / "og-image.png"

_spec = importlib.util.spec_from_file_location("build_og_cards", ROOT / "scripts" / "build-og-cards.py")
boc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(boc)


def _eu_flag() -> str:
    """The EU emblem to its official geometry: 12 upright stars on a circle of
    radius h/3, each star of outer radius h/18, on a 3:2 field."""
    h, w = 120, 180
    r, s = h / 3, h / 18
    star = " ".join(
        f"{s * math.sin(math.pi * k / 5) * (1 if k % 2 == 0 else 0.382):.2f},"
        f"{-s * math.cos(math.pi * k / 5) * (1 if k % 2 == 0 else 0.382):.2f}"
        for k in range(10)
    )
    stars = "".join(
        f'<polygon points="{star}" transform="translate({w / 2 + r * math.sin(math.pi * i / 6):.2f},'
        f'{h / 2 - r * math.cos(math.pi * i / 6):.2f})"/>'
        for i in range(12)
    )
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="{w}" height="{h}" fill="#003399"/><g fill="#ffcc00">{stars}</g></svg>')


CARD_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<style>
  @font-face { font-family:'Lexend'; src:url('/assets/fonts/lexend-latin.woff2') format('woff2'); font-weight:600 700; font-display:block; }
  @font-face { font-family:'Inter'; src:url('/assets/fonts/inter-latin.woff2') format('woff2'); font-weight:400 700; font-display:block; }
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:1200px; height:630px; }
  body { font-family:'Inter', sans-serif; color:#0b1220; background:#f6f8fc; overflow:hidden; }
  .frame { width:1200px; height:630px; padding:56px 72px; display:flex; flex-direction:column; }
  .top { display:flex; align-items:center; justify-content:space-between; }
  .top img { height:46px; display:block; }
  .mono { font-family:ui-monospace, Menlo, monospace; }
  .url { font-size:20px; letter-spacing:.02em; color:#2b3850; }
  .eyebrow { margin-top:64px; font-size:17px; letter-spacing:.14em; color:#003399; }
  h1 { margin-top:18px; font-family:'Lexend', sans-serif; font-weight:700; font-size:88px; line-height:1.02;
    letter-spacing:-.04em; }
  h1 span { color:#003399; }
  .foot { margin-top:auto; padding-top:28px; border-top:1px solid rgba(11,18,32,.12); display:flex;
    align-items:center; justify-content:space-between; gap:40px; }
  .lede { font-size:21px; line-height:1.4; color:#2b3850; max-width:560px; }
  .partners { display:flex; align-items:center; gap:20px; background:#fff; border-radius:14px; padding:10px 20px;
    box-shadow:0 4px 18px rgba(20,35,80,.08); }
  .nowrap { white-space:nowrap; }
  .partners .cost { height:52px; display:block; }
  .partners .rule { width:1px; height:40px; background:rgba(11,18,32,.12); }
  .eu { display:flex; align-items:center; gap:12px; font-size:15px; font-weight:700; line-height:1.25; color:#003399; }
  .eu svg { width:60px; height:40px; display:block; }
</style></head>
<body>
  <div class="frame">
    <div class="top">
      <img src="/assets/images/brand/netsec-lockup-primary.png" alt="">
      <span class="mono url">netsec-cost.eu</span>
    </div>
    <p class="mono eyebrow">COST ACTION · EUROPEAN COOPERATION IN SCIENCE &amp; TECHNOLOGY</p>
    <h1><span>Net</span>working European<br><span>Sec</span>urity Knowledge</h1>
    <div class="foot">
      <p class="lede">A multidisciplinary network bridging the <span class="nowrap">academia–policy</span> divide in European security studies.</p>
      <div class="partners">
        <img class="cost" src="/assets/images/cost-logo.jpg" alt="">
        <span class="rule"></span>
        <div class="eu">EU_FLAG<div>Funded by<br>the European Union</div></div>
      </div>
    </div>
  </div>
</body></html>
"""


def main() -> int:
    chrome = boc._find_chrome()
    tmp = Path(tempfile.mkdtemp(prefix="genog-", dir=str(ROOT)))
    port = boc._free_port()
    httpd = boc._serve(ROOT, port)
    try:
        (tmp / "card.html").write_text(CARD_HTML.replace("EU_FLAG", _eu_flag()), encoding="utf-8")
        url = f"http://127.0.0.1:{port}/{tmp.relative_to(ROOT).as_posix()}/card.html"
        boc._capture_cards(chrome, [(url, OUT)])
        print(f"✓ wrote {OUT.relative_to(ROOT)}")
        return 0
    finally:
        httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
