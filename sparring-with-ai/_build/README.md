# Build files for the resources page

Not published: GitHub Pages skips folders whose name starts with `_`.

- `build_resources.py` holds the English prompts and templates and writes `resources/index.html`:
  `python3 build_resources.py ../resources/index.html resources.css`
- `make_pdfs.py` prints each template to `resources/pdf/` (needs Python Playwright with Chromium).
- `og.html` is the source of `og-image.png`, the preview shown when the link is shared.
