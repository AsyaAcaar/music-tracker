# favorites_tab.py  ->  ❤️ Favorites sekmesi
# ---------------------------------------------------------------
# favorites.csv dosyasındaki şarkıları listeler.
# Seçilen şarkı favorilerden çıkarılabilir.
# ---------------------------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox

import data

COLUMNS = ("Song", "Artist", "Genre", "Mood")
WIDTHS = {"Song": 300, "Artist": 260, "Genre": 130, "Mood": 120}


def create_tab(parent):
    global tree, count_label, empty_label

    frame = ttk.Frame(parent, padding=15)

    # --- 1) Başlık ve sayaç ---
    top = ttk.Frame(frame)
    top.pack(fill="x")
    ttk.Label(top, text="Your Favorite Songs", style="Heading.TLabel").pack(side="left")
    count_label = ttk.Label(top, style="Muted.TLabel")
    count_label.pack(side="right")

    # --- 2) Tablo ---
    table_frame = ttk.Frame(frame)
    table_frame.pack(fill="both", expand=True, pady=10)
    tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=12)
    for col in COLUMNS:
        tree.heading(col, text=col)
        tree.column(col, width=WIDTHS[col], anchor="w")
    for mood in data.MOODS:
        tree.tag_configure(mood, foreground=data.MOOD_COLORS[mood])

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Liste boşken gösterilecek mesaj
    empty_label = ttk.Label(frame, style="Muted.TLabel")
    empty_label.pack()

    # --- 3) Butonlar ---
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=(5, 0))
    ttk.Button(buttons, text="🗑 Remove from Favorites",
               command=remove_selected).pack(side="left")

    refresh()
    return frame


def refresh():
    """favorites.csv'yi tekrar okuyup tabloyu baştan doldurur.
    main.py, bu sekmeye her geçildiğinde bu fonksiyonu çağırır."""
    favorites = data.load_favorites()

    tree.delete(*tree.get_children())
    for _, row in favorites.iterrows():   # _ : index'e ihtiyacımız yok
        mood = row["Mood"]
        tree.insert("", "end", tags=(mood,),
                    values=(row["Song"], row["Artist"], row["Genre"],
                            f"{data.MOOD_EMOJI[mood]} {mood}"))

    count_label.config(text=f"{len(favorites)} songs")
    if favorites.empty:
        empty_label.config(text="No favorites yet. Spin the wheel or search for songs! 🎰")
    else:
        empty_label.config(text="")


def get_selected():
    """Seçili satırın (şarkı, sanatçı) bilgisini döndürür. Seçim yoksa None."""
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a song first.")
        return None
    values = tree.item(selected[0], "values")  # Satırdaki değerler (tuple)
    # str(): Tkinter "505" gibi değerleri sayıya çevirebilir, metne geri çeviriyoruz
    return str(values[0]), str(values[1])      # Song, Artist


def remove_selected():
    selected = get_selected()
    if selected is None:
        return
    song, artist = selected
    # askyesno: Evet/Hayır popup'ı. Evet -> True, Hayır -> False
    if messagebox.askyesno("Remove", f"Remove \"{song}\" from your favorites?"):
        data.remove_favorite(song, artist)
        refresh()

