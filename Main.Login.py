import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import os
import re
from datetime import datetime

DB_FILE = "users.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

def create_user(email: str, password: str):
    salt = os.urandom(16).hex()
    pw_hash = hash_password(password, salt)
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "INSERT INTO users (username, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
        (email, pw_hash, salt, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def verify_user(email: str, password: str) -> bool:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT password_hash, salt FROM users WHERE username=?", (email,))
    row = c.fetchone()
    conn.close()
    if not row:
        return False
    stored_hash, salt = row
    return stored_hash == hash_password(password, salt)

def center_window(win, w=400, h=420):
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = (sw // 2) - (w // 2)
    y = (sh // 2) - (h // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")

def toggle_password(var, *entries):
    for entry in entries:
        entry.config(show="" if var.get() else "*")

def show_welcome(email):
    top = tk.Toplevel(root)
    top.title("Welcome")
    center_window(top, 380, 200)
    top.resizable(False, False)
    top.configure(bg="#1a73e8")
    tk.Label(top, text="WELCOME!", font=("Arial", 26, "bold"), bg="#1a73e8", fg="white").pack(pady=(28, 6))
    tk.Label(top, text=email.upper(), font=("Arial", 14, "bold"), bg="#1a73e8", fg="white").pack()
    tk.Button(top, text="OK", bg="white", fg="#1a73e8",
              font=("Arial", 11, "bold"), width=12, relief="flat",
              command=top.destroy).pack(pady=22)

def show_sign_in():
    for w in root.winfo_children():
        w.destroy()
    card = tk.Frame(root, bg="white", bd=1, relief="solid")
    card.place(relx=0.5, rely=0.5, anchor="center", width=320, height=350)
    tk.Label(card, text="Sign in", font=("Arial", 18, "bold"), bg="white", fg="#202124").pack(pady=(20, 0))
    tk.Label(card, text="Use your Google Account", font=("Arial", 10), bg="white", fg="gray").pack(pady=(0, 16))
    tk.Label(card, text="Email", font=("Arial", 10), bg="white").pack(anchor="w", padx=22)
    email_entry = tk.Entry(card, font=("Arial", 10), width=30)
    email_entry.pack(pady=(0, 10))
    tk.Label(card, text="Password", font=("Arial", 10), bg="white").pack(anchor="w", padx=22)
    password_entry = tk.Entry(card, font=("Arial", 10), show="*", width=30)
    password_entry.pack(pady=(0, 6))
    sign_show_var = tk.BooleanVar(value=False)
    tk.Checkbutton(card, text="Show password", variable=sign_show_var, bg="white", font=("Arial", 9),
                   command=lambda: toggle_password(sign_show_var, password_entry)).pack(anchor="w", padx=22)
    def do_sign_in(event=None):
        email = email_entry.get().strip()
        pw = password_entry.get()
        if not email or not pw:
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return
        if not is_valid_email(email):
            messagebox.showwarning("Invalid", "Please enter a valid email address.")
            return
        if verify_user(email, pw):
            show_welcome(email)
        else:
            messagebox.showerror("Login Failed", "Invalid email or password.")
    password_entry.bind("<Return>", do_sign_in)
    tk.Button(card, text="Sign In", bg="#1a73e8", fg="white", font=("Arial", 10, "bold"),
              width=15, relief="flat", command=do_sign_in).pack(pady=(8, 6))
    tk.Button(card, text="Create Account", bg="#34a853", fg="white", font=("Arial", 10, "bold"),
              width=15, relief="flat", command=show_create_account).pack()
    tk.Button(card, text="Exit", bg="#ea4335", fg="white", font=("Arial", 9),
              width=8, relief="flat", command=root.destroy).pack(pady=16)

def show_create_account():
    for w in root.winfo_children():
        w.destroy()
    card = tk.Frame(root, bg="white", bd=1, relief="solid")
    card.place(relx=0.5, rely=0.5, anchor="center", width=320, height=350)
    tk.Label(card, text="Create Account", font=("Arial", 18, "bold"), bg="white", fg="#202124").pack(pady=(20, 0))
    tk.Label(card, text="Fill in the details below", font=("Arial", 10), bg="white", fg="gray").pack(pady=(0, 16))
    tk.Label(card, text="Email", font=("Arial", 10), bg="white").pack(anchor="w", padx=22)
    ca_email_entry = tk.Entry(card, font=("Arial", 10), width=30)
    ca_email_entry.pack(pady=(0, 10))
    tk.Label(card, text="Password", font=("Arial", 10), bg="white").pack(anchor="w", padx=22)
    ca_password_entry = tk.Entry(card, font=("Arial", 10), show="*", width=30)
    ca_password_entry.pack(pady=(0, 10))
    tk.Label(card, text="Confirm Password", font=("Arial", 10), bg="white").pack(anchor="w", padx=22)
    ca_confirm_entry = tk.Entry(card, font=("Arial", 10), show="*", width=30)
    ca_confirm_entry.pack(pady=(0, 6))
    reg_show_var = tk.BooleanVar(value=False)
    tk.Checkbutton(card, text="Show password", variable=reg_show_var, bg="white", font=("Arial", 9),
                   command=lambda: toggle_password(reg_show_var, ca_password_entry, ca_confirm_entry)
                   ).pack(anchor="w", padx=22)
    def do_create_account(event=None):
        email = ca_email_entry.get().strip()
        pw = ca_password_entry.get()
        cpw = ca_confirm_entry.get()
        if not email or not pw or not cpw:
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return
        if not is_valid_email(email):
            messagebox.showwarning("Invalid", "Please enter a valid email address.")
            return
        if pw != cpw:
            messagebox.showerror("Password Error", "Passwords do not match.")
            return
        if len(pw) < 4:
            messagebox.showwarning("Weak Password", "Password should be at least 4 characters.")
            return
        try:
            create_user(email, pw)
            messagebox.showinfo("Success", f"Account created for {email}")
            show_sign_in()
        except sqlite3.IntegrityError:
            messagebox.showerror("Exists", "An account with that email already exists.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create account.\n{e}")
    ca_confirm_entry.bind("<Return>", do_create_account)
    tk.Button(card, text="Create", bg="#34a853", fg="white", font=("Arial", 10, "bold"),
              width=15, relief="flat", command=do_create_account).pack(pady=(8, 6))
    tk.Button(card, text="Back", bg="#fbbc05", fg="black", font=("Arial", 9),
              width=8, relief="flat", command=show_sign_in).pack()

def is_valid_email(email: str) -> bool:
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None

init_db()

root = tk.Tk()
root.title("Google Style Sign In")
root.configure(bg="#f1f3f4")
root.resizable(False, False)
center_window(root, 400, 420)
show_sign_in()
root.mainloop()