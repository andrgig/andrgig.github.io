"""Shared navigation patch: sticky top bar, language switch, mobile section links, back-to-top button."""

NAV_CSS = """
/* sticky top bar, language switch, back to top */
.topbar{position:sticky;top:0;z-index:30;background:color-mix(in srgb,var(--paper) 90%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-bottom:1px solid transparent;transition:border-color .2s}
.topbar.scrolled{border-bottom-color:var(--rule)}
[id]{scroll-margin-top:84px}
.lang{font-size:14px;font-weight:600;text-decoration:none;border:1.5px solid var(--rule);border-radius:6px;padding:3px 10px;color:var(--ink);white-space:nowrap}
.lang:hover{border-color:var(--ink)}
.totop{position:fixed;right:20px;bottom:20px;z-index:30;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px 0 14px;border-radius:999px;background:var(--ink);color:var(--paper);font:600 15px var(--sans);text-decoration:none;
  box-shadow:0 8px 24px -10px rgba(15,26,51,.55);opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity .2s,transform .2s}
.totop.show{opacity:1;transform:none;pointer-events:auto}
.totop:hover{background:var(--you);color:#fff}
.totop svg{width:14px;height:14px;flex:none}
@media (max-width:760px){
  .topbar{position:static}
  [id]{scroll-margin-top:12px}
  .top{flex-wrap:wrap;gap:8px 16px;padding-bottom:12px}
  .lang{margin-left:auto}
  .top .nav{display:flex;order:3;width:100%;margin-left:0;gap:20px;overflow-x:auto;white-space:nowrap;padding:4px 0 6px;font-size:15px;scrollbar-width:none;
    -webkit-mask-image:linear-gradient(to right,#000 85%,transparent);mask-image:linear-gradient(to right,#000 85%,transparent)}
  .top .nav::-webkit-scrollbar{display:none}
  .top .nav a{flex:none}
  .totop{right:14px;bottom:14px}
}
@media (prefers-reduced-motion:reduce){.totop,.topbar{transition:none}}
@media print{.topbar,.totop{display:none !important}}
"""

ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 13V3M3.5 7.5 8 3l4.5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

NAV_JS = """<script>
(function () {
  var btn = document.querySelector('.totop'), bar = document.querySelector('.topbar');
  function update() {
    btn.classList.toggle('show', window.scrollY > 600);
    bar.classList.toggle('scrolled', window.scrollY > 8);
  }
  window.addEventListener('scroll', update, { passive: true });
  update();
})();
</script>"""


def patch(html, lang_href, lang_label, lang_code, totop_label, alternates):
    """Wrap the header in a sticky bar, add the language link, the back-to-top button and hreflang links."""
    assert '<div class="topbar">' not in html, "already patched"
    head_links = "".join(f'<link rel="alternate" hreflang="{c}" href="{u}">\n' for c, u in alternates)
    html = html.replace('<link rel="canonical"', head_links + '<link rel="canonical"', 1)
    html = html.replace("</style>", NAV_CSS + "</style>", 1)
    start = html.index('<header class="wrap top">')
    end = html.index("</header>", start)
    header = html[start:end]
    header += f'  <a class="lang" href="{lang_href}" hreflang="{lang_code}" lang="{lang_code}">{lang_label}</a>\n'
    html = html[:start] + '<div class="topbar">\n' + header + "</header>\n</div>" + html[end + len("</header>"):]
    html = html.replace("</footer>", f'</footer>\n\n<a class="totop" href="#top">{ARROW}{totop_label}</a>', 1)
    html = html.replace("</body>", NAV_JS + "\n</body>", 1)
    return html
