# veri_hazirla.py
# ---------------------------------------------------------------
# Bu script, Kaggle'daki büyük "Spotify Tracks Dataset" dosyasından
# (dataset.csv, ~114.000 satır) uygulamamızın kullanacağı küçük
# songs.csv dosyasını (200 şarkı) üretir.
#
# Kaynak: Spotify Tracks Dataset - maharshipandya (Kaggle / Hugging Face)
# Bu script yalnızca BİR KEZ çalıştırılır. Ana uygulama (main.py)
# doğrudan songs.csv dosyasını okur.
# ---------------------------------------------------------------

from pathlib import Path   # Dosya yollarını işletim sisteminden bağımsız yazmak için
import pandas as pd        # Tablo (DataFrame) işlemleri için

# --- 1) Dosya yolları ---
# __file__ = bu script'in kendi yolu. .parent = bulunduğu klasör.
# Böylece script hangi klasörden çalıştırılırsa çalıştırılsın dosyaları bulur.
KLASOR = Path(__file__).parent
GIRIS_DOSYASI = KLASOR / "dataset.csv"
CIKIS_DOSYASI = KLASOR / "songs.csv"

# --- 2) Ayarlar ---
ULUSLARARASI_SAYI = 45   # Her mood için uluslararası şarkı sayısı
TURKCE_SAYI = 5          # Her mood için Türkçe şarkı sayısı
SANATCI_LIMITI = 3       # Bir sanatçıdan en fazla kaç şarkı alınsın (çeşitlilik için)
VALENCE_SINIRI = 0.5     # Bu değer ve üstü = pozitif duygu
ENERGY_SINIRI = 0.6      # Bu değer ve üstü = yüksek enerji


def mood_bul(valence, energy):
    """Valence (pozitiflik) ve energy (enerji) değerine göre mood döndürür.

              energy < 0.6     energy >= 0.6
    valence >= 0.5   Calm            Happy
    valence <  0.5   Sad             Intense
    """
    if valence >= VALENCE_SINIRI and energy >= ENERGY_SINIRI:
        return "Happy"
    elif valence >= VALENCE_SINIRI:
        return "Calm"
    elif energy >= ENERGY_SINIRI:
        return "Intense"
    else:
        return "Sad"


# --- 3) Veriyi oku ---
df = pd.read_csv(GIRIS_DOSYASI, encoding="utf-8")
print("Okunan satır sayısı:", len(df))

# --- 4) Temizlik ---
# Şarkı adı veya sanatçısı boş olan satırları sil
df = df.dropna(subset=["track_name", "artists"])

# Türkçe şarkıları işaretle (True / False)
df["Turkish"] = df["track_genre"] == "turkish"

# Aynı şarkı farklı türlerde tekrar ediyor.
# Önce popülerliğe göre (eşitse Türkçe olan önce) sırala,
# sonra aynı ad + sanatçı ikilisinden sadece İLKİNİ tut.
df = df.sort_values(["popularity", "Turkish"], ascending=False)
df = df.drop_duplicates(subset=["track_name", "artists"], keep="first")
print("Tekrarlar silindikten sonra:", len(df))

# Her sanatçıdan en fazla SANATCI_LIMITI şarkı al (liste hâlâ popülerliğe göre sıralı)
df = df.groupby("artists").head(SANATCI_LIMITI)

# --- 5) Mood sütununu hesapla ---
# apply + lambda: her satır için mood_bul fonksiyonunu çalıştırır
df["Mood"] = df.apply(lambda satir: mood_bul(satir["valence"], satir["energy"]), axis=1)

# --- 6) Her mood için şarkıları seç ---
secilenler = []   # Seçilen küçük tabloları bu listede toplayacağız
for mood in ["Happy", "Calm", "Intense", "Sad"]:
    bu_mood = df[df["Mood"] == mood]
    # Liste popülerliğe göre sıralı olduğu için head() en popülerleri verir
    uluslararasi = bu_mood[bu_mood["Turkish"] == False].head(ULUSLARARASI_SAYI)
    turkce = bu_mood[bu_mood["Turkish"] == True].head(TURKCE_SAYI)
    secilenler.append(uluslararasi)
    secilenler.append(turkce)

# Küçük tabloları alt alta birleştir
sonuc = pd.concat(secilenler)

# --- 7) Uygulamaya uygun hâle getir ---
sonuc = pd.DataFrame({
    "Song": sonuc["track_name"],
    # "Bizarrap;Quevedo" -> "Bizarrap, Quevedo"
    "Artist": sonuc["artists"].str.replace(";", ", "),
    # "indie-pop" -> "Indie Pop". Birkaç özel adı da elle düzeltiyoruz.
    "Genre": sonuc["track_genre"].str.replace("-", " ").str.title()
                  .replace({"R N B": "R&B", "K Pop": "K-Pop", "Edm": "EDM"}),
    "Mood": sonuc["Mood"],
    "Popularity": sonuc["popularity"],
    "Valence": sonuc["valence"].round(3),
    "Energy": sonuc["energy"].round(3),
})

# --- 8) Kaydet ---
# index=False: pandas'ın satır numaralarını dosyaya yazma
sonuc.to_csv(CIKIS_DOSYASI, index=False, encoding="utf-8")

# --- 9) Kontrol çıktısı ---
print("Kaydedilen şarkı sayısı:", len(sonuc))
print(sonuc["Mood"].value_counts())
print("Dosya:", CIKIS_DOSYASI)
