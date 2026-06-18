"""
Tach nen anh - Background Remover
Chon 3 anh, tu dong tach nen va luu vao Downloads/Anh_tach_nen/
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from rembg import remove
from PIL import Image

OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Anh_tach_nen")

def process(files, log):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for i, fp in enumerate(files, 1):
        name = os.path.splitext(os.path.basename(fp))[0]
        out = os.path.join(OUTPUT_DIR, f"{name}_no_bg.png")
        log(f"[{i}/{len(files)}] Dang xu ly: {os.path.basename(fp)} ...")
        with Image.open(fp) as img:
            result = remove(img)
        result.save(out)
        log(f"  -> Da luu: {out}")
    log(f"\nHoan thanh! Mo thu muc ket qua...")
    os.startfile(OUTPUT_DIR)

def main():
    root = tk.Tk()
    root.title("Tach Nen Anh")
    root.geometry("520x340")
    root.resizable(False, False)
    root.configure(bg="#0e1117")

    tk.Label(root, text="Tach Nen Anh (Background Remover)",
             font=("Segoe UI", 14, "bold"), bg="#0e1117", fg="white").pack(pady=(20,4))
    tk.Label(root, text="Chon anh JPG/PNG, ket qua luu tai Downloads/Anh_tach_nen/",
             font=("Segoe UI", 10), bg="#0e1117", fg="#9aafc0").pack()

    log_text = tk.Text(root, height=9, width=60, bg="#1a1f2e", fg="#e0e0e0",
                       font=("Consolas", 9), relief="flat", bd=0)
    log_text.pack(padx=20, pady=12)

    def log(msg):
        log_text.insert("end", msg + "\n")
        log_text.see("end")
        root.update()

    def pick_and_run():
        files = filedialog.askopenfilenames(
            title="Chon anh can tach nen (co the chon nhieu anh)",
            filetypes=[("Anh", "*.jpg *.jpeg *.png *.webp"), ("Tat ca", "*.*")]
        )
        if not files:
            return
        btn.config(state="disabled", text="Dang xu ly...")
        log_text.delete("1.0", "end")
        threading.Thread(target=lambda: [process(files, log),
                                          btn.config(state="normal", text="Chon anh & Tach nen")],
                         daemon=True).start()

    btn = tk.Button(root, text="Chon anh & Tach nen",
                    font=("Segoe UI", 11, "bold"), bg="#ff4b4b", fg="white",
                    relief="flat", padx=20, pady=8, cursor="hand2",
                    command=pick_and_run)
    btn.pack()

    root.mainloop()

if __name__ == "__main__":
    main()
