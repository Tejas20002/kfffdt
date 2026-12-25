#!/usr/bin/env python3
"""Makes the UPI payment QR shown on the Legal page, for the first bank account in build_new.py (BANKS).

Run it again whenever BANKS changes (the build stops until you do):
    pip install segno
    python3 data-src/make_pay_qr.py

Writes new/img/pay-qr.svg (shown on the page) and new/img/pay-qr.png (the "Save the QR" download,
which phones can open from a UPI app's scanner). The UPI link is stored in the SVG's <desc>, which the build checks.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import segno
from build_new import OUT, PAY_NAME, pay_uri

uri = pay_uri()
qr = segno.make(uri, error="m", micro=False)
img = os.path.join(OUT, "img")
svg = os.path.join(img, "pay-qr.svg")
qr.save(svg, kind="svg", scale=1, border=2, dark="#000", light="#fff",
        xmldecl=False, omitsize=True, title="UPI QR – " + PAY_NAME, desc=uri)
with open(svg, encoding="utf8") as f:
    text = f.read()
with open(svg, "w", encoding="utf8") as f:   # crisp module edges when the browser scales it
    f.write(text.replace("<svg ", '<svg shape-rendering="crispEdges" ', 1))
qr.save(os.path.join(img, "pay-qr.png"), kind="png", scale=12, border=4, dark="#000", light="#fff")
print("QR version %s, %d×%d modules" % (qr.version, *qr.symbol_size(border=0)))
print(uri)
