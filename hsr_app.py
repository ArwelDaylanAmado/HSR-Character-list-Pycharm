import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from PIL import Image, ImageTk
import os
import sys
import shutil  #for copying the placeholder

#resource path
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

#paths
DB_FILE = resource_path("hsr_characters.db")
IMAGE_DIR = resource_path("images")
PLACEHOLDER_FILENAME = "placeholder.png"

# Ensure images folder exists and placeholder exists
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

# Copy placeholder into IMAGE_DIR if missing
placeholder_source = resource_path(PLACEHOLDER_FILENAME)
placeholder_dest = os.path.join(IMAGE_DIR, PLACEHOLDER_FILENAME)
if not os.path.exists(placeholder_dest):
    try:
        shutil.copy(placeholder_source, placeholder_dest)
    except Exception:
        # If placeholder missing entirely, create a blank placeholder
        img = Image.new("RGBA", (180, 180), (100, 100, 100, 255))
        img.save(placeholder_dest)

#Login code
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login")
        self.root.geometry("400x300")
        self.root.configure(bg="#0b1a4d")
        self.root.resizable(False, False)

        self.valid_username = "DaylanAmado"
        self.valid_password = "Amado10"

        tk.Label(
            root, text="HSR Login",
            font=("Segoe UI", 18, "bold"),
            fg="white", bg="#0b1a4d"
        ).pack(pady=20)

        form = tk.Frame(root, bg="#0b1a4d")
        form.pack(pady=10)

        tk.Label(form, text="Username:", fg="white", bg="#0b1a4d").grid(row=0, column=0, pady=10)
        self.username_entry = tk.Entry(form, width=25)
        self.username_entry.grid(row=0, column=1)

        tk.Label(form, text="Password:", fg="white", bg="#0b1a4d").grid(row=1, column=0, pady=10)
        self.password_entry = tk.Entry(form, width=25, show="*")
        self.password_entry.grid(row=1, column=1)

        tk.Button(
            root, text="Login",
            bg="#27ae60", fg="white",
            width=15,
            command=self.login
        ).pack(pady=20)

    def login(self):
        if self.username_entry.get() == self.valid_username and \
           self.password_entry.get() == self.valid_password:
            self.root.destroy()
            main_root = tk.Tk()
            HSRSystem(main_root)
            main_root.mainloop()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")

#Main
class HSRSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Honkai Star Rail – Character System")
        self.root.geometry("1500x900")

        self.colors = {
            "bg": "#0b1a4d",
            "card": "#0f2c6e",
            "five": "#f7d774",
            "four": "#c89bff",
            "btn": "#1e5bd7",
            "btn_active": "#ffd000"
        }

        self.root.configure(bg=self.colors["bg"])

        self.filter_element = None
        self.filter_path = None
        self.filter_rarity = None
        self.filter_faction = None

        os.makedirs(IMAGE_DIR, exist_ok=True)

        self.init_db()
        self.build_ui()
        self.load_cards()

    #Database
    def connect(self):
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                rarity TEXT,
                element TEXT,
                path TEXT,
                faction TEXT
            )
        """)
        conn.commit()
        conn.close()

    def fetch_characters(self):
        conn = self.connect()
        rows = conn.cursor().execute(
            "SELECT * FROM characters ORDER BY name COLLATE NOCASE ASC"
        ).fetchall()
        conn.close()
        return rows

    def add_to_db(self, name, rarity, element, path, faction):
        conn = self.connect()
        conn.cursor().execute("""
            INSERT OR IGNORE INTO characters (name, rarity, element, path, faction)
            VALUES (?, ?, ?, ?, ?)
        """, (name, rarity, element, path, faction))
        conn.commit()
        conn.close()

    def delete_character(self, char, popup_window):
        if messagebox.askyesno("Delete", f"Delete {char['name']}?"):
            conn = self.connect()
            conn.cursor().execute("DELETE FROM characters WHERE id = ?", (char["id"],))
            conn.commit()
            conn.close()
            popup_window.destroy()
            self.load_cards()

    #Image quality
    def get_image(self, name, size=180):
        filename = name.lower().replace(" ", "_") + ".png"
        path = os.path.join(IMAGE_DIR, filename)
        placeholder = os.path.join(IMAGE_DIR, PLACEHOLDER_FILENAME)

        if not os.path.exists(path):
            path = placeholder

        img = Image.open(path).convert("RGBA")
        img = img.resize((size, size), Image.LANCZOS)
        return ImageTk.PhotoImage(img)

    #Ui
    def build_ui(self):
        tk.Label(
            self.root,
            text="Honkai Star Rail - Character List",
            font=("Segoe UI", 22, "bold"),
            fg="white",
            bg=self.colors["bg"]
        ).pack(pady=(10, 0))

        tk.Frame(self.root, bg="white", height=2, width=1400).pack(pady=(5, 15))

        self.build_filters()
        self.build_form()
        self.build_cards_area()

    def build_filters(self):
        frame = tk.Frame(self.root, bg=self.colors["bg"])
        frame.pack()

        self.faction_btns = self.create_group(
            frame, "Select Faction",
            ["Stellaron Hunters", "Herta Space Station", "Belobog", "Amphoreus",
             "Galaxy Rangers", "Astral Express", "IPC", "Xianzhou", "Penacony", "Another world"],
            self.toggle_faction
        )

        self.path_btns = self.create_group(
            frame, "Select Path",
            ["Destruction", "Nihility", "Preservation", "The Hunt",
             "Harmony", "Remembrance", "Erudition", "Abundance"],
            self.toggle_path
        )

        self.element_btns = self.create_group(
            frame, "Select Element",
            ["Physical", "Fire", "Ice", "Wind", "Lightning", "Quantum", "Imaginary"],
            self.toggle_element
        )

        self.rarity_btns = self.create_group(
            frame, "Select Rarity",
            ["Five Star", "Four Star"],
            self.toggle_rarity
        )

        # Reset button size
        tk.Button(
            self.root,
            text="Reset Selections",
            bg="#e67e22",
            fg="white",
            font=("Segoe UI", 9),
            width=10,
            padx=5, pady=2,
            command=self.reset_filters
        ).pack(pady=5)

    #reset botton
    def create_group(self, parent, title, options, command):
        lf = tk.LabelFrame(
            parent, text=title,
            font=("Segoe UI", 10, "bold"),
            fg="white", bg=self.colors["bg"]
        )
        lf.pack(pady=6)

        btns = {}
        for opt in options:
            b = tk.Button(
                lf, text=opt, width=12,
                bg=self.colors["btn"], fg="white",
                command=lambda v=opt: command(v)
            )
            b.pack(side="left", padx=4, pady=4)
            btns[opt] = b
        return btns

    def toggle_element(self, value):
        self.filter_element = None if self.filter_element == value else value
        self.update_buttons()
        self.load_cards()

    def toggle_path(self, value):
        self.filter_path = None if self.filter_path == value else value
        self.update_buttons()
        self.load_cards()

    def toggle_faction(self, value):
        self.filter_faction = None if self.filter_faction == value else value
        self.update_buttons()
        self.load_cards()

    def toggle_rarity(self, value):
        self.filter_rarity = None if self.filter_rarity == value else value
        self.update_buttons()
        self.load_cards()

    def reset_filters(self):
        self.filter_element = None
        self.filter_path = None
        self.filter_rarity = None
        self.filter_faction = None
        self.update_buttons()
        self.load_cards()

    def update_buttons(self):
        for v, b in self.element_btns.items():
            b.config(bg=self.colors["btn_active"] if v == self.filter_element else self.colors["btn"])
        for v, b in self.path_btns.items():
            b.config(bg=self.colors["btn_active"] if v == self.filter_path else self.colors["btn"])
        for v, b in self.faction_btns.items():
            b.config(bg=self.colors["btn_active"] if v == self.filter_faction else self.colors["btn"])
        for v, b in self.rarity_btns.items():
            b.config(bg=self.colors["btn_active"] if v == self.filter_rarity else self.colors["btn"])

    # ---------------- ADD CHARACTERS ----------------
    def build_form(self):
        form = tk.Frame(self.root, bg=self.colors["bg"])
        form.pack(pady=10)

        tk.Label(form, text="Name:", fg="white", bg=self.colors["bg"]).grid(row=0, column=0)
        self.name_entry = tk.Entry(form, width=25)
        self.name_entry.grid(row=0, column=1, padx=10)

        tk.Button(
            form, text="Add Character",
            bg="#27ae60", fg="white",
            command=self.add_character
        ).grid(row=0, column=2, padx=10)

    def add_character(self):
        if not all([self.filter_element, self.filter_path, self.filter_rarity, self.filter_faction]):
            messagebox.showwarning("Missing", "Select Element, Path, Rarity, and Faction.")
            return

        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing", "Name required.")
            return

        self.add_to_db(
            name, self.filter_rarity,
            self.filter_element, self.filter_path, self.filter_faction
        )

        self.name_entry.delete(0, tk.END)
        self.load_cards()

    #cards
    def build_cards_area(self):
        container = tk.Frame(self.root, bg=self.colors["bg"])
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)

        self.card_frame = tk.Frame(self.canvas, bg=self.colors["bg"])
        self.card_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.card_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def load_cards(self):
        for w in self.card_frame.winfo_children():
            w.destroy()

        row = col = 0
        for char in self.fetch_characters():
            if self.filter_element and char["element"] != self.filter_element:
                continue
            if self.filter_path and char["path"] != self.filter_path:
                continue
            if self.filter_rarity and char["rarity"] != self.filter_rarity:
                continue
            if self.filter_faction and char["faction"] != self.filter_faction:
                continue

            self.create_card(char).grid(row=row, column=col, padx=15, pady=15)
            col += 1
            if col == 7:
                col = 0
                row += 1

    def create_card(self, char):
        rarity_color = self.colors["five"] if char["rarity"] == "Five Star" else self.colors["four"]
        hover_color = "#1e3c8c" if char["rarity"] == "Five Star" else "#3c2a6f"

        outer = tk.Frame(self.card_frame, bg=rarity_color, padx=5, pady=5)
        card = tk.Frame(outer, bg=self.colors["card"], width=220, height=380)
        card.grid_propagate(False)
        card.pack(fill="both", expand=True)

        img = self.get_image(char["name"], size=220)
        label_img = tk.Label(card, image=img, bg=self.colors["card"])
        label_img.image = img
        label_img.pack(pady=10)

        tk.Label(
            card, text=char["name"],
            fg="white", bg=self.colors["card"],
            font=("Century Gothic", 14, "bold")
        ).pack()

        tk.Label(
            card, text=char["rarity"],
            bg=rarity_color, fg="black", width=12
        ).pack(pady=4)

        info = f"{char['element']} • {char['path']}\n{char['faction']}"
        tk.Label(
            card, text=info,
            fg="white", bg=self.colors["card"],
            justify="center"
        ).pack(pady=6)

        def on_enter(e): outer.config(bg=hover_color)
        def on_leave(e): outer.config(bg=rarity_color)

        outer.bind("<Enter>", on_enter)
        outer.bind("<Leave>", on_leave)
        outer.bind("<Button-1>", lambda e, c=char: self.show_details(c))
        for child in card.winfo_children():
            child.bind("<Button-1>", lambda e, c=char: self.show_details(c))

        return outer

    #popup window details
    def show_details(self, char):
        win = tk.Toplevel(self.root)
        win.title(char["name"])
        popup_w, popup_h = 500, 975
        x = (win.winfo_screenwidth() // 2) - (popup_w // 2)
        y = (win.winfo_screenheight() // 2) - (popup_h // 2)
        win.geometry(f"{popup_w}x{popup_h}+{x}+{y}")
        win.configure(bg=self.colors["bg"])

        rarity_color = self.colors["five"] if char["rarity"] == "Five Star" else self.colors["four"]

        border = tk.Frame(win, bg=rarity_color, padx=5, pady=5)
        border.pack(fill="both", expand=True, padx=10, pady=10)

        content = tk.Frame(border, bg=self.colors["card"])
        content.pack(fill="both", expand=True)

        img = self.get_image(char["name"], size=650)
        lbl = tk.Label(content, image=img, bg=self.colors["card"])
        lbl.image = img
        lbl.pack(pady=30)

        tk.Label(
            content, text=char["name"],
            fg="white", bg=self.colors["card"],
            font=("Century Gothic", 18, "bold")
        ).pack()

        tk.Label(
            content, text=char["rarity"],
            bg=rarity_color, fg="black",
            font=("Segoe UI", 12, "bold"), width=15
        ).pack(pady=5)

        info = f"Element: {char['element']}\nPath: {char['path']}\nFaction: {char['faction']}"
        tk.Label(
            content, text=info,
            fg="white", bg=self.colors["card"],
            font=("Segoe UI", 12), justify="center"
        ).pack(pady=10)

        tk.Button(
            content, text="Delete Character",
            bg="#e74c3c", fg="white",
            command=lambda c=char, w=win: self.delete_character(c, w)
        ).pack(pady=20)

#run program
if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()