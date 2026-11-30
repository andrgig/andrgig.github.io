# Build files for the resources pages (English and Italian)

Not published: GitHub Pages skips folders whose name starts with `_`.

- `build_resources.py` holds the English prompts and templates and writes `sparring-with-ai/resources/index.html`:
  `python3 build_resources.py ../resources/index.html resources.css`
- `build_risorse.py` holds the Italian ones (from the book's Appendix) and writes `sparring-con-ai/risorse/index.html`:
  `python3 build_risorse.py ../../sparring-con-ai/risorse/index.html resources.css`
- `nav_patch.py` adds the sticky menu, the language switch and the back-to-top button (used by both builders).
- `make_pdfs.py en|it` prints each template to the `pdf/` folder of that language (needs Python Playwright with Chromium).
- `og.html` and `og-it.html` are the sources of the preview images shown when the links are shared.
