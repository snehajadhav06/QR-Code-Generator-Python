#!/usr/bin/env python3
"""
Tkinter GUI QR Code Generator
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from pathlib import Path
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image, ImageTk, ImageColor

EC_MAP = {
    "L (low)": ERROR_CORRECT_L,
    "M (medium)": ERROR_CORRECT_M,
    "Q (quartile)": ERROR_CORRECT_Q,
    "H (high)": ERROR_CORRECT_H,
}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QR Code Generator")
        self.geometry("700x520")
        self.minsize(640, 480)

        self.fill_color = "black"
        self.back_color = "white"
        self.logo_path = None
        self.preview_imgtk = None

        self.create_widgets()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        # Text
        ttk.Label(frm, text="Text or URL").grid(row=0, column=0, sticky="w")
        self.txt = tk.Text(frm, height=5, wrap="word")
        self.txt.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(0,8))

        # Options row
        ttk.Label(frm, text="Error correction").grid(row=2, column=0, sticky="w")
        self.ec = ttk.Combobox(frm, values=list(EC_MAP.keys()), state="readonly")
        self.ec.set("M (medium)")
        self.ec.grid(row=3, column=0, sticky="we")

        ttk.Label(frm, text="Box size").grid(row=2, column=1, sticky="w")
        self.box = ttk.Spinbox(frm, from_=2, to=20)
        self.box.set(10)
        self.box.grid(row=3, column=1, sticky="we")

        ttk.Label(frm, text="Border").grid(row=2, column=2, sticky="w")
        self.border = ttk.Spinbox(frm, from_=1, to=10)
        self.border.set(4)
        self.border.grid(row=3, column=2, sticky="we")

        # Colors
        self.fill_btn = ttk.Button(frm, text="Pick foreground", command=self.pick_fill)
        self.fill_btn.grid(row=4, column=0, sticky="we", pady=(8,0))
        self.back_btn = ttk.Button(frm, text="Pick background", command=self.pick_back)
        self.back_btn.grid(row=4, column=1, sticky="we", pady=(8,0))

        # Logo
        self.logo_btn = ttk.Button(frm, text="Add logo…", command=self.choose_logo)
        self.logo_btn.grid(row=4, column=2, sticky="we", pady=(8,0))

        # Preview + Generate
        self.preview = ttk.Label(frm, text="Preview will appear here", anchor="center")
        self.preview.grid(row=5, column=0, columnspan=4, sticky="nsew", pady=(12,6))

        btns = ttk.Frame(frm)
        btns.grid(row=6, column=0, columnspan=4, sticky="we")
        ttk.Button(btns, text="Generate", command=self.generate).pack(side="left", padx=(0,8))
        ttk.Button(btns, text="Save…", command=self.save).pack(side="left")

        # Layout config
        for i in range(4):
            frm.columnconfigure(i, weight=1)
        frm.rowconfigure(5, weight=1)

    def pick_fill(self):
        color = colorchooser.askcolor(title="Choose foreground color")
        if color and color[1]:
            self.fill_color = color[1]

    def pick_back(self):
        color = colorchooser.askcolor(title="Choose background color")
        if color and color[1]:
            self.back_color = color[1]

    def choose_logo(self):
        path = filedialog.askopenfilename(title="Choose logo image", filetypes=[("Images","*.png;*.jpg;*.jpeg;*.webp")])
        if path:
            self.logo_path = Path(path)

    def build_qr(self, data: str):
        ec_key = self.ec.get()
        ec_val = EC_MAP.get(ec_key, ERROR_CORRECT_M)
        qr = qrcode.QRCode(
            version=None,
            error_correction=ec_val,
            box_size=int(self.box.get() or 10),
            border=int(self.border.get() or 4),
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=self.fill_color, back_color=self.back_color).convert("RGBA")

        # Optional logo
        if self.logo_path:
            try:
                logo = Image.open(self.logo_path).convert("RGBA")
                # ~20% of QR width
                target_w = max(40, img.size[0] // 5)
                aspect = logo.height / logo.width
                logo = logo.resize((target_w, int(target_w * aspect)), Image.LANCZOS)
                x = (img.width - logo.width) // 2
                y = (img.height - logo.height) // 2
                img.paste(logo, (x, y), logo)
            except Exception as e:
                messagebox.showwarning("Logo error", f"Could not add logo: {e}")
        return img

    def generate(self):
        data = self.txt.get("1.0", "end-1c").strip()
        if not data:
            messagebox.showinfo("Missing text", "Please enter some text or a URL.")
            return
        img = self.build_qr(data)
        # Update preview
        preview_size = 360
        preview_img = img.resize((preview_size, preview_size), Image.NEAREST)
        self.preview_imgtk = ImageTk.PhotoImage(preview_img)
        self.preview.configure(image=self.preview_imgtk, text="")

    def save(self):
        data = self.txt.get("1.0", "end-1c").strip()
        if not data:
            messagebox.showinfo("Missing text", "Please enter some text or a URL first.")
            return
        img = self.build_qr(data)
        path = filedialog.asksaveasfilename(
            title="Save QR code",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            initialfile="qrcode.png",
        )
        if path:
            img.save(path, format="PNG")
            messagebox.showinfo("Saved", f"Saved to: {path}")

if __name__ == "__main__":
    App().mainloop()
