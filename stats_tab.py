# stats_tab.py  ->  📊 Statistics sekmesi
# ---------------------------------------------------------------
# Özet kutuları + 2 grafik (sekmenin İÇİNDE):
#   1) Favorilerin mood dağılımı (bar grafik)
#   2) Mood haritası: valence (x) - energy (y), her şarkı bir nokta
# Ayrıca "My Music Personality" kartı (ayrı küçük pencere).
# ---------------------------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
# FigureCanvasTkAgg: Matplotlib grafiğini Tkinter penceresinin içine yerleştirir
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MaxNLocator

import data

songs = data.load_songs()
FONT = "Helvetica"

# Favorilerde en çok hangi mood varsa o kişilik seçilir
PERSONALITIES = {
    "Happy": ("Sunshine Spirit", "☀", "You love bright, upbeat songs that lift everyone's mood."),
    "Calm": ("Chill Soul", "🌙", "You enjoy relaxed, feel-good songs. Your playlist feels like a cozy café."),
    "Intense": ("Energy Hunter", "⚡", "You like powerful, high-energy tracks with a darker edge."),
    "Sad": ("Deep Feeler", "🌧", "You connect with emotional songs that tell a story."),
}


def create_tab(parent):
    global frame, card_values, figure, canvas

    frame = ttk.Frame(parent, padding=15)

    # --- 1) Üst satır: 3 özet kutusu + kişilik butonu ---
    top = ttk.Frame(frame)
    top.pack(fill="x")
    card_values = {}  # {"songs": label, ...} -> refresh'te güncellemek için
    for key, title in [("songs", "Songs in library"), ("favorites", "Your favorites"),
                       ("top_mood", "Your top mood")]:
        card_values[key] = make_card(top, title)

    ttk.Button(top, text="🧬 My Music Personality",
               command=show_personality).pack(side="right", padx=5)

    # --- 2) Grafik alanı ---
    # Figure: Matplotlib'in "tuvali". facecolor: arka plan rengi
    figure = Figure(figsize=(9, 4.2), dpi=100, facecolor=data.BG)
    canvas = FigureCanvasTkAgg(figure, master=frame)
    canvas.get_tk_widget().pack(fill="both", expand=True, pady=(15, 0))

    refresh()
    return frame


def make_card(parent, title):
    """Koyu bir kutu oluşturur; büyük sayının yazılacağı Label'ı döndürür."""
    card = tk.Frame(parent, bg=data.CARD, padx=18, pady=10)
    card.pack(side="left", padx=(0, 10))
    value = tk.Label(card, text="-", bg=data.CARD, fg=data.TEXT, font=(FONT, 20, "bold"))
    value.pack(anchor="w")
    tk.Label(card, text=title, bg=data.CARD, fg=data.MUTED, font=(FONT, 10)).pack(anchor="w")
    return value


def style_axis(ax, title):
    """Grafiği koyu temaya uygun renklere boyar."""
    ax.set_facecolor(data.CARD)
    ax.set_title(title, color=data.TEXT, fontsize=12, fontweight="bold")
    ax.tick_params(colors=data.MUTED)
    ax.xaxis.label.set_color(data.MUTED)
    ax.yaxis.label.set_color(data.MUTED)
    for spine in ax.spines.values():   # spines: grafiğin kenar çizgileri
        spine.set_color(data.CARD)


def refresh():
    """Özet kutularını ve grafikleri güncel favorilere göre yeniden çizer.
    main.py, bu sekmeye her geçildiğinde bu fonksiyonu çağırır."""
    favorites = data.load_favorites()

    # --- Özet kutuları ---
    card_values["songs"].config(text=str(len(songs)))
    card_values["favorites"].config(text=str(len(favorites)))
    if favorites.empty:
        card_values["top_mood"].config(text="-", fg=data.TEXT)
    else:
        # value_counts: her mood kaç kez geçiyor; idxmax: en çok geçen
        top_mood = favorites["Mood"].value_counts().idxmax()
        card_values["top_mood"].config(text=f"{data.MOOD_EMOJI[top_mood]} {top_mood}",
                                       fg=data.MOOD_COLORS[top_mood])

    # --- Grafikler ---
    figure.clear()                       # Eski grafikleri sil
    ax1, ax2 = figure.subplots(1, 2)     # 1 satır, 2 sütun grafik

    # Grafik 1: Favorilerin mood dağılımı
    counts = favorites["Mood"].value_counts()
    values = [counts.get(mood, 0) for mood in data.MOODS]  # olmayan mood için 0
    colors = [data.MOOD_COLORS[mood] for mood in data.MOODS]
    ax1.bar(data.MOODS, values, color=colors)
    ax1.yaxis.set_major_locator(MaxNLocator(integer=True))  # y ekseninde sadece tam sayılar
    style_axis(ax1, "Your Favorites by Mood")
    if favorites.empty:
        ax1.text(0.5, 0.5, "No favorites yet", transform=ax1.transAxes,
                 ha="center", color=data.MUTED, fontsize=12)

    # Grafik 2: Mood haritası (bütün kütüphane)
    for mood in data.MOODS:
        part = songs[songs["Mood"] == mood]
        ax2.scatter(part["Valence"], part["Energy"], color=data.MOOD_COLORS[mood],
                    label=mood, s=22, alpha=0.85)
    # Favorileri beyaz halka ile işaretle
    if not favorites.empty:
        ax2.scatter(favorites["Valence"], favorites["Energy"], facecolors="none",
                    edgecolors="white", s=90, linewidths=1.5, label="Favorite")
    # Mood kuralının sınırları
    ax2.axvline(0.5, color=data.MUTED, linestyle="--", linewidth=1)
    ax2.axhline(0.6, color=data.MUTED, linestyle="--", linewidth=1)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.set_xlabel("Valence (positivity)")
    ax2.set_ylabel("Energy")
    style_axis(ax2, "Mood Map of the Library")
    ax2.legend(fontsize=8, loc="lower right", facecolor=data.BG,
               edgecolor=data.CARD, labelcolor=data.TEXT)

    figure.tight_layout()   # Grafikler birbirine taşmasın
    canvas.draw()           # Değişiklikleri ekrana yansıt


def show_personality():
    """Favorilere göre 'müzik kişiliği' kartını ayrı bir pencerede gösterir."""
    favorites = data.load_favorites()
    if favorites.empty:
        messagebox.showinfo("No favorites",
                            "Add some favorite songs first to discover your music personality!")
        return

    mood_counts = favorites["Mood"].value_counts()
    top_mood = mood_counts.idxmax()
    percent = round(mood_counts[top_mood] / len(favorites) * 100)
    name, emoji, description = PERSONALITIES[top_mood]
    top_artist = favorites["Artist"].value_counts().idxmax()
    color = data.MOOD_COLORS[top_mood]

    # Toplevel: ana pencerenin üstünde açılan ayrı, küçük bir pencere
    window = tk.Toplevel(frame)
    window.title("My Music Personality")
    window.configure(bg=data.CARD, padx=30, pady=25)
    window.resizable(False, False)
    window.transient(frame.winfo_toplevel())  # Ana pencerenin önünde kalsın

    tk.Label(window, text="YOUR MUSIC PERSONALITY", bg=data.CARD, fg=data.MUTED,
             font=(FONT, 10, "bold")).pack()
    tk.Label(window, text=emoji, bg=data.CARD, fg=color, font=(FONT, 48)).pack(pady=(10, 0))
    tk.Label(window, text=name, bg=data.CARD, fg=color, font=(FONT, 24, "bold")).pack()
    tk.Label(window, text=description, bg=data.CARD, fg=data.TEXT, font=(FONT, 12),
             wraplength=320, justify="center").pack(pady=(8, 15))

    details = (f"{percent}% of your favorites are {top_mood}\n"
               f"Favorite songs: {len(favorites)}\n"
               f"Most liked artist: {top_artist}\n"
               f"Average valence: {favorites['Valence'].mean():.2f}   "
               f"Average energy: {favorites['Energy'].mean():.2f}")
    tk.Label(window, text=details, bg=data.CARD, fg=data.MUTED, font=(FONT, 11),
             justify="center").pack()

    ttk.Button(window, text="Close", command=window.destroy).pack(pady=(18, 0))
