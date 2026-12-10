# data.py
# ---------------------------------------------------------------
# Ortak dosya: Bütün sekmeler veriye BU dosyadaki fonksiyonlarla ulaşır.
# - songs.csv     -> 200 şarkılık kütüphane (sadece okunur)
# - favorites.csv -> kullanıcının favorileri (okunur + yazılır)
# Ayrıca ortak renkler ve mood listesi de burada durur.
# ---------------------------------------------------------------

from pathlib import Path
import pandas as pd

# --- Dosya yolları ---
# __file__ = bu dosyanın yolu, .parent = bulunduğu klasör.
# Böylece program hangi klasörden çalıştırılırsa çalıştırılsın CSV'leri bulur.
BASE_DIR = Path(__file__).parent
SONGS_FILE = BASE_DIR / "songs.csv"
FAVORITES_FILE = BASE_DIR / "favorites.csv"

# --- Ortak ayarlar ---
MOODS = ["Happy", "Calm", "Intense", "Sad"]

# Her mood'un rengi ve emojisi (butonlarda ve grafiklerde kullanılacak)
MOOD_COLORS = {
    "Happy": "#FACC15",    # sarı
    "Calm": "#34D399",     # yeşil
    "Intense": "#F97316",  # turuncu
    "Sad": "#60A5FA",      # mavi
}
MOOD_EMOJI = {"Happy": "😊", "Calm": "😌", "Intense": "🔥", "Sad": "😢"}

# Uygulamanın genel renk paleti (koyu tema)
BG = "#1E1E2E"        # arka plan
CARD = "#2A2A3D"      # kutu / panel rengi
TEXT = "#F5F5F5"      # yazı rengi
MUTED = "#A1A1B5"     # soluk yazı
ACCENT = "#8B5CF6"    # vurgu rengi (mor)

# favorites.csv'nin sütunları songs.csv ile aynı
COLUMNS = ["Song", "Artist", "Genre", "Mood", "Popularity", "Valence", "Energy"]


# Şarkı ve sanatçı adları her zaman METİN olarak okunsun.
# Neden? "505" veya "2055" gibi şarkı adları pandas tarafından sayıya
# çevrilirse favori kontrolünde eşleşme bozulur.
TEXT_COLUMNS = {"Song": str, "Artist": str}


def load_songs():
    """songs.csv dosyasını okuyup DataFrame olarak döndürür."""
    return pd.read_csv(SONGS_FILE, encoding="utf-8", dtype=TEXT_COLUMNS)


def load_favorites():
    """favorites.csv dosyasını okur. Dosya yoksa boş bir tablo döndürür."""
    if not FAVORITES_FILE.exists():
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(FAVORITES_FILE, encoding="utf-8", dtype=TEXT_COLUMNS)


def save_favorites(df):
    """Favori tablosunu favorites.csv dosyasına yazar."""
    df.to_csv(FAVORITES_FILE, index=False, encoding="utf-8")


def is_favorite(song, artist):
    """Şarkı favorilerde varsa True döndürür."""
    fav = load_favorites()
    eslesen = fav[(fav["Song"] == song) & (fav["Artist"] == artist)]
    return len(eslesen) > 0


def add_favorite(song_row):
    """Bir şarkıyı favorilere ekler.
    song_row: songs tablosundan alınmış tek bir satır (Series) veya sözlük.
    Şarkı zaten favorideyse eklemez ve False döndürür, eklerse True döndürür.
    """
    if is_favorite(song_row["Song"], song_row["Artist"]):
        return False
    fav = load_favorites()
    yeni_satir = pd.DataFrame([{col: song_row[col] for col in COLUMNS}])
    # Boş tabloyla birleştirirken pandas uyarı vermesin diye ayrı kontrol
    fav = yeni_satir if fav.empty else pd.concat([fav, yeni_satir], ignore_index=True)
    save_favorites(fav)
    return True


def remove_favorite(song, artist):
    """Şarkıyı favorilerden çıkarır."""
    fav = load_favorites()
    # Silinecek şarkı DIŞINDAKİ satırları tut
    fav = fav[~((fav["Song"] == song) & (fav["Artist"] == artist))]
    save_favorites(fav)

