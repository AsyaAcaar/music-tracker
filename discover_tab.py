# discover_tab.py  ->  🎰 Discover sekmesi
# ---------------------------------------------------------------
# Kullanıcı bir mood seçer ve SPIN butonuna basar.
# Çark döner, şarkı adları hızla değişir, sonunda rastgele bir şarkı seçilir.
#
# main.py bu dosyadan iki fonksiyon bekler:
#   create_tab(parent) -> sekmenin Frame'ini oluşturup döndürür
#   refresh()          -> sekmeye her geçildiğinde çalışır
# ---------------------------------------------------------------

import random
import tkinter as tk
from tkinter import ttk, messagebox

import data

# --- Sekmenin kullandığı değişkenler (modül seviyesinde) ---
songs = data.load_songs()   # 200 şarkı, uygulama açılırken bir kez okunur
selected_mood = None        # tk.StringVar, create_tab içinde oluşturulur
mood_buttons = {}           # {"Happy": buton, ...}
current_song = None         # Çarkın en son seçtiği şarkı (pandas satırı)
wheel_angle = 0             # Çarkın şu anki dönüş açısı (derece)
is_spinning = False         # Çark dönerken tekrar SPIN yapılmasın diye

# --- Çark ayarları ---
WHEEL_W, WHEEL_H = 260, 280     # Canvas boyutu
CENTER_X, CENTER_Y = 130, 150   # Çarkın merkezi
RADIUS = 110                    # Çarkın yarıçapı
# 4 mood rengi 2 kez -> 8 dilim
WHEEL_COLORS = [data.MOOD_COLORS[m] for m in data.MOODS] * 2
TOTAL_STEPS = 40                # Animasyon kaç adım sürsün

FONT = "Helvetica"


def setup_styles():
    """Mood butonları için seçili / seçili değil stillerini oluşturur."""
    style = ttk.Style()
    for mood in data.MOODS + ["Any"]:
        color = data.MOOD_COLORS.get(mood, data.ACCENT)  # "Any" için mor
        # Seçili değil: koyu kutu, renkli yazı
        style.configure(f"{mood}.TButton", background=data.CARD, foreground=color,
                        font=(FONT, 12, "bold"), padding=(14, 8))
        style.map(f"{mood}.TButton", background=[("active", "#3A3A52")])
        # Seçili: renkli kutu, koyu yazı
        style.configure(f"{mood}Selected.TButton", background=color,
                        foreground=data.BG, font=(FONT, 12, "bold"), padding=(14, 8))
        style.map(f"{mood}Selected.TButton", background=[("active", color)])

    style.configure("Spin.TButton", font=(FONT, 16, "bold"), padding=(40, 10))


def create_tab(parent):
    # global: bu değişkenlere fonksiyon içinde yeni değer atayacağımızı söyler
    global selected_mood, wheel_canvas, spin_button, song_label, artist_label
    global info_label, features_label, fav_button, hint_label

    setup_styles()
    frame = ttk.Frame(parent, padding=15)

    # --- 1) Mood seçimi ---
    ttk.Label(frame, text="How do you feel today?", style="Heading.TLabel").pack()
    hint_label = ttk.Label(frame, style="Muted.TLabel")
    hint_label.pack(pady=(2, 8))

    mood_row = ttk.Frame(frame)
    mood_row.pack(pady=(0, 10))
    selected_mood = tk.StringVar(value="Any")

    for mood in data.MOODS + ["Any"]:
        emoji = data.MOOD_EMOJI.get(mood, "🎲")
        # ÖNEMLİ: lambda m=mood -> döngüdeki o anki mood değerini "dondurur".
        # Sadece lambda: select_mood(mood) yazsaydık bütün butonlar son değeri ("Any") seçerdi.
        button = ttk.Button(mood_row, text=f"{emoji} {mood}",
                            command=lambda m=mood: select_mood(m))
        button.pack(side="left", padx=5)
        mood_buttons[mood] = button

    # --- 2) Alt kısım: solda çark, sağda sonuç kartı ---
    content = ttk.Frame(frame)
    content.pack(fill="both", expand=True)

    # Sol: çark + SPIN butonu
    left = ttk.Frame(content)
    left.pack(side="left", padx=(30, 20))
    # Canvas: üzerine şekil (daire, dilim, üçgen) çizebildiğimiz alan
    wheel_canvas = tk.Canvas(left, width=WHEEL_W, height=WHEEL_H,
                             bg=data.BG, highlightthickness=0)
    wheel_canvas.pack()
    spin_button = ttk.Button(left, text="SPIN 🎰", style="Spin.TButton", command=spin)
    spin_button.pack(pady=10)

    # Sağ: sonuç kartı (tk.Frame -> arka plan rengini kolayca verebiliyoruz)
    card = tk.Frame(content, bg=data.CARD, padx=25, pady=25)
    card.pack(side="left", fill="both", expand=True, padx=(0, 20), pady=10)

    tk.Label(card, text="YOUR SONG", bg=data.CARD, fg=data.MUTED,
             font=(FONT, 10, "bold")).pack(anchor="w")
    song_label = tk.Label(card, text="Pick a mood and press SPIN!", bg=data.CARD,
                          fg=data.TEXT, font=(FONT, 20, "bold"),
                          wraplength=360, justify="left")   # wraplength: uzun yazıyı alt satıra geçirir
    song_label.pack(anchor="w", pady=(8, 2))
    artist_label = tk.Label(card, text="", bg=data.CARD, fg=data.MUTED, font=(FONT, 14))
    artist_label.pack(anchor="w")
    info_label = tk.Label(card, text="", bg=data.CARD, fg=data.TEXT, font=(FONT, 13, "bold"))
    info_label.pack(anchor="w", pady=(18, 4))
    features_label = tk.Label(card, text="", bg=data.CARD, fg=data.MUTED, font=(FONT, 11))
    features_label.pack(anchor="w")

    button_row = tk.Frame(card, bg=data.CARD)
    button_row.pack(anchor="w", pady=(25, 0))
    fav_button = ttk.Button(button_row, text="❤️ Add to Favorites", command=add_to_favorites)
    fav_button.pack(side="left")
    # Henüz şarkı seçilmediği için buton kapalı başlar
    fav_button.state(["disabled"])

    draw_wheel()
    select_mood("Any")
    return frame


def select_mood(mood):
    """Bir mood butonuna basılınca çalışır: seçimi kaydeder ve butonları boyar."""
    selected_mood.set(mood)
    for m, button in mood_buttons.items():
        if m == mood:
            button.configure(style=f"{m}Selected.TButton")
        else:
            button.configure(style=f"{m}.TButton")

    if mood == "Any":
        hint_label.config(text="Selected: 🎲 Any mood (all 200 songs)")
    else:
        count = len(songs[songs["Mood"] == mood])
        hint_label.config(text=f"Selected: {data.MOOD_EMOJI[mood]} {mood} ({count} songs)")


def draw_wheel():
    """Çarkı wheel_angle açısına göre baştan çizer."""
    wheel_canvas.delete("all")  # Önceki çizimi sil
    slice_angle = 360 / len(WHEEL_COLORS)  # 8 dilim -> her biri 45 derece
    x1, y1 = CENTER_X - RADIUS, CENTER_Y - RADIUS
    x2, y2 = CENTER_X + RADIUS, CENTER_Y + RADIUS

    # enumerate: hem sıra numarasını (i) hem elemanı (color) verir
    for i, color in enumerate(WHEEL_COLORS):
        wheel_canvas.create_arc(x1, y1, x2, y2,
                                start=wheel_angle + i * slice_angle, extent=slice_angle,
                                fill=color, outline=data.BG, width=3)

    # Ortadaki daire
    wheel_canvas.create_oval(CENTER_X - 28, CENTER_Y - 28, CENTER_X + 28, CENTER_Y + 28,
                             fill=data.BG, outline=data.TEXT, width=2)
    wheel_canvas.create_text(CENTER_X, CENTER_Y, text="🎵", font=(FONT, 20), fill=data.TEXT)
    # Üstteki ok (üçgen)
    wheel_canvas.create_polygon(CENTER_X - 14, 15, CENTER_X + 14, 15, CENTER_X, 48,
                                fill="white", outline=data.BG, width=2)


def spin():
    """SPIN butonuna basılınca çalışır: animasyonu başlatır."""
    global is_spinning
    if is_spinning:
        return

    mood = selected_mood.get()
    # Pandas filtreleme: sadece seçilen mood'daki şarkılar
    if mood == "Any":
        candidates = songs
    else:
        candidates = songs[songs["Mood"] == mood]

    is_spinning = True
    spin_button.state(["disabled"])       # Dönerken buton kapalı
    fav_button.state(["disabled"])
    info_label.config(text="Spinning...", fg=data.MUTED)
    features_label.config(text="")
    animate(0, candidates)


def animate(step, candidates):
    """Çarkı biraz döndürür ve kendini after() ile tekrar çağırır."""
    global wheel_angle, is_spinning

    # Hız: başta 30 derece, her adımda azalır (en az 2) -> çark yavaşlayarak durur
    speed = max(2, 30 - step)
    wheel_angle = (wheel_angle + speed) % 360
    draw_wheel()

    # Ekranda rastgele bir şarkı adı göster (çark efekti)
    index = random.choice(list(candidates.index))
    song = candidates.loc[index]
    song_label.config(text=song["Song"])
    artist_label.config(text=song["Artist"])

    if step < TOTAL_STEPS:
        # after(ms, fonksiyon, argümanlar): fonksiyonu ms milisaniye sonra çalıştırır.
        # time.sleep kullanmıyoruz çünkü sleep pencereyi dondurur; after dondurmaz.
        # Bekleme süresi her adımda biraz uzar -> yavaşlama hissi
        wheel_canvas.after(40 + step * 3, animate, step + 1, candidates)
    else:
        is_spinning = False
        spin_button.state(["!disabled"])  # "!" = durumu kaldır -> buton tekrar açık
        show_result(song)


def show_result(song):
    """Son seçilen şarkıyı karta yazar."""
    global current_song
    current_song = song
    mood = song["Mood"]

    song_label.config(text=song["Song"])
    artist_label.config(text=song["Artist"])
    info_label.config(text=f"{song['Genre']}   •   {data.MOOD_EMOJI[mood]} {mood}",
                      fg=data.MOOD_COLORS[mood])
    features_label.config(text=f"Valence: {song['Valence']:.2f}    "
                               f"Energy: {song['Energy']:.2f}    "
                               f"Popularity: {song['Popularity']}")
    fav_button.state(["!disabled"])


def add_to_favorites():
    if current_song is None:
        return
    if data.add_favorite(current_song):
        messagebox.showinfo("Added", f"\"{current_song['Song']}\" was added to your favorites ❤️")
    else:
        messagebox.showinfo("Already added", f"\"{current_song['Song']}\" is already in your favorites.")


def refresh():
    pass  # Bu sekmede yenilenecek veri yok (şarkı listesi değişmiyor)
