# search_tab.py  ->  🔍 Search sekmesi
# ---------------------------------------------------------------
# Kullanıcı şarkı veya sanatçı adı yazar, istersen mood seçer.
# Sonuçlar tabloda listelenir, seçilen şarkı favorilere eklenebilir.
# ---------------------------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox

import data

songs = data.load_songs()   # 200 şarkı
COLUMNS = ("Song", "Artist", "Genre", "Mood", "Popularity")
WIDTHS = {"Song": 280, "Artist": 230, "Genre": 110, "Mood": 110, "Popularity": 90}


def create_tab(parent):
    global search_entry, mood_box, result_label, tree

    frame = ttk.Frame(parent, padding=15)

    # --- 1) Arama satırı ---
    ttk.Label(frame, text="Search songs or artists", style="Heading.TLabel").pack(anchor="w")
    bar = ttk.Frame(frame)
    bar.pack(fill="x", pady=(8, 5))

    search_entry = ttk.Entry(bar, width=35, font=("Helvetica", 12))
    search_entry.pack(side="left", padx=(0, 8))
    # bind: bir olayı (Enter tuşu) bir fonksiyona bağlar. event parametresi Tkinter'dan gelir.
    search_entry.bind("<Return>", lambda event: do_search())

    ttk.Label(bar, text="Mood:").pack(side="left", padx=(5, 4))
    # Combobox: açılır seçim listesi. readonly -> kullanıcı elle yazamaz, sadece seçer
    mood_box = ttk.Combobox(bar, values=["All"] + data.MOODS, state="readonly", width=10)
    mood_box.current(0)  # İlk eleman ("All") seçili başlasın
    mood_box.pack(side="left", padx=(0, 8))
    mood_box.bind("<<ComboboxSelected>>", lambda event: do_search())

    ttk.Button(bar, text="🔍 Search", command=do_search).pack(side="left", padx=(0, 5))
    ttk.Button(bar, text="Clear", style="Secondary.TButton",
               command=clear_search).pack(side="left")

    result_label = ttk.Label(frame, style="Muted.TLabel")
    result_label.pack(anchor="w", pady=(5, 5))

    # --- 2) Sonuç tablosu ---
    table_frame = ttk.Frame(frame)
    table_frame.pack(fill="both", expand=True)
    # show="headings": soldaki boş ağaç sütununu gizler, sadece başlıklar görünür
    tree = ttk.Treeview(table_frame, columns=COLUMNS, show="headings", height=10)
    for col in COLUMNS:
        tree.heading(col, text=col)
        tree.column(col, width=WIDTHS[col], anchor="center" if col == "Popularity" else "w")
    # tag: satırları gruplayıp renk vermek için. Her mood kendi renginde yazılır.
    for mood in data.MOODS:
        tree.tag_configure(mood, foreground=data.MOOD_COLORS[mood])

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    # Çift tıklayınca da favorilere eklensin
    tree.bind("<Double-1>", lambda event: add_to_favorites())

    # --- 3) Alt butonlar ---
    buttons = ttk.Frame(frame)
    buttons.pack(fill="x", pady=(10, 0))
    ttk.Button(buttons, text="❤️ Add to Favorites",
               command=add_to_favorites).pack(side="left")
    ttk.Label(buttons, text="Tip: double-click a song to add it to favorites",
              style="Muted.TLabel").pack(side="right")

    do_search()  # Başlangıçta bütün şarkıları göster.
    return frame


def do_search():
    """Arama kutusundaki metne ve seçili mood'a göre şarkıları filtreler."""
    text = search_entry.get().strip()  # strip: baştaki/sondaki boşlukları siler
    mood = mood_box.get()
    result = songs

    if text != "":
        # str.contains: metin şarkı adının içinde geçiyor mu?
        # case=False -> büyük/küçük harf farkı yok, regex=False -> metni olduğu gibi ara
        in_song = result["Song"].str.contains(text, case=False, regex=False)
        in_artist = result["Artist"].str.contains(text, case=False, regex=False)
        result = result[in_song | in_artist]   # | = "veya"

    if mood != "All":
        result = result[result["Mood"] == mood]

    result = result.sort_values("Popularity", ascending=False)
    show_results(result)


def show_results(result):
    """Tabloyu temizleyip sonuçları yazar."""
    tree.delete(*tree.get_children())  # Eski satırların hepsini sil
    # iterrows: tablonun her satırını (index, satır) olarak verir
    for index, row in result.iterrows():
        mood = row["Mood"]
        # iid=str(index): satırın kimliği = DataFrame'deki index.
        # Böylece seçilen satırdan şarkıya songs.loc[index] ile ulaşırız.
        tree.insert("", "end", iid=str(index), tags=(mood,),
                    values=(row["Song"], row["Artist"], row["Genre"],
                            f"{data.MOOD_EMOJI[mood]} {mood}", row["Popularity"]))

    if len(result) == 0:
        result_label.config(text="No songs found 😕  Try another name.")
    else:
        result_label.config(text=f"{len(result)} songs found")


def clear_search():
    search_entry.delete(0, "end")
    mood_box.current(0)
    do_search()


def get_selected_song():
    """Tabloda seçili şarkıyı döndürür. Seçim yoksa uyarı verip None döndürür."""
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No selection", "Please select a song from the list first.")
        return None
    return songs.loc[int(selected[0])]


def add_to_favorites():
    song = get_selected_song()
    if song is None:
        return
    if data.add_favorite(song):
        messagebox.showinfo("Added", f"\"{song['Song']}\" was added to your favorites ❤️")
    else:
        messagebox.showinfo("Already added", f"\"{song['Song']}\" is already in your favorites.")


def refresh():
    pass  # Şarkı listesi değişmediği için yenilemeye gerek yok
