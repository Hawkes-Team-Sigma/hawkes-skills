"""Add the GT CMS auto-resize message to a Hawkes widget (v2).

GT note "GT CMS - Auto-resizing widgets in the HTML pattern" (2026-12-03):
the page listens for {type:'widget:resize', height} and may send
{type:'widget:request-height'}. GT built it for the HTML pattern; Hawkes asked
for the same in the Embed block, so every widget sends it now.
Our widgets already post 'hw-resize' and hwExplorer:'height' for our Finders;
those stay untouched.

The added script, only when the widget is inside a frame:
- lets <html>/<body> take their natural height (overrides height:100% and
  min-height:100vh, which inside a frame sized to the content mean "the frame",
  so the page could never shrink and GT would read the frame's own height);
- posts 'widget:resize' with GT's measure, documentElement
  getBoundingClientRect().height, on load, on every size change and when asked.

Idempotent: a file that already has the v1 or v2 block gets the v2 block.
Usage: python -I add_gt_autoresize.py <in.html> <out.html>
"""
import re
import sys

MARK = "GT CMS auto-resize"
V1_MARK = "GT CMS HTML-pattern auto-resize"

SNIPPET = """<script>
/* GT CMS auto-resize (GT note 2026-12-03; Embed block requested). Inside a frame:
   natural page height, then GT's message with GT's measure. The 'hw-resize' /
   hwExplorer messages above still serve the Finders. */
(function () {
  if (window.parent === window) return;
  var st = document.createElement('style');
  st.textContent = 'html,body{height:auto!important;min-height:0!important}';
  document.head.appendChild(st);
  var last = -1;
  function sendHeight(force) {
    var h = Math.ceil(document.documentElement.getBoundingClientRect().height);
    if (!force && h === last) return;
    last = h;
    window.parent.postMessage({ type: 'widget:resize', height: h }, '*');
  }
  window.addEventListener('load', function () { sendHeight(true); });
  if (window.ResizeObserver) {
    new ResizeObserver(function () { sendHeight(false); }).observe(document.documentElement);
  } else {
    setInterval(function () { sendHeight(false); }, 500);
  }
  window.addEventListener('message', function (event) {
    if (event.data && event.data.type === 'widget:request-height') sendHeight(true);
  });
  sendHeight(true);
})();
</script>
"""

OLD_BLOCK = re.compile(r"<script>\n/\* (?:%s|%s)[\s\S]*?</script>\n" % (re.escape(V1_MARK), re.escape(MARK)))


def patch(html):
    """html with \\n line ends. Returns (new_html, notes)."""
    notes = []
    m = OLD_BLOCK.search(html)
    if m:
        if m.group(0) == SNIPPET:
            return html, notes
        html = html[:m.start()] + SNIPPET + html[m.end():]
        notes.append("replaced earlier resize block")
        return html, notes
    i = html.lower().rfind("</body>")
    if i < 0:
        raise SystemExit("no </body>")
    html = html[:i] + SNIPPET + html[i:]
    notes.append("added widget:resize script")
    return html, notes


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    raw = open(src, "rb").read()
    crlf = b"\r\n" in raw
    h, notes = patch(raw.decode("utf-8").replace("\r\n", "\n"))
    if crlf:
        h = h.replace("\n", "\r\n")
    open(dst, "wb").write(h.encode("utf-8"))
    print(dst, "|", "; ".join(notes) or "no change")
