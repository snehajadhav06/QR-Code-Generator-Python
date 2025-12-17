# QR Code Generator (Python)

Two ways to make QR codes:
1) **CLI** – run from the terminal.
2) **GUI** – simple Tkinter app.

## Quick start

```bash
python -m venv .venv
# Windows:
.venv\Scripts\pip install -r requirements.txt
# macOS/Linux:
.venv/bin/pip install -r requirements.txt
```

### CLI
```bash
# Windows
.venv\Scripts\python cli_qr.py -t "https://example.com" -o out.png

# macOS/Linux
.venv/bin/python cli_qr.py -t "Hello World!" -o hello.png --ec H --box 10 --border 4
```
Options:
- `-t/--text` – text/URL to encode (or pass `--from-file input.txt`)
- `-o/--output` – output image path (PNG)
- `--ec` – error correction `L|M|Q|H` (default `M`)
- `--box` – pixel size of each QR box (default 10)
- `--border` – border width in boxes (default 4)
- `--fill` / `--back` – foreground/background color (e.g. `black`, `#1f77b4`)
- `--logo` – optional logo image to place at center
- `--logo-size` – logo width (px), auto-height keeps aspect
- `--quiet` – suppress extra logs

### GUI
```bash
# Windows
.venv\Scripts\python gui_qr.py
# macOS/Linux
.venv/bin/python gui_qr.py
```
Use the form to enter text, pick error correction & colors, optionally add a logo, and click **Generate**.

## Notes
- Uses [`qrcode`](https://pypi.org/project/qrcode/) and Pillow.
- Error correction `H` is best if you add a logo (it tolerates more masking).
- PNG files are lossless and friendly for printing.
