"""Prints each template of the resources page to its own A4 PDF, plus one PDF with all of them."""
import sys
from playwright.sync_api import sync_playwright

import pathlib
ROOT = str(pathlib.Path(__file__).resolve().parent.parent / "resources")
PAGE = f"file://{ROOT}/index.html"
TEMPLATES = {
    "t-self-test": "self-diagnosis-test",
    "t-journal": "decision-journal",
    "t-failures": "cognitive-failure-modes",
    "t-operations": "cognitive-operations",
    "t-canvas": "decision-canvas",
    "t-roles": "advisory-board-roles",
}
ISOLATE = """(ids) => {
  const keep = ids.map(id => document.getElementById(id).cloneNode(true));
  const main = document.createElement('main');
  keep.forEach(n => main.appendChild(n));
  document.body.replaceChildren(main);
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(color_scheme="light")
    jobs = [([tid], name) for tid, name in TEMPLATES.items()] + [(list(TEMPLATES), "all-templates")]
    for ids, name in jobs:
        pg.goto(PAGE)
        pg.emulate_media(media="print", color_scheme="light")
        pg.evaluate(ISOLATE, ids)
        pg.evaluate("document.title = " + repr(name))
        out = f"{ROOT}/pdf/{name}.pdf"
        pg.pdf(path=out, format="A4", print_background=True, prefer_css_page_size=True)
        print("wrote", out)
    b.close()
