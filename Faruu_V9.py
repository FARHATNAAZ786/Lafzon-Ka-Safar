import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import random
import textwrap
import uuid
from datetime import datetime, date

# ============================================================
# LAFZON KA SAFAR - VERSION 9.0 | ROSE PINK + LAVENDER EDITION
# Developer: Farhat Naaz
# Keep this file and shayari_data_v8.json in the same folder.
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_FILE = os.path.join(BASE_DIR, "shayari_data_v8.json")
FAVOURITES_FILE = os.path.join(BASE_DIR, "my_favourites_v9.json")
CREATIONS_FILE = os.path.join(BASE_DIR, "my_custom_shayari_v9.json")
SETTINGS_FILE = os.path.join(BASE_DIR, "app_settings_v9.json")
ACTIVITY_FILE = os.path.join(BASE_DIR, "reading_activity_v9.json")

# Read-only migration sources from V7. V9 writes its personal data only to *_v9.json files.
LEGACY_FAVOURITES_FILE = os.path.join(BASE_DIR, "my_favourites.json")
LEGACY_CREATIONS_FILE = os.path.join(BASE_DIR, "my_custom_shayari.json")
LEGACY_SETTINGS_FILE = os.path.join(BASE_DIR, "app_settings.json")

PALETTES = {
    "Rose Pink + Lavender": {
        "bg": "#FFF7FB",
        "sidebar": "#F5EAFE",
        "panel": "#FFFFFF",
        "card": "#FCEBF5",
        "accent": "#C94F83",
        "accent_hover": "#A83D70",
        "accent_soft": "#E9B8D0",
        "text": "#3F2945",
        "muted": "#8E7896",
        "input": "#FFFBFE",
        "border": "#E8CDE5",
        "success": "#3F8A70",
    },
    "Lavender Dream": {
        "bg": "#FAF7FF",
        "sidebar": "#EEE7FA",
        "panel": "#FFFFFF",
        "card": "#F3EDFC",
        "accent": "#9066BD",
        "accent_hover": "#7650A4",
        "accent_soft": "#C8B4E5",
        "text": "#352747",
        "muted": "#88799B",
        "input": "#FDFBFF",
        "border": "#DDD0EF",
        "success": "#3F8A70",
    },
}

DESIGN_BACKGROUNDS = {
    "Petal Pink": ("#FCE7F3", "#54243D"),
    "Rose Mist": ("#FBCFE8", "#52243B"),
    "Lavender Sky": ("#EDE9FE", "#382B55"),
    "Vanilla Paper": ("#FFF7ED", "#503A2C"),
    "Midnight Bloom": ("#2D1B2E", "#FFF1FA"),
}


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError, TypeError):
        return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=4, ensure_ascii=False)
        return True
    except OSError as error:
        messagebox.showerror("Save Error", f"Could not save your data.\n\n{error}")
        return False


def safe_text(value, fallback=""):
    return value if isinstance(value, str) else fallback


def make_id():
    return uuid.uuid4().hex[:12]


def migrate_legacy_list(versioned_path, legacy_path, default, converter):
    """Create a separate versioned data file, optionally importing legacy data once."""
    if os.path.exists(versioned_path):
        return load_json(versioned_path, default)
    if os.path.exists(legacy_path):
        old_data = load_json(legacy_path, default)
        try:
            converted = converter(old_data)
        except Exception:
            converted = default
        save_json(versioned_path, converted)
        return converted
    return default


def normalise_poem_list(items, source="My Creation"):
    result = []
    if not isinstance(items, list):
        return result
    for item in items:
        if isinstance(item, str):
            text = item.strip()
            if text:
                result.append({
                    "id": make_id(),
                    "title": "My Shayari",
                    "text": text,
                    "category": source,
                    "author": "Personal",
                    "created_at": datetime.now().isoformat(timespec="seconds"),
                    "updated_at": datetime.now().isoformat(timespec="seconds"),
                })
        elif isinstance(item, dict) and safe_text(item.get("text")).strip():
            result.append({
                "id": safe_text(item.get("id")) or make_id(),
                "title": safe_text(item.get("title"), "My Shayari") or "My Shayari",
                "text": safe_text(item.get("text")).strip(),
                "category": safe_text(item.get("category"), source) or source,
                "author": safe_text(item.get("author"), "Personal") or "Personal",
                "created_at": safe_text(item.get("created_at")) or datetime.now().isoformat(timespec="seconds"),
                "updated_at": safe_text(item.get("updated_at")) or datetime.now().isoformat(timespec="seconds"),
            })
    return result


def normalise_favourites(items):
    result = normalise_poem_list(items, "Favourites")
    # Keep only the first copy of each exact poem text.
    unique = []
    seen = set()
    for poem in result:
        if poem["text"] not in seen:
            seen.add(poem["text"])
            unique.append(poem)
    return unique


class ScrollArea(tk.Frame):
    """A small reusable scrollable content area."""
    def __init__(self, parent, bg, **kwargs):
        super().__init__(parent, bg=bg, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.inner.bind("<Configure>", self._update_region)
        self.canvas.bind("<Configure>", self._resize_inner)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def _update_region(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_inner(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)


class LafzonKaSafarV9:
    def __init__(self, root):
        self.root = root
        self.root.title("Lafzon Ka Safar | V9 Rose Pink + Lavender Edition")
        self.root.geometry("1180x760")
        self.root.minsize(980, 650)
        self.root.configure(bg=PALETTES["Rose Pink + Lavender"]["bg"])
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

        self.database = load_json(DATABASE_FILE, {})
        self.data = self.prepare_chapters(self.database)
        if not self.data:
            messagebox.showerror(
                "Database Missing",
                "shayari_data_v8.json nahi mila ya uska format galat hai.\n\n"
                "Faruu_V9.py aur shayari_data_v8.json ko same folder mein rakhein."
            )
            self.root.destroy()
            return

        self.favourites = migrate_legacy_list(
            FAVOURITES_FILE, LEGACY_FAVOURITES_FILE, [], normalise_favourites
        )
        self.favourites = normalise_favourites(self.favourites)

        self.creations = migrate_legacy_list(
            CREATIONS_FILE,
            LEGACY_CREATIONS_FILE,
            [],
            lambda value: normalise_poem_list(value, "My Creations"),
        )
        self.creations = normalise_poem_list(self.creations, "My Creations")

        default_settings = {
            "font_size": 19,
            "theme": "Rose Pink + Lavender",
            "profile": "Reader",
        }
        old_settings = load_json(LEGACY_SETTINGS_FILE, {})
        settings = load_json(SETTINGS_FILE, None)
        if settings is None:
            settings = old_settings if isinstance(old_settings, dict) else default_settings.copy()
            old_theme = settings.get("theme", "Rose Pink + Lavender")
            settings["theme"] = old_theme if old_theme in PALETTES else "Rose Pink + Lavender"
            save_json(SETTINGS_FILE, settings)

        self.settings = settings if isinstance(settings, dict) else default_settings.copy()
        self.theme = self.settings.get("theme", "Rose Pink + Lavender")
        if self.theme not in PALETTES:
            self.theme = "Rose Pink + Lavender"
        try:
            self.font_size = max(14, min(30, int(self.settings.get("font_size", 19))))
        except (TypeError, ValueError):
            self.font_size = 19
        self.profile = safe_text(self.settings.get("profile"), "Reader") or "Reader"

        self.activity = load_json(ACTIVITY_FILE, {})
        if not isinstance(self.activity, dict):
            self.activity = {}
        self.history = self.activity.get("recent", [])
        if not isinstance(self.history, list):
            self.history = []
        try:
            self.total_reads = max(0, int(self.activity.get("total_reads", 0)))
        except (TypeError, ValueError):
            self.total_reads = 0

        self.category = next(iter(self.data))
        self.index = 0
        self.current_page_name = "Home"
        self.main = None
        self.content = None
        self.palette = PALETTES[self.theme]
        self.apply_theme()
        self.show_welcome()

    # ------------------------- DATABASE -------------------------

    def prepare_chapters(self, database):
        prepared = {}
        chapters = database.get("chapters", []) if isinstance(database, dict) else []
        for chapter in chapters:
            if not isinstance(chapter, dict):
                continue
            category = f"{chapter.get('emoji', '')} {chapter.get('title', 'Untitled Chapter')}".strip()
            poems = []
            for item in chapter.get("shayari", []):
                if not isinstance(item, dict):
                    continue
                text = safe_text(item.get("text")).strip()
                if text:
                    poems.append({
                        "id": str(item.get("id", make_id())),
                        "title": safe_text(item.get("title"), "Untitled") or "Untitled",
                        "text": text,
                        "author": safe_text(item.get("author"), chapter.get("author", "Assistant-drafted")),
                        "category": category,
                    })
            if poems:
                prepared[category] = poems
        return prepared

    def poem_text(self, poem):
        return safe_text(poem.get("text")) if isinstance(poem, dict) else safe_text(str(poem))

    def poem_title(self, poem):
        return safe_text(poem.get("title"), "Untitled") if isinstance(poem, dict) else "My Shayari"

    def current_poems(self):
        if self.category == "Favourites":
            return self.favourites
        if self.category == "My Creations":
            return self.creations
        return self.data.get(self.category, [])

    def save_favourites(self):
        save_json(FAVOURITES_FILE, self.favourites)

    def save_creations(self):
        save_json(CREATIONS_FILE, self.creations)

    def save_activity(self):
        save_json(ACTIVITY_FILE, {
            "total_reads": self.total_reads,
            "recent": self.history[:12],
        })

    # ------------------------- THEME / UI HELPERS -------------------------

    def apply_theme(self):
        self.palette = PALETTES.get(self.theme, PALETTES["Rose Pink + Lavender"])
        self.root.configure(bg=self.palette["bg"])

    def make_label(self, parent, text, size=11, color=None, bold=False,
                   family="Arial", **kwargs):
        return tk.Label(
            parent,
            text=text,
            bg=kwargs.pop("bg", self.palette["bg"]),
            fg=color or self.palette["text"],
            font=(family, size, "bold" if bold else "normal"),
            **kwargs
        )

    def make_button(self, parent, text, command, secondary=False, compact=False):
        p = self.palette
        background = p["card"] if secondary else p["accent"]
        foreground = p["text"] if secondary else "#FFFFFF"
        return tk.Button(
            parent, text=text, command=command,
            bg=background, fg=foreground,
            activebackground=p["accent_hover"],
            activeforeground="#FFFFFF",
            relief="flat", bd=0, cursor="hand2",
            padx=11 if compact else 16,
            pady=7 if compact else 10,
            font=("Arial", 9 if compact else 10, "bold"),
            highlightthickness=1,
            highlightbackground=p["border"],
        )

    def make_card(self, parent, padx=16, pady=14):
        return tk.Frame(
            parent, bg=self.palette["panel"],
            highlightthickness=1, highlightbackground=self.palette["border"],
            padx=padx, pady=pady
        )

    def make_entry(self, parent, textvariable=None, **kwargs):
        return tk.Entry(
            parent,
            textvariable=textvariable,
            bg=self.palette["input"],
            fg=self.palette["text"],
            insertbackground=self.palette["text"],
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.palette["border"],
            highlightcolor=self.palette["accent"],
            font=("Arial", 11),
            **kwargs
        )

    def save_settings(self):
        self.settings = {
            "font_size": self.font_size,
            "theme": self.theme,
            "profile": self.profile,
        }
        save_json(SETTINGS_FILE, self.settings)

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_shell(self):
        self.clear_root()
        p = self.palette
        shell = tk.Frame(self.root, bg=p["bg"])
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg=p["sidebar"], width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="✦  LAFZON\n    KA SAFAR",
            bg=p["sidebar"], fg=p["accent"],
            font=("Georgia", 19, "bold"), justify="left"
        ).pack(anchor="w", padx=22, pady=(25, 6))
        tk.Label(
            sidebar, text="A little world of words",
            bg=p["sidebar"], fg=p["muted"],
            font=("Georgia", 9, "italic")
        ).pack(anchor="w", padx=24, pady=(0, 25))

        nav_items = [
            ("⌂", "Home", self.home_page),
            ("♡", "Favourites", self.show_favourites),
            ("✎", "Writing Studio", self.writing_studio),
            ("▤", "Personal Collection", self.personal_collection),
            ("⌕", "Search", self.search_page),
            ("☻", "My Profile", self.profile_page),
            ("☼", "Mood Picker", self.mood_page),
            ("⚙", "Settings", self.settings_page),
        ]
        self.nav_buttons = {}
        for icon, label, command in nav_items:
            btn = tk.Button(
                sidebar, text=f"{icon}   {label}", command=command,
                anchor="w", bg=p["sidebar"], fg=p["text"],
                activebackground=p["card"], activeforeground=p["accent"],
                relief="flat", bd=0, padx=20, pady=11,
                font=("Arial", 10, "bold"), cursor="hand2"
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[label] = btn

        footer = tk.Frame(sidebar, bg=p["sidebar"])
        footer.pack(side="bottom", fill="x", pady=18)
        tk.Label(
            footer, text="ROSE PINK + LAVENDER  •  V9.0",
            bg=p["sidebar"], fg=p["muted"], font=("Arial", 8, "bold")
        ).pack()
        tk.Label(
            footer, text="Developer  ·  Farhat Naaz",
            bg=p["sidebar"], fg=p["accent"], font=("Arial", 9, "bold")
        ).pack(pady=(5, 0))

        self.main = tk.Frame(shell, bg=p["bg"])
        self.main.pack(side="left", fill="both", expand=True)
        self.show_page(self.home_page, "Home")

    def mark_nav(self, name):
        if not hasattr(self, "nav_buttons"):
            return
        for label, button in self.nav_buttons.items():
            button.configure(
                bg=self.palette["card"] if label == name else self.palette["sidebar"],
                fg=self.palette["accent"] if label == name else self.palette["text"]
            )

    def show_page(self, builder, name):
        if self.main is None:
            self.create_shell()
            return
        for widget in self.main.winfo_children():
            widget.destroy()
        self.current_page_name = name
        self.mark_nav(name)
        builder()

    def page_header(self, title, subtitle=""):
        header = tk.Frame(self.main, bg=self.palette["bg"])
        header.pack(fill="x", padx=28, pady=(24, 10))
        self.make_label(header, title, 22, bold=True, family="Georgia").pack(anchor="w")
        if subtitle:
            self.make_label(header, subtitle, 9, color=self.palette["muted"]).pack(anchor="w", pady=(5, 0))

    def page_body(self):
        holder = tk.Frame(self.main, bg=self.palette["bg"])
        holder.pack(fill="both", expand=True, padx=28, pady=(5, 22))
        scroll = ScrollArea(holder, self.palette["bg"])
        scroll.pack(fill="both", expand=True)
        return scroll.inner

    def show_welcome(self):
        self.clear_root()
        p = self.palette
        page = tk.Frame(self.root, bg=p["bg"])
        page.pack(fill="both", expand=True)

        decoration = tk.Canvas(page, bg=p["bg"], highlightthickness=0)
        decoration.place(relwidth=1, relheight=1)
        width = 1180
        height = 760
        for _ in range(75):
            x = random.randint(0, width)
            y = random.randint(0, height)
            r = random.choice([1, 2, 3])
            decoration.create_oval(x, y, x + r, y + r, fill=p["accent_soft"], outline="")

        center = tk.Frame(page, bg=p["panel"], padx=55, pady=45,
                          highlightthickness=1, highlightbackground=p["border"])
        center.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(center, text="✿", bg=p["panel"], fg=p["accent"],
                 font=("Georgia", 36)).pack()
        tk.Label(center, text="LAFZON KA SAFAR", bg=p["panel"], fg=p["text"],
                 font=("Georgia", 29, "bold")).pack(pady=(8, 2))
        tk.Label(center, text="Har lafz mein ek ehsaas…", bg=p["panel"],
                 fg=p["accent"], font=("Georgia", 14, "italic")).pack(pady=8)
        tk.Label(center, text="Your personal space to read, write and create.",
                 bg=p["panel"], fg=p["muted"], font=("Arial", 10)).pack(pady=(8, 22))
        self.make_button(center, "Begin Your Journey   →", self.create_shell).pack()
        tk.Label(center, text="Version 9.0  •  Rose Pink + Lavender  •  Farhat Naaz",
                 bg=p["panel"], fg=p["muted"], font=("Arial", 8)).pack(pady=(22, 0))

    # ------------------------- HOME -------------------------

    def home_page(self):
        self.page_header("A little world of words ✿",
                         f"Welcome, {self.profile}. Choose a chapter, revisit a favourite or write something new.")
        body = self.page_body()

        stats = tk.Frame(body, bg=self.palette["bg"])
        stats.pack(fill="x", pady=(2, 16))
        stats_data = [
            ("CHAPTERS", len(self.data)),
            ("SHAYARI", sum(len(v) for v in self.data.values())),
            ("FAVOURITES", len(self.favourites)),
            ("MY CREATIONS", len(self.creations)),
        ]
        for title, value in stats_data:
            card = self.make_card(stats, 12, 12)
            card.pack(side="left", fill="both", expand=True, padx=(0, 9))
            self.make_label(card, title, 8, color=self.palette["muted"], bold=True).pack(anchor="w")
            self.make_label(card, str(value), 21, color=self.palette["accent"], bold=True).pack(anchor="w", pady=(4, 0))

        all_poems = [poem for poems in self.data.values() for poem in poems]
        if all_poems:
            daily = all_poems[date.today().toordinal() % len(all_poems)]
            feature = self.make_card(body, 22, 18)
            feature.pack(fill="x", pady=(0, 16))
            self.make_label(feature, "TODAY'S WORDS  ✨", 9, self.palette["accent"], True).pack(anchor="w")
            self.make_label(feature, self.poem_title(daily), 12, bold=True, family="Georgia").pack(anchor="w", pady=(8, 5))
            self.make_label(
                feature, self.poem_text(daily), self.font_size, color=self.palette["text"],
                family="Georgia", justify="center", wraplength=760
            ).pack(fill="x", pady=(4, 12))
            self.make_button(
                feature, "Open this shayari", lambda p=daily: self.open_poem_from_database(p)
            ).pack(anchor="e")

        action_row = tk.Frame(body, bg=self.palette["bg"])
        action_row.pack(fill="x", pady=(0, 17))
        self.make_button(action_row, "✎  Write New Shayari", self.writing_studio).pack(side="left", padx=(0, 8))
        self.make_button(action_row, "▤  My Collection", self.personal_collection, secondary=True).pack(side="left")

        self.make_label(body, "Explore Chapters", 16, bold=True, family="Georgia").pack(anchor="w", pady=(4, 10))
        grid = tk.Frame(body, bg=self.palette["bg"])
        grid.pack(fill="x")
        for i, (category, poems) in enumerate(self.data.items()):
            row, col = divmod(i, 2)
            tile = self.make_card(grid, 13, 12)
            tile.grid(row=row, column=col, sticky="nsew", padx=(0, 9), pady=5)
            grid.grid_columnconfigure(col, weight=1)
            tk.Button(
                tile, text=f"{category}\n{len(poems)} shayari  →",
                command=lambda c=category: self.open_category(c),
                bg=self.palette["panel"], fg=self.palette["text"],
                activebackground=self.palette["card"], activeforeground=self.palette["accent"],
                relief="flat", bd=0, anchor="w", justify="left",
                font=("Arial", 10, "bold"), cursor="hand2"
            ).pack(fill="x")

    def open_poem_from_database(self, poem):
        for category, poems in self.data.items():
            for idx, candidate in enumerate(poems):
                if candidate.get("id") == poem.get("id"):
                    self.category, self.index = category, idx
                    self.reader_page()
                    return

    # ------------------------- READER -------------------------

    def open_category(self, category):
        self.category = category
        self.index = 0
        self.reader_page()

    def is_favourite(self, poem):
        text = self.poem_text(poem)
        return any(self.poem_text(item) == text for item in self.favourites)

    def record_read(self, poem):
        text = self.poem_text(poem)
        if not text:
            return
        self.total_reads += 1
        item = {
            "title": self.poem_title(poem),
            "text": text,
            "category": self.category,
            "viewed_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        self.history = [old for old in self.history if self.poem_text(old) != text]
        self.history.insert(0, item)
        self.history = self.history[:12]
        self.save_activity()

    def reader_page(self):
        self.show_page(lambda: self._build_reader(), "Home" if self.category not in ("Favourites", "My Creations") else self.current_page_name)

    def _build_reader(self):
        poems = self.current_poems()
        self.page_header(self.category, "Read, feel and save the words that stay with you.")
        body = self.page_body()
        if not poems:
            self.make_label(body, "No shayari available here yet.", 12, self.palette["muted"]).pack(pady=45)
            return

        self.index = max(0, min(self.index, len(poems) - 1))
        top = tk.Frame(body, bg=self.palette["bg"])
        top.pack(fill="x", pady=(0, 10))
        options = list(self.data.keys()) + ["My Creations", "Favourites"]
        category_var = tk.StringVar(value=self.category)
        menu = ttk.Combobox(top, textvariable=category_var, values=options, state="readonly", width=34)
        menu.pack(side="left")
        menu.bind("<<ComboboxSelected>>", lambda _e: self.open_category(category_var.get()))
        self.counter_label = self.make_label(top, "", 9, self.palette["muted"])
        self.counter_label.pack(side="right")

        self.poem_card = self.make_card(body, 28, 26)
        self.poem_card.pack(fill="both", expand=True, pady=(2, 14))
        self.poem_heading = self.make_label(self.poem_card, "", 15, self.palette["accent"], True, "Georgia")
        self.poem_heading.pack(pady=(8, 17))
        self.poem_body_label = self.make_label(
            self.poem_card, "", self.font_size, self.palette["text"],
            family="Georgia", justify="center", wraplength=760
        )
        self.poem_body_label.pack(fill="both", expand=True, pady=(5, 18))
        self.author_label = self.make_label(self.poem_card, "", 8, self.palette["muted"])
        self.author_label.pack(anchor="e", pady=(0, 5))

        controls = tk.Frame(body, bg=self.palette["bg"])
        controls.pack(fill="x")
        self.make_button(controls, "← Previous", self.previous_poem, secondary=True, compact=True).pack(side="left", padx=(0, 6))
        self.make_button(controls, "Next →", self.next_poem, compact=True).pack(side="left", padx=(0, 6))
        self.fav_button = self.make_button(controls, "♡ Favourite", self.toggle_favourite, secondary=True, compact=True)
        self.fav_button.pack(side="left", padx=(0, 6))
        self.make_button(controls, "Copy", self.copy_poem, secondary=True, compact=True).pack(side="left", padx=(0, 6))
        self.make_button(controls, "Design Image", self.open_designer, compact=True).pack(side="left", padx=(0, 6))
        self.make_button(controls, "Sound", self.sound, secondary=True, compact=True).pack(side="left")
        self.update_reader_poem()

    def update_reader_poem(self):
        poems = self.current_poems()
        if not poems:
            return
        self.index = max(0, min(self.index, len(poems) - 1))
        poem = poems[self.index]
        self.counter_label.configure(text=f"{self.index + 1} / {len(poems)}")
        self.poem_heading.configure(text=self.poem_title(poem))
        self.poem_body_label.configure(text=self.poem_text(poem), font=("Georgia", self.font_size, "italic"))
        author = safe_text(poem.get("author"), "") if isinstance(poem, dict) else "Personal"
        self.author_label.configure(text=author)
        self.fav_button.configure(text="♥ Saved" if self.is_favourite(poem) else "♡ Favourite")
        self.record_read(poem)

    def previous_poem(self):
        poems = self.current_poems()
        if poems:
            self.index = (self.index - 1) % len(poems)
            self.update_reader_poem()

    def next_poem(self):
        poems = self.current_poems()
        if poems:
            self.index = (self.index + 1) % len(poems)
            self.update_reader_poem()

    def toggle_favourite(self):
        poems = self.current_poems()
        if not poems:
            return
        poem = poems[self.index]
        text = self.poem_text(poem)
        existing = next((item for item in self.favourites if self.poem_text(item) == text), None)
        if existing:
            self.favourites.remove(existing)
            messagebox.showinfo("Favourites", "Removed from your favourites.")
        else:
            saved = {
                "id": make_id(),
                "title": self.poem_title(poem),
                "text": text,
                "category": self.category,
                "author": safe_text(poem.get("author"), "Saved") if isinstance(poem, dict) else "Saved",
            }
            self.favourites.append(saved)
            messagebox.showinfo("Favourites", "Added to your favourites!")
        self.save_favourites()
        if self.category == "Favourites":
            self.index = min(self.index, max(0, len(self.favourites) - 1))
            self.reader_page()
        else:
            self.fav_button.configure(text="♥ Saved" if self.is_favourite(poem) else "♡ Favourite")

    def copy_poem(self):
        poems = self.current_poems()
        if not poems:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self.poem_text(poems[self.index]))
        messagebox.showinfo("Copied", "Shayari copied to clipboard.")

    def sound(self):
        try:
            self.root.bell()
        except tk.TclError:
            pass

    def show_favourites(self):
        self.category = "Favourites"
        self.index = 0
        self.reader_page()

    # ------------------------- WRITING STUDIO -------------------------

    def writing_studio(self):
        self.show_page(lambda: self._build_writing_studio(), "Writing Studio")

    def _build_writing_studio(self):
        self.page_header("Writing Studio ✎", "Write, edit and organise your own words. Your entries stay on this device.")
        body = self.page_body()
        top = tk.Frame(body, bg=self.palette["bg"])
        top.pack(fill="x", pady=(0, 12))
        self.make_button(top, "+ Create New Shayari", lambda: self.edit_creation_dialog()).pack(side="left")
        self.make_label(top, f"{len(self.creations)} saved creations", 9, self.palette["muted"]).pack(side="right", pady=12)

        if not self.creations:
            card = self.make_card(body)
            card.pack(fill="x", pady=8)
            self.make_label(card, "Your writing space is ready.", 14, self.palette["accent"], True, "Georgia").pack(anchor="w")
            self.make_label(card, "Start with a title and a few lines. You can edit them anytime.", 10, self.palette["muted"]).pack(anchor="w", pady=(7, 0))
            return

        for poem in reversed(self.creations):
            card = self.make_card(body, 16, 13)
            card.pack(fill="x", pady=5)
            self.make_label(card, poem["title"], 12, self.palette["text"], True, "Georgia").pack(anchor="w")
            preview = poem["text"] if len(poem["text"]) < 230 else poem["text"][:227] + "…"
            self.make_label(card, preview, 10, self.palette["muted"], family="Georgia",
                            justify="left", wraplength=740).pack(anchor="w", pady=(7, 10))
            buttons = tk.Frame(card, bg=self.palette["panel"])
            buttons.pack(anchor="e")
            self.make_button(buttons, "Edit", lambda p=poem: self.edit_creation_dialog(p), secondary=True, compact=True).pack(side="left", padx=3)
            self.make_button(buttons, "Design", lambda p=poem: self.open_designer(p), compact=True).pack(side="left", padx=3)
            self.make_button(buttons, "Delete", lambda p=poem: self.delete_creation(p), secondary=True, compact=True).pack(side="left", padx=3)

    def edit_creation_dialog(self, poem=None):
        is_edit = poem is not None
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Shayari" if is_edit else "Create Shayari")
        dialog.geometry("650x590")
        dialog.minsize(540, 480)
        dialog.configure(bg=self.palette["bg"])
        dialog.transient(self.root)
        dialog.grab_set()

        outer = tk.Frame(dialog, bg=self.palette["bg"], padx=24, pady=20)
        outer.pack(fill="both", expand=True)
        self.make_label(outer, "Edit your words" if is_edit else "A new page begins ✿",
                        18, self.palette["accent"], True, "Georgia").pack(anchor="w", pady=(0, 15))

        self.make_label(outer, "TITLE", 8, self.palette["muted"], True).pack(anchor="w")
        title_var = tk.StringVar(value=poem.get("title", "") if is_edit else "")
        title_entry = self.make_entry(outer, textvariable=title_var)
        title_entry.pack(fill="x", ipady=9, pady=(5, 13))

        self.make_label(outer, "COLLECTION / CATEGORY", 8, self.palette["muted"], True).pack(anchor="w")
        category_var = tk.StringVar(value=poem.get("category", "Personal Journal") if is_edit else "Personal Journal")
        category_combo = ttk.Combobox(
            outer, textvariable=category_var,
            values=["Personal Journal", "Dreams", "Life", "Hope", "Motivation", "Memories", "Other"],
            width=30
        )
        category_combo.pack(fill="x", pady=(5, 13))

        self.make_label(outer, "YOUR SHAYARI", 8, self.palette["muted"], True).pack(anchor="w")
        text_box = tk.Text(
            outer, height=12, wrap="word", undo=True,
            bg=self.palette["input"], fg=self.palette["text"],
            insertbackground=self.palette["text"], relief="flat",
            highlightthickness=1, highlightbackground=self.palette["border"],
            font=("Georgia", 11), padx=12, pady=10
        )
        text_box.pack(fill="both", expand=True, pady=(5, 14))
        if is_edit:
            text_box.insert("1.0", poem.get("text", ""))

        def save_creation():
            title = title_var.get().strip() or "Untitled Shayari"
            text = text_box.get("1.0", "end-1c").strip()
            category = category_var.get().strip() or "Personal Journal"
            if not text:
                messagebox.showwarning("Missing Text", "Pehle apni shayari likhein.", parent=dialog)
                return
            now = datetime.now().isoformat(timespec="seconds")
            if is_edit:
                poem["title"] = title
                poem["text"] = text
                poem["category"] = category
                poem["updated_at"] = now
            else:
                self.creations.append({
                    "id": make_id(),
                    "title": title,
                    "text": text,
                    "category": category,
                    "author": "Personal",
                    "created_at": now,
                    "updated_at": now,
                })
            self.save_creations()
            dialog.destroy()
            self.writing_studio()

        buttons = tk.Frame(outer, bg=self.palette["bg"])
        buttons.pack(fill="x")
        self.make_button(buttons, "Save Shayari", save_creation).pack(side="left")
        self.make_button(buttons, "Cancel", dialog.destroy, secondary=True).pack(side="left", padx=8)
        title_entry.focus_set()

    def delete_creation(self, poem):
        if messagebox.askyesno("Delete Shayari", f"Delete “{poem.get('title', 'this shayari')}”?"):
            self.creations = [item for item in self.creations if item.get("id") != poem.get("id")]
            self.save_creations()
            self.writing_studio()

    # ------------------------- PERSONAL COLLECTION -------------------------

    def personal_collection(self):
        self.show_page(lambda: self._build_personal_collection(), "Personal Collection")

    def _build_personal_collection(self):
        self.page_header("Personal Collection ▤", "Your reading journey, saved favourites and writing progress.")
        body = self.page_body()
        cards = tk.Frame(body, bg=self.palette["bg"])
        cards.pack(fill="x", pady=(0, 15))
        unique_recent = len({self.poem_text(item) for item in self.history})
        for title, value in [
            ("TOTAL READS", self.total_reads),
            ("RECENT POEMS", unique_recent),
            ("FAVOURITES", len(self.favourites)),
            ("MY WRITINGS", len(self.creations)),
        ]:
            card = self.make_card(cards, 10, 12)
            card.pack(side="left", fill="both", expand=True, padx=(0, 8))
            self.make_label(card, title, 8, self.palette["muted"], True).pack(anchor="w")
            self.make_label(card, str(value), 20, self.palette["accent"], True).pack(anchor="w", pady=(5, 0))

        recent_card = self.make_card(body)
        recent_card.pack(fill="x", pady=5)
        self.make_label(recent_card, "Recently Read", 14, bold=True, family="Georgia").pack(anchor="w")
        if not self.history:
            self.make_label(recent_card, "Your recently read shayari will appear here.", 9, self.palette["muted"]).pack(anchor="w", pady=10)
        else:
            for item in self.history[:6]:
                row = tk.Frame(recent_card, bg=self.palette["panel"])
                row.pack(fill="x", pady=4)
                info = f"{item.get('title', 'Untitled')}   ·   {item.get('category', '')}"
                tk.Button(
                    row, text=info, command=lambda r=item: self.open_history_item(r),
                    bg=self.palette["panel"], fg=self.palette["text"],
                    activebackground=self.palette["card"], relief="flat",
                    anchor="w", justify="left", cursor="hand2",
                    font=("Arial", 9, "bold")
                ).pack(side="left", fill="x", expand=True)
                self.make_label(row, item.get("viewed_at", ""), 8, self.palette["muted"]).pack(side="right")

        fav_card = self.make_card(body)
        fav_card.pack(fill="x", pady=5)
        fav_header = tk.Frame(fav_card, bg=self.palette["panel"])
        fav_header.pack(fill="x")
        self.make_label(fav_header, "Favourite Words", 14, bold=True, family="Georgia").pack(side="left")
        self.make_button(fav_header, "View all", self.show_favourites, secondary=True, compact=True).pack(side="right")
        if not self.favourites:
            self.make_label(fav_card, "Save a shayari with the ♡ button to see it here.", 9, self.palette["muted"]).pack(anchor="w", pady=10)
        else:
            for item in self.favourites[:4]:
                self.make_label(fav_card, f"♡  {item.get('title', 'My Shayari')}", 10, self.palette["accent"], True).pack(anchor="w", pady=(8, 1))
                self.make_label(fav_card, item["text"][:160] + ("…" if len(item["text"]) > 160 else ""),
                                9, self.palette["muted"], family="Georgia",
                                justify="left", wraplength=730).pack(anchor="w", padx=18)

        writing_card = self.make_card(body)
        writing_card.pack(fill="x", pady=5)
        self.make_label(writing_card, "Writing Progress", 14, bold=True, family="Georgia").pack(anchor="w")
        self.make_label(
            writing_card,
            f"You have created {len(self.creations)} personal shayari. Keep your drafts together in the Writing Studio.",
            9, self.palette["muted"], wraplength=750, justify="left"
        ).pack(anchor="w", pady=(8, 10))
        self.make_button(writing_card, "Open Writing Studio", self.writing_studio, secondary=True, compact=True).pack(anchor="w")

    def open_history_item(self, item):
        text = item.get("text", "")
        category = item.get("category", "")
        collections = list(self.data.items()) + [("Favourites", self.favourites), ("My Creations", self.creations)]
        for name, poems in collections:
            for idx, poem in enumerate(poems):
                if self.poem_text(poem) == text:
                    self.category, self.index = name, idx
                    self.reader_page()
                    return
        messagebox.showinfo("Not Found", "This saved reading entry is no longer available.")

    # ------------------------- SEARCH -------------------------

    def search_page(self):
        self.show_page(lambda: self._build_search(), "Search")

    def _build_search(self):
        self.page_header("Search Shayari ⌕", "Find a title, a word or a phrase across your collection.")
        body = self.page_body()
        search_bar = tk.Frame(body, bg=self.palette["bg"])
        search_bar.pack(fill="x", pady=(0, 12))
        query_var = tk.StringVar()
        entry = self.make_entry(search_bar, textvariable=query_var)
        entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 8))
        results = tk.Frame(body, bg=self.palette["bg"])
        results.pack(fill="both", expand=True)

        def run_search(_event=None):
            for widget in results.winfo_children():
                widget.destroy()
            query = query_var.get().strip().casefold()
            if not query:
                self.make_label(results, "Type something to search.", 10, self.palette["muted"]).pack(anchor="w", pady=15)
                return
            matches = []
            for category, poems in self.data.items():
                for index, poem in enumerate(poems):
                    if query in (self.poem_title(poem) + " " + self.poem_text(poem)).casefold():
                        matches.append((category, index, poem))
            for category, poems in [("My Creations", self.creations), ("Favourites", self.favourites)]:
                for index, poem in enumerate(poems):
                    if query in (self.poem_title(poem) + " " + self.poem_text(poem)).casefold():
                        matches.append((category, index, poem))
            self.make_label(results, f"{len(matches)} result(s) found", 9, self.palette["muted"]).pack(anchor="w", pady=(0, 8))
            if not matches:
                self.make_label(results, "No matching shayari found.", 11, self.palette["muted"]).pack(anchor="w", pady=20)
                return
            for category, index, poem in matches:
                card = self.make_card(results, 14, 11)
                card.pack(fill="x", pady=4)
                self.make_label(card, f"{self.poem_title(poem)}   ·   {category}", 10, self.palette["accent"], True).pack(anchor="w")
                preview = self.poem_text(poem)
                self.make_label(card, preview[:220] + ("…" if len(preview) > 220 else ""),
                                9, self.palette["muted"], family="Georgia",
                                justify="left", wraplength=730).pack(anchor="w", pady=6)
                self.make_button(
                    card, "Open", lambda c=category, i=index: self.open_search_match(c, i),
                    secondary=True, compact=True
                ).pack(anchor="e")

        self.make_button(search_bar, "Search", run_search).pack(side="left")
        entry.bind("<Return>", run_search)
        entry.focus_set()

    def open_search_match(self, category, index):
        self.category, self.index = category, index
        self.reader_page()

    # ------------------------- MOOD PICKER -------------------------

    def mood_page(self):
        self.show_page(lambda: self._build_mood_page(), "Mood Picker")

    def _build_mood_page(self):
        self.page_header("How are you feeling today? ☼", "Choose a mood to explore a matching chapter.")
        body = self.page_body()
        moods = [
            ("😊", "Happy", 13),
            ("🌷", "Need Calm", 13),
            ("🌟", "Need Motivation", 2),
            ("🌙", "Thoughtful", 11),
            ("💗", "Love & Affection", 8),
            ("🍂", "Feeling Low", 9),
        ]
        for emoji, mood, preferred_index in moods:
            names = list(self.data.keys())
            category = names[preferred_index] if len(names) > preferred_index else names[0]
            card = self.make_card(body, 14, 11)
            card.pack(fill="x", pady=4)
            self.make_button(
                card, f"{emoji}   {mood}   →   {category}",
                lambda c=category: self.open_category(c),
                secondary=True
            ).pack(fill="x")

    # ------------------------- PROFILE / SETTINGS -------------------------

    def profile_page(self):
        self.show_page(lambda: self._build_profile(), "My Profile")

    def _build_profile(self):
        self.page_header("My Profile ☻", "A small personal space on this device.")
        body = self.page_body()
        card = self.make_card(body)
        card.pack(fill="x")
        self.make_label(card, "Display Name", 9, self.palette["muted"], True).pack(anchor="w")
        name_var = tk.StringVar(value=self.profile)
        entry = self.make_entry(card, textvariable=name_var)
        entry.pack(fill="x", ipady=9, pady=(7, 14))

        def save_profile():
            self.profile = name_var.get().strip() or "Reader"
            self.save_settings()
            messagebox.showinfo("Profile", "Your profile has been saved.")
            self.profile_page()

        self.make_button(card, "Save Profile", save_profile).pack(anchor="w")
        self.make_label(
            card, "Your profile and writing are stored locally in the V9 folder.",
            9, self.palette["muted"]
        ).pack(anchor="w", pady=(14, 0))

    def settings_page(self):
        self.show_page(lambda: self._build_settings(), "Settings")

    def _build_settings(self):
        self.page_header("Settings ⚙", "Make your reading space comfortable.")
        body = self.page_body()
        card = self.make_card(body)
        card.pack(fill="x", pady=5)
        self.make_label(card, "Reading Font Size", 11, bold=True).pack(anchor="w")
        size_var = tk.IntVar(value=self.font_size)

        def update_size(value):
            try:
                self.font_size = int(float(value))
                self.save_settings()
            except (TypeError, ValueError):
                pass

        tk.Scale(
            card, from_=14, to=30, orient="horizontal", variable=size_var,
            command=update_size, bg=self.palette["panel"], fg=self.palette["text"],
            troughcolor=self.palette["card"], activebackground=self.palette["accent"],
            highlightthickness=0, length=360
        ).pack(anchor="w", pady=(5, 18))

        self.make_label(card, "Colour Theme", 11, bold=True).pack(anchor="w")
        theme_var = tk.StringVar(value=self.theme)
        theme_menu = ttk.Combobox(
            card, textvariable=theme_var,
            values=list(PALETTES.keys()), state="readonly", width=25
        )
        theme_menu.pack(anchor="w", pady=(7, 14))

        def apply_preferences():
            selected = theme_var.get()
            if selected in PALETTES:
                self.theme = selected
            self.save_settings()
            self.apply_theme()
            self.create_shell()

        self.make_button(card, "Apply Preferences", apply_preferences).pack(anchor="w")
        note = self.make_card(body)
        note.pack(fill="x", pady=8)
        self.make_label(note, "Data Safety", 11, bold=True).pack(anchor="w")
        self.make_label(
            note,
            "V9 saves favourites, creations, settings and reading activity in separate *_v9.json files. "
            "Your V7 files are not overwritten.",
            9, self.palette["muted"], wraplength=760, justify="left"
        ).pack(anchor="w", pady=(7, 0))

    # ------------------------- SHAYARI DESIGNER -------------------------

    def open_designer(self, poem=None):
        if poem is None:
            poems = self.current_poems()
            if not poems:
                messagebox.showinfo("Designer", "Open a shayari first.")
                return
            poem = poems[self.index]
        self.designer_return_to_studio = any(
            item.get("id") == poem.get("id") for item in self.creations
        ) if isinstance(poem, dict) else False
        self.designer_return_category = self.category
        self.designer_return_index = self.index
        self.show_page(
            lambda: self._build_designer(poem),
            "Writing Studio" if self.designer_return_to_studio else self.current_page_name
        )

    def designer_back(self):
        if getattr(self, "designer_return_to_studio", False):
            self.writing_studio()
        else:
            self.category = getattr(self, "designer_return_category", self.category)
            self.index = getattr(self, "designer_return_index", self.index)
            self.reader_page()

    def _build_designer(self, poem):
        self.page_header("Shayari Designer ✧", "Create a shareable poetry card with your preferred style.")
        body = self.page_body()

        workspace = tk.Frame(body, bg=self.palette["bg"])
        workspace.pack(fill="both", expand=True)
        controls = self.make_card(workspace, 15, 13)
        controls.pack(side="left", fill="y", padx=(0, 12))
        controls.configure(width=285)
        controls.pack_propagate(False)

        preview_card = self.make_card(workspace, 12, 12)
        preview_card.pack(side="left", fill="both", expand=True)

        title_var = tk.StringVar(value=self.poem_title(poem))
        background_var = tk.StringVar(value="Petal Pink")
        font_var = tk.StringVar(value="Georgia")
        size_var = tk.IntVar(value=30)
        align_var = tk.StringVar(value="Center")
        layout_var = tk.StringVar(value="Classic")
        image_path_var = tk.StringVar(value="")

        self.make_label(controls, "CARD TITLE", 8, self.palette["muted"], True).pack(anchor="w")
        title_entry = self.make_entry(controls, textvariable=title_var)
        title_entry.pack(fill="x", ipady=7, pady=(5, 11))

        self.make_label(controls, "BACKGROUND", 8, self.palette["muted"], True).pack(anchor="w")
        ttk.Combobox(controls, textvariable=background_var, values=list(DESIGN_BACKGROUNDS.keys()),
                     state="readonly").pack(fill="x", pady=(5, 10))

        self.make_label(controls, "FONT STYLE", 8, self.palette["muted"], True).pack(anchor="w")
        ttk.Combobox(controls, textvariable=font_var, values=["Georgia", "Arial", "Times New Roman"],
                     state="readonly").pack(fill="x", pady=(5, 10))

        self.make_label(controls, "FONT SIZE", 8, self.palette["muted"], True).pack(anchor="w")
        tk.Scale(controls, from_=18, to=44, orient="horizontal", variable=size_var,
                 bg=self.palette["panel"], fg=self.palette["text"],
                 troughcolor=self.palette["card"], highlightthickness=0).pack(fill="x", pady=(0, 8))

        self.make_label(controls, "TEXT ALIGNMENT", 8, self.palette["muted"], True).pack(anchor="w")
        ttk.Combobox(controls, textvariable=align_var, values=["Center", "Left"],
                     state="readonly").pack(fill="x", pady=(5, 10))

        self.make_label(controls, "LAYOUT", 8, self.palette["muted"], True).pack(anchor="w")
        ttk.Combobox(controls, textvariable=layout_var, values=["Classic", "Minimal", "Magazine"],
                     state="readonly").pack(fill="x", pady=(5, 10))

        self.make_label(controls, "OPTIONAL BACKGROUND IMAGE", 8, self.palette["muted"], True).pack(anchor="w")
        path_row = tk.Frame(controls, bg=self.palette["panel"])
        path_row.pack(fill="x", pady=(5, 10))
        self.make_entry(path_row, textvariable=image_path_var).pack(side="left", fill="x", expand=True, ipady=6)
        self.make_button(path_row, "Browse", lambda: self.choose_background(image_path_var),
                         secondary=True, compact=True).pack(side="left", padx=(5, 0))

        self.make_label(preview_card, "LIVE PREVIEW", 8, self.palette["muted"], True).pack(anchor="w", pady=(0, 8))
        preview = tk.Canvas(preview_card, width=410, height=500,
                            bg=self.palette["bg"], highlightthickness=0)
        preview.pack(expand=True)
        poem_box = tk.Text(
            preview_card, height=6, wrap="word",
            bg=self.palette["input"], fg=self.palette["text"],
            insertbackground=self.palette["text"], relief="flat",
            highlightthickness=1, highlightbackground=self.palette["border"],
            font=("Georgia", 10), padx=9, pady=8
        )
        poem_box.pack(fill="x", pady=(10, 10))
        poem_box.insert("1.0", self.poem_text(poem))

        def render_preview(_event=None):
            preview.delete("all")
            bg, fg = DESIGN_BACKGROUNDS.get(background_var.get(), DESIGN_BACKGROUNDS["Petal Pink"])
            preview.configure(bg=self.palette["bg"])
            x1, y1, x2, y2 = 32, 15, 378, 475
            preview.create_rectangle(x1, y1, x2, y2, fill=bg, outline=self.palette["border"], width=2)
            preview.create_text(205, 55, text="LAFZON KA SAFAR",
                                fill=fg, font=("Georgia", 11, "bold"))
            preview.create_line(100, 78, 310, 78, fill=fg, width=1)
            alignment = "w" if align_var.get() == "Left" else "center"
            x = 75 if align_var.get() == "Left" else 205
            preview.create_text(x, 112, text=title_var.get() or "Untitled",
                                fill=fg, font=(font_var.get(), 14, "bold"), anchor="nw" if alignment == "w" else "n",
                                width=270, justify="left" if alignment == "w" else "center")
            poem_text = poem_box.get("1.0", "end-1c").strip()
            preview.create_text(
                x, 185, text=poem_text[:420] + ("…" if len(poem_text) > 420 else ""),
                fill=fg, font=(font_var.get(), max(9, min(13, int(size_var.get() / 2.5)))),
                anchor="nw" if alignment == "w" else "n",
                width=270, justify="left" if alignment == "w" else "center",
            )
            preview.create_text(205, 438, text="Created by Farhat Naaz",
                                fill=fg, font=("Arial", 8, "italic"))

        for variable in (title_var, background_var, font_var, align_var, layout_var, image_path_var):
            variable.trace_add("write", lambda *_: render_preview())
        size_var.trace_add("write", lambda *_: render_preview())
        poem_box.bind("<KeyRelease>", render_preview)
        render_preview()

        bottom = tk.Frame(body, bg=self.palette["bg"])
        bottom.pack(fill="x", pady=(12, 0))
        self.make_button(
            bottom, "Export PNG Image",
            lambda: self.export_design(
                title_var.get(), poem_box.get("1.0", "end-1c"),
                background_var.get(), font_var.get(), size_var.get(),
                align_var.get(), layout_var.get(), image_path_var.get()
            )
        ).pack(side="left")
        self.make_button(bottom, "Back", self.designer_back, secondary=True).pack(side="left", padx=8)

    def choose_background(self, variable):
        filename = filedialog.askopenfilename(
            title="Choose Background Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.webp"), ("All files", "*.*")]
        )
        if filename:
            variable.set(filename)

    def export_design(self, title, poem_text, background, font_name, font_size,
                      alignment, layout, background_image):
        poem_text = poem_text.strip()
        if not poem_text:
            messagebox.showwarning("Empty Shayari", "Designer mein shayari text likhein.")
            return
        filename = filedialog.asksaveasfilename(
            title="Save Shayari Card",
            defaultextension=".png",
            initialfile="Lafzon_Ka_Safar_Card.png",
            filetypes=[("PNG Image", "*.png")]
        )
        if not filename:
            return
        try:
            from PIL import Image, ImageDraw, ImageFont, ImageOps
        except ImportError:
            messagebox.showwarning(
                "Pillow Required",
                "Image export ke liye Pillow install karein:\n\npython -m pip install pillow"
            )
            return

        try:
            width, height = 1200, 1500
            bg_hex, fg_hex = DESIGN_BACKGROUNDS.get(background, DESIGN_BACKGROUNDS["Petal Pink"])
            if background_image and os.path.isfile(background_image):
                with Image.open(background_image) as source:
                    image = ImageOps.fit(source.convert("RGB"), (width, height))
            else:
                image = Image.new("RGB", (width, height), bg_hex)
            draw = ImageDraw.Draw(image)
            bg_rgb = tuple(int(bg_hex[i:i + 2], 16) for i in (1, 3, 5))
            fg_rgb = tuple(int(fg_hex[i:i + 2], 16) for i in (1, 3, 5))
            accent_rgb = (217, 70, 141) if sum(bg_rgb) > 390 else (249, 168, 212)

            margin = 75
            if layout == "Classic":
                draw.rounded_rectangle((margin, margin, width - margin, height - margin),
                                        radius=35, outline=accent_rgb, width=5)
            elif layout == "Magazine":
                draw.rectangle((0, 0, width, 26), fill=accent_rgb)
                draw.rectangle((margin, margin, width - margin, height - margin),
                               outline=accent_rgb, width=3)
                draw.ellipse((width - 230, 95, width - 145, 180), fill=accent_rgb)
            else:
                draw.line((margin, 190, width - margin, 190), fill=accent_rgb, width=4)
                draw.line((margin, height - 170, width - margin, height - 170), fill=accent_rgb, width=4)

            font_candidates = {
                "Georgia": ["georgia.ttf", "Georgia.ttf", "DejaVuSerif.ttf"],
                "Arial": ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"],
                "Times New Roman": ["times.ttf", "Times New Roman.ttf", "DejaVuSerif.ttf"],
            }
            windows_fonts = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
            title_font = body_font = footer_font = None
            for candidate in font_candidates.get(font_name, ["arial.ttf"]):
                try:
                    title_font = ImageFont.truetype(os.path.join(windows_fonts, candidate), 47)
                    body_font = ImageFont.truetype(os.path.join(windows_fonts, candidate), int(font_size))
                    footer_font = ImageFont.truetype(os.path.join(windows_fonts, candidate), 24)
                    break
                except OSError:
                    try:
                        title_font = ImageFont.truetype(candidate, 47)
                        body_font = ImageFont.truetype(candidate, int(font_size))
                        footer_font = ImageFont.truetype(candidate, 24)
                        break
                    except OSError:
                        continue
            if title_font is None:
                title_font = ImageFont.load_default()
                body_font = ImageFont.load_default()
                footer_font = ImageFont.load_default()

            title = title.strip() or "Untitled"
            draw.text((width // 2, 230), "LAFZON KA SAFAR",
                      fill=fg_rgb, font=footer_font, anchor="mm")
            draw.text((width // 2, 330), title, fill=fg_rgb, font=title_font, anchor="mm")

            max_width = width - 2 * margin - 70
            lines = []
            for paragraph in poem_text.splitlines():
                if not paragraph:
                    lines.append("")
                    continue
                words = paragraph.split()
                current = ""
                for word in words:
                    test = (current + " " + word).strip()
                    if draw.textbbox((0, 0), test, font=body_font)[2] <= max_width:
                        current = test
                    else:
                        if current:
                            lines.append(current)
                        current = word
                if current:
                    lines.append(current)

            line_height = int(font_size * 1.65)
            available_top, available_bottom = 430, height - 250
            max_lines = max(1, (available_bottom - available_top) // max(1, line_height))
            if len(lines) > max_lines:
                lines = lines[:max_lines - 1] + ["…"]
            total_height = len(lines) * line_height
            y = available_top + max(0, (available_bottom - available_top - total_height) // 2)
            anchor = "lm" if alignment == "Left" else "mm"
            x = margin + 40 if alignment == "Left" else width // 2
            for line in lines:
                draw.text((x, y), line, fill=fg_rgb, font=body_font, anchor=anchor)
                y += line_height

            draw.text((width // 2, height - 135), "Created by Farhat Naaz",
                      fill=fg_rgb, font=footer_font, anchor="mm")
            image.save(filename, "PNG")
            messagebox.showinfo("Image Saved", f"Your poetry card has been saved:\n{filename}")
        except Exception as error:
            messagebox.showerror("Image Export Error", str(error))

    # ------------------------- CLOSE -------------------------

    def close_app(self):
        self.save_favourites()
        self.save_creations()
        self.save_settings()
        self.save_activity()
        self.root.destroy()


if __name__ == "__main__":
    app_root = tk.Tk()
    application = LafzonKaSafarV9(app_root)
    app_root.mainloop()


