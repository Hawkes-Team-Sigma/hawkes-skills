"""Put a Copy Data clipboard on the Windows clipboard as Learn's button does: plain text (TAB/CRLF)
and an HTML table. Usage: python setclip.py <clip file>"""
import sys, pathlib, html as H
import win32clipboard as cb
rows = [r.split("\t") for r in pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if r.strip()]
text = "\r\n".join("\t".join(r) for r in rows) + "\r\n"
frag = "<table>" + "".join("<tr>" + "".join(f"<td>{H.escape(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
pre = "<html><body><!--StartFragment-->"; post = "<!--EndFragment--></body></html>"
hdr = "Version:0.9\r\nStartHTML:{0:010d}\r\nEndHTML:{1:010d}\r\nStartFragment:{2:010d}\r\nEndFragment:{3:010d}\r\n"
dummy = hdr.format(0, 0, 0, 0)
sh = len(dummy.encode()); sf = sh + len(pre.encode()); ef = sf + len(frag.encode()); eh = ef + len(post.encode())
data = (hdr.format(sh, eh, sf, ef) + pre + frag + post).encode("utf-8")
cb.OpenClipboard(); cb.EmptyClipboard()
cb.SetClipboardData(cb.CF_UNICODETEXT, text)
cb.SetClipboardData(cb.RegisterClipboardFormat("HTML Format"), data)
cb.CloseClipboard()
print("clipboard set:", len(rows), "rows; first row", rows[0])
