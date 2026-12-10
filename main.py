# main.py
# ---------------------------------------------------------------
# Uygulamanın başlangıç dosyası. Çalıştırmak için: python main.py
# Görevi: pencereyi açmak, temayı ayarlamak ve 4 sekmeyi eklemek.
# Her sekmenin kodu kendi dosyasındadır.
# ---------------------------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox

import data

# Sekme modülleri (her biri create_tab ve refresh fonksiyonlarına sahip)
import discover_tab
import search_tab
import favorites_tab
import stats_tab

FONT = "Helvetica"


def setup_style(root):
    """Bütün ttk widget'larının renklerini ve fontlarını tek yerden ayarlar."""
    style = ttk.Style(root)
    style.theme_use("clam")  # 'clam' teması renk değiştirmeye en uygun tema

    # "." = bütün widget'lar için varsayılan ayar
    style.configure(".", background=data.BG, foreground=data.TEXT, font=(FONT, 11))
    style.configure("TFrame", background=data.BG)
    style.configure("TLabel", background=data.BG, foreground=data.TEXT)
    style.configure("Title.TLabel", font=(FONT, 20, "bold"))
    style.configure("Heading.TLabel", font=(FONT, 15, "bold"))
    style.configure("Muted.TLabel", foreground=data.MUTED)

    # Sekmeler
    # bordercolor/lightcolor/darkcolor: 'clam' temasının beyaz kenarlıklarını gizler
    style.configure("TNotebook", background=data.BG, borderwidth=0,
                    bordercolor=data.BG, lightcolor=data.BG, darkcolor=data.BG)
    style.configure("TNotebook.Tab", background=data.CARD, foreground=data.MUTED,
                    padding=(18, 8), font=(FONT, 11, "bold"),
                    bordercolor=data.BG, lightcolor=data.CARD, darkcolor=data.CARD)
    # map: duruma göre (seçili, üzerine gelinmiş...) farklı renk verir
    style.map("TNotebook.Tab",
              background=[("selected", data.ACCENT)],
              foreground=[("selected", "white")])

    # Ana buton (mor)
    style.configure("TButton", background=data.ACCENT, foreground="white",
                    padding=(12, 6), borderwidth=0, font=(FONT, 11, "bold"))
    style.map("TButton",
              background=[("disabled", "#4B4B63"), ("active", "#7C3AED")],
              foreground=[("disabled", data.MUTED)])

    # İkincil buton (koyu)
    style.configure("Secondary.TButton", background=data.CARD, foreground=data.TEXT)
    style.map("Secondary.TButton",
              background=[("disabled", data.BG), ("active", "#3A3A52")],
              foreground=[("disabled", "#5A5A70")])

    # Tablo (Treeview)
    style.configure("Treeview", background=data.CARD, fieldbackground=data.CARD,
                    foreground=data.TEXT, rowheight=28, borderwidth=0,
                    bordercolor=data.CARD, lightcolor=data.CARD, darkcolor=data.CARD)
    style.configure("Treeview.Heading", background=data.BG, foreground=data.TEXT,
                    font=(FONT, 11, "bold"), borderwidth=0)
    style.map("Treeview", background=[("selected", data.ACCENT)],
              foreground=[("selected", "white")])
    style.map("Treeview.Heading", background=[("active", data.CARD)])

    # Kaydırma çubuğu
    style.configure("Vertical.TScrollbar", background=data.CARD, troughcolor=data.BG,
                    bordercolor=data.BG, arrowcolor=data.MUTED)

    # Giriş kutusu ve açılır liste
    style.configure("TEntry", fieldbackground=data.CARD, foreground=data.TEXT,
                    insertcolor=data.TEXT, padding=6, bordercolor=data.MUTED,
                    lightcolor=data.CARD, darkcolor=data.CARD)
    style.configure("TCombobox", fieldbackground=data.CARD, foreground=data.TEXT,
                    background=data.CARD, arrowcolor=data.TEXT, padding=5)
    style.map("TCombobox",
              fieldbackground=[("readonly", data.CARD)],
              foreground=[("readonly", data.TEXT)],
              selectbackground=[("readonly", data.CARD)],
              selectforeground=[("readonly", data.TEXT)])
    # Combobox'ın açılan listesi ttk değil, klasik Listbox'tır; onu option_add ile boyarız
    root.option_add("*TCombobox*Listbox.background", data.CARD)
    root.option_add("*TCombobox*Listbox.foreground", data.TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", data.ACCENT)


def build_app():
    """Pencereyi ve sekmeleri oluşturur, (root, notebook) döndürür."""
    root = tk.Tk()
    root.title("Music Tracker")
    root.geometry("960x700")
    root.minsize(900, 650)
    root.configure(bg=data.BG)
    setup_style(root)

    # Üst başlık
    ttk.Label(root, text="🎵 Music Tracker", style="Title.TLabel").pack(pady=(15, 0))
    ttk.Label(root, text="Discover songs that match your mood",
              style="Muted.TLabel").pack(pady=(0, 10))

    # Notebook = sekmeli yapı
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    # (modül, sekme başlığı) listesi
    tabs = [
        (discover_tab, "🎰 Discover"),
        (search_tab, "🔍 Search"),
        (favorites_tab, "❤️ Favorites"),
        (stats_tab, "📊 Statistics"),
    ]
    for module, title in tabs:
        frame = module.create_tab(notebook)
        notebook.add(frame, text=title)

    # Sekme değişince o sekmenin refresh() fonksiyonunu çalıştır.
    # Örn: Search'te favori eklenip Favorites sekmesine geçilince liste güncellenir.
    def on_tab_changed(event):
        index = notebook.index(notebook.select())
        tabs[index][0].refresh()

    notebook.bind("<<NotebookTabChanged>>", on_tab_changed)
    return root, notebook


def main():
    # songs.csv yoksa uygulama çalışamaz: kullanıcıya açık bir mesaj göster
    if not data.SONGS_FILE.exists():
        root = tk.Tk()
        root.withdraw()  # boş ana pencereyi gizle, sadece hata mesajı görünsün
        messagebox.showerror("Error", "songs.csv not found!\n"
                             "Put songs.csv in the same folder as main.py.")
        return

    root, notebook = build_app()
    root.mainloop()  # Pencereyi açık tutar ve olayları (tıklama vb.) dinler


# Bu dosya doğrudan çalıştırıldığında main() başlasın
if __name__ == "__main__":
    main()
