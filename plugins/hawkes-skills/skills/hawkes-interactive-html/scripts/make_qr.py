#!/usr/bin/env python3
"""Generate a print-ready QR code (SVG + PNG) for a hosted Hawkes interactive.

The QR encodes the public URL where the widget is served. By default the URL is
built as  <BASE>/<filename>  using the current Azure Static Web Apps host. When
hosting moves to the company URL, pass --base (or --url for a full override).

Usage:
  python make_qr.py Example_6.1.1_explorer.html
  python make_qr.py Example_6.1.1_explorer.html --base https://interactives.hawkeslearning.com
  python make_qr.py Example_6.1.1_explorer.html --url https://host/path/file.html --outdir /mnt/user-data/outputs

Outputs <stem>_QR.svg and <stem>_QR.png. Requires:
  pip install "qrcode[pil]" opencv-python-headless --break-system-packages
"""
import argparse, os, sys

# Current host: Azure Static Web Apps, deployed from private repo hala7188/beg-evaluation.
# CHANGE THIS (or pass --base) when the interactives move to the company URL.
DEFAULT_BASE = "https://thankful-meadow-030410610.7.azurestaticapps.net"


def main():
    ap = argparse.ArgumentParser(description="Make a print-ready QR for a hosted Hawkes interactive.")
    ap.add_argument("filename", help="hosted file name, e.g. Example_6.1.1_explorer.html")
    ap.add_argument("--base", default=DEFAULT_BASE, help="base URL of the host (default: Azure SWA)")
    ap.add_argument("--url", default=None, help="full URL override (ignores --base/filename join)")
    ap.add_argument("--outdir", default=".", help="output directory")
    args = ap.parse_args()

    url = args.url or (args.base.rstrip("/") + "/" + args.filename.lstrip("/"))

    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        sys.exit('Missing dependency. Run: pip install "qrcode[pil]" --break-system-packages')

    stem = os.path.splitext(os.path.basename(args.filename))[0]
    os.makedirs(args.outdir, exist_ok=True)
    png_path = os.path.join(args.outdir, f"{stem}_QR.png")
    svg_path = os.path.join(args.outdir, f"{stem}_QR.svg")

    # High error correction (H) is best for print (survives smudges / small logos).
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=14, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(png_path)

    qr2 = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=14, border=4,
                        image_factory=qrcode.image.svg.SvgPathImage)
    qr2.add_data(url)
    qr2.make(fit=True)
    qr2.make_image().save(svg_path)

    # Round-trip verify: decode the PNG and confirm it matches the URL.
    verified = "skipped (opencv not installed)"
    try:
        import cv2
        data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(png_path))
        verified = (data == url)
        if data and data != url:
            verified = f"MISMATCH: decoded {data!r}"
    except ImportError:
        pass

    print(f"URL:      {url}")
    print(f"SVG:      {svg_path}   (use for print)")
    print(f"PNG:      {png_path}")
    print(f"Verified: {verified}")
    if verified is not True and verified != "skipped (opencv not installed)":
        sys.exit("QR did not round-trip verify — do not use until resolved.")


if __name__ == "__main__":
    main()
