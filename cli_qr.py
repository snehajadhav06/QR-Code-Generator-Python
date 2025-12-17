#!/usr/bin/env python3
"""
CLI QR Code Generator
"""
import argparse
import sys
from pathlib import Path
from typing import Optional, Tuple
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image, ImageColor

EC_MAP = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}

def parse_color(value: str) -> str:
    # Validate via Pillow's ImageColor; will raise if invalid
    try:
        ImageColor.getrgb(value)
        return value
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"Invalid color '{value}'. Use a CSS color name or hex like #112233") from e

def read_text(text: Optional[str], from_file: Optional[str]) -> str:
    if text:
        return text
    if from_file:
        p = Path(from_file)
        if not p.exists():
            raise FileNotFoundError(f"Input file not found: {p}")
        return p.read_text(encoding="utf-8")
    raise ValueError("Provide --text or --from-file")

def add_logo(base_img: Image.Image, logo_path: Path, logo_width: int) -> Image.Image:
    logo = Image.open(logo_path).convert("RGBA")
    if logo_width <= 0:
        # default to 20% of QR width
        logo_width = max(40, base_img.size[0] // 5)
    aspect = logo.height / logo.width
    new_size = (logo_width, int(logo_width * aspect))
    logo = logo.resize(new_size, Image.LANCZOS)

    # center paste
    x = (base_img.width - logo.width) // 2
    y = (base_img.height - logo.height) // 2
    base_img.paste(logo, (x, y), logo)
    return base_img

def build_qr(data: str, ec: str, box_size: int, border: int, fill: str, back: str) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,  # auto
        error_correction=EC_MAP.get(ec.upper(), ERROR_CORRECT_M),
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill, back_color=back).convert("RGBA")
    return img

def main(argv=None):
    p = argparse.ArgumentParser(description="Generate QR codes (PNG) from text/URL")
    src = p.add_mutually_exclusive_group(required=False)
    src.add_argument("-t", "--text", help="Text/URL to encode")
    src.add_argument("--from-file", help="Read text from a file (UTF-8)")
    p.add_argument("-o", "--output", default="qrcode.png", help="Output PNG path")
    p.add_argument("--ec", choices=list(EC_MAP.keys()), default="M", help="Error correction level (default M)")
    p.add_argument("--box", type=int, default=10, help="Box size (pixels per module)")
    p.add_argument("--border", type=int, default=4, help="Border size (modules)")
    p.add_argument("--fill", type=parse_color, default="black", help="Foreground color (e.g. black or #000000)")
    p.add_argument("--back", type=parse_color, default="white", help="Background color (e.g. white or #ffffff)")
    p.add_argument("--logo", type=str, help="Optional logo image to embed at the center (PNG/JPG)")
    p.add_argument("--logo-size", type=int, default=0, help="Logo width in pixels (height auto). Default ~20%% of QR")
    p.add_argument("--quiet", action="store_true", help="Suppress logs")
    args = p.parse_args(argv)

    try:
        data = read_text(args.text, args.from_file)
        img = build_qr(
            data=data,
            ec=args.ec,
            box_size=max(1, args.box),
            border=max(1, args.border),
            fill=args.fill,
            back=args.back,
        )
        if args.logo:
            img = add_logo(img, Path(args.logo), args.logo_size)
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if not args.quiet:
            print(f"✅ QR saved to {out_path.resolve()}")
    except Exception as e:
        if not args.quiet:
            print(f"❌ Error: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
