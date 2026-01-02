import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from PIL import Image, ImageTk
from cryptography.fernet import Fernet
import base64
import os

# --- TkinterDnD2 Import ---
from TkinterDnD2 import TkinterDnD, DND_FILES

# ---------- AES Key Handling ----------
def generate_key(password: str):
    password_bytes = password.encode()
    padded = password_bytes.ljust(32, b"0")[:32]
    return base64.urlsafe_b64encode(padded)

# ---------- AES Encrypt ----------
def encrypt_image(path, password):
    try:
        key = generate_key(password)
        cipher = Fernet(key)

        with open(path, "rb") as f:
            data = f.read()

        encrypted = cipher.encrypt(data)
        output_path = path + ".encrypted"

        with open(output_path, "wb") as f:
            f.write(encrypted)

        messagebox.showinfo("Success", f"Image encrypted:\n{output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------- AES Decrypt ----------
def decrypt_image(path, password):
    try:
        key = generate_key(password)
        cipher = Fernet(key)

        with open(path, "rb") as f:
            enc = f.read()

        decrypted = cipher.decrypt(enc)
        output_path = path.replace(".encrypted", "_decrypted.png")

        with open(output_path, "wb") as f:
            f.write(decrypted)

        messagebox.showinfo("Success", f"Image decrypted:\n{output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------- Drag & Drop ----------
def drop(event):
    file_path = event.data.strip("{}")
    file_entry.delete(0, tk.END)
    file_entry.insert(0, file_path)
    load_preview(file_path)

# ---------- Image Preview ----------
def load_preview(path):
    try:
        img = Image.open(path)
        img.thumbnail((250, 250))
        img_tk = ImageTk.PhotoImage(img)
        preview_label.config(image=img_tk)
        preview_label.image = img_tk
    except:
        preview_label.config(text="Invalid image")

# ---------- Browse ----------
def browse():
    mode = action_var.get()

    if mode == "Encrypt":
        path = filedialog.askopenfilename(
            title="Select Image to Encrypt",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("All Files", "*.*")
            ]
        )
    else:
        path = filedialog.askopenfilename(
            title="Select File to Decrypt",
            filetypes=[
                ("Encrypted Files", "*.encrypted"),
                ("All Files", "*.*")
            ]
        )

    if path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, path)

        if mode == "Encrypt":
            load_preview(path)
        else:
            preview_label.config(text="Encrypted file selected", image="")



# ---------- Process ----------
def start_process():
    path = file_entry.get()
    password = password_entry.get()

    if not path:
        messagebox.showwarning("Warning", "Select an image!")
        return

    if not password:
        messagebox.showwarning("Warning", "Enter a password!")
        return

    if action_var.get() == "Encrypt":
        encrypt_image(path, password)
    else:
        decrypt_image(path, password)

# ---------- GUI ----------
window = TkinterDnD.Tk()   # IMPORTANT
window.title("Drag & Drop Image Encryption Tool")
window.geometry("600x500")
window.configure(bg="#1e1e1e")

fg = "#ffffff"
bg = "#1e1e1e"
entry_bg = "#2b2b2b"
btn_bg = "#3c3c3c"

style = ttk.Style()
style.theme_use("clam")
style.configure("TLabel", background=bg, foreground=fg)
style.configure("TEntry", fieldbackground=entry_bg, foreground=fg)
style.configure("TButton", background=btn_bg, foreground=fg)

ttk.Label(window, text="Drag & Drop or Browse Image", font=("Arial", 14)).pack(pady=10)

file_entry = ttk.Entry(window, width=60)
file_entry.pack(pady=5)

ttk.Button(window, text="Browse", command=browse).pack(pady=5)

preview_label = ttk.Label(window, text="Image Preview", background=bg)
preview_label.pack(pady=10)

ttk.Label(window, text="Enter Password:", font=("Arial", 12)).pack()
password_entry = ttk.Entry(window, width=30, show="*")
password_entry.pack(pady=5)

action_var = tk.StringVar(value="Encrypt")
ttk.OptionMenu(window, action_var, "Encrypt", "Encrypt", "Decrypt").pack(pady=10)

ttk.Button(window, text="Start", command=start_process).pack(pady=15)

# --- Enable Drag & Drop ---
window.drop_target_register(DND_FILES)
window.dnd_bind("<<Drop>>", drop)

window.mainloop()
