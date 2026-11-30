"""Prints each template of a resources page to its own A4 PDF, plus one PDF with all of them.
Usage: python3 make_pdfs.py en|it"""
import pathlib, sys
from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parent.parent.parent if (pathlib.Path(__file__).resolve().parent.name == "_build") else pathlib.Path("/home/claude/andrgig.github.io")
JOBS = {
    "en": (SITE / "sparring-with-ai/resources", {
        "t-self-test": "self-diagnosis-test", "t-journal": "decision-journal", "t-failures": "cognitive-failure-modes",
        "t-operations": "cognitive-operations", "t-canvas": "decision-canvas", "t-roles": "advisory-board-roles"}, "all-templates"),
    "it": (SITE / "sparring-con-ai/risorse", {
        "t-self-test": "test-di-autodiagnosi", "t-journal": "diario-delle-decisioni", "t-failures": "fallimenti-cognitivi",
        "t-operations": "operazioni-cognitive", "t-canvas": "canvas-decisionale", "t-roles": "ruoli-advisory-board"}, "tutti-i-template"),
}
ISOLATE = """(ids) => {
  const keep = ids.map(id => document.getElementById(id).cloneNode(true));
  const main = document.createElement('main');
  keep.forEach(n => main.appendChild(n));
  document.body.replaceChildren(main);
}"""

lang = sys.argv[1]
root, templates, all_name = JOBS[lang]
(root / "pdf").mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    import os
    chrome = "/usr/bin/google-chrome"
    b = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if os.path.exists(chrome) else p.chromium.launch()
    pg = b.new_page(color_scheme="light")
    for ids, name in [([t], n) for t, n in templates.items()] + [(list(templates), all_name)]:
        pg.goto((root / "index.html").as_uri())
        pg.emulate_media(media="print", color_scheme="light")
        pg.evaluate(ISOLATE, ids)
        pg.evaluate("document.title = " + repr(name))
        pg.pdf(path=str(root / "pdf" / f"{name}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
        print("wrote", name)
    b.close()
