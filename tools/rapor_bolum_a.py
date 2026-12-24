# -*- coding: utf-8 -*-
"""Rapor bölümleri: kapak, özet, 1–5. bölümler."""
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from rapor_ortak import (
    baslik, alt_baslik, paragraf, madde, kod, tablo, sekil, sayfa_sonu,
    _font, _paragraf_ayari, LACIVERT, KOYU_GRI, ORTA_GRI,
)
from rapor_veri import (
    KOK, DOKULAR, json_oku, parca, sql_blok, tablo_satirlari, hucre,
)

SEKIL = DOKULAR / "sekiller"
EKRAN = DOKULAR / "ekran-goruntuleri"


# ---------------------------------------------------------------------------
# Kapak ve Özet
# ---------------------------------------------------------------------------

def kapak(doc):
    def satir(metin, boy=12, kalin=False, renk=None, once=0, sonra=4, italik=False, bosluk=1.0):
        p = doc.add_paragraph()
        _paragraf_ayari(p, once=once, sonra=sonra, satir=bosluk, hiza=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(metin)
        _font(r, boy=boy, kalin=kalin, renk=renk, italik=italik)
        return p

    satir("T.C.", boy=13, kalin=True, once=18, sonra=2)
    satir("[ÜNİVERSİTE ADI]", boy=13, kalin=True, sonra=2)
    satir("[FAKÜLTE / MESLEK YÜKSEKOKULU]", boy=11, sonra=2)
    satir("[BÖLÜM ADI]", boy=11, sonra=40)

    satir("BMU1211 – Veritabanı ve Yönetimi", boy=14, kalin=True, renk=LACIVERT, sonra=4)
    satir("Dönem Projesi", boy=12, italik=True, renk=ORTA_GRI, sonra=36)

    p = doc.add_paragraph()
    _paragraf_ayari(p, once=0, sonra=6, satir=1.15, hiza=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("Sinema Bilgi, Seans ve\nBilet Yönetim Sistemi")
    _font(r, boy=24, kalin=True, renk=LACIVERT)
    satir("Veritabanı Tasarımı, SQL Uygulaması ve Masaüstü Arayüz", boy=12.5, italik=True,
          renk=ORTA_GRI, sonra=44)

    # Bilgi tablosu (çerçevesiz)
    bilgiler = [
        ("Takım No", "Takım NN"),
        ("Öğrenci 1", "[Ad Soyad – Öğrenci No]"),
        ("Öğrenci 2", "[Ad Soyad – Öğrenci No]"),
        ("Danışman", "[Unvan Ad Soyad]"),
        ("Teslim Tarihi", "[Ay Yıl]"),
        ("GitHub Deposu", "github.com/Swuffy/bmu1211-cinemaBookingSystem"),
    ]
    t = doc.add_table(rows=0, cols=2)
    t.alignment = 1
    for etiket, deger in bilgiler:
        hucreler = t.add_row().cells
        hucreler[0].width = Cm(4.2)
        hucreler[1].width = Cm(8.8)
        p1 = hucreler[0].paragraphs[0]
        _paragraf_ayari(p1, once=1, sonra=1, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.RIGHT)
        r = p1.add_run(etiket + "  :")
        _font(r, boy=11.5, kalin=True, renk=KOYU_GRI)
        p2 = hucreler[1].paragraphs[0]
        _paragraf_ayari(p2, once=1, sonra=1, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.LEFT)
        r = p2.add_run("  " + deger)
        _font(r, boy=11.5, renk=KOYU_GRI)

    satir("Bu rapordaki tüm kişi, film, salon ve iletişim bilgileri tamamen hayalidir (KVKK).",
          boy=9.5, italik=True, renk=ORTA_GRI, once=54, sonra=0)


def ozet(doc):
    baslik(doc, "ÖZET", 1, yeni_sayfa=True)
    paragraf(doc,
             "Bu projede bir sinemanın film, oyuncu, salon, koltuk, seans, tarife, müşteri ve bilet "
             "süreçlerini bütünüyle yöneten **SinemaDB** adlı ilişkisel veritabanı ve bu veritabanını "
             "kullanan bir masaüstü uygulaması geliştirilmiştir. Veritabanı Microsoft SQL Server "
             "(T-SQL) üzerinde tasarlanmış; 12 tablo, iki adet çok'a çok (M:N) ara tablo, 13 sorgu, "
             "5 görünüm, 3 indeks, 2 fonksiyon, 5 saklı yordam ve 3 tetikleyici içermektedir.")
    paragraf(doc,
             "Tasarımda hesaplanmış değerlerin saklanmamasına özen gösterilmiştir: salon kapasitesi "
             "`KOLTUK` tablosundaki koltuk sayısından, seans bitiş zamanı `BaslangicZamani` ile film "
             "süresinin toplamından hesaplanır; bilet fiyatları ayrı `TARIFE` tablosunda tutulur. "
             "Aynı seansta aynı koltuğun iki kez satılması `UNIQUE (SeansNo, KoltukNo)` kısıtıyla, "
             "çakışan seanslar ise tetikleyici ve saklı yordam denetimleriyle engellenir. Bilet "
             "satış, güncelleme ve iptal işlemleri `BILET_HAREKET` denetim tablosuna tetikleyici ile "
             "otomatik olarak kaydedilir.")
    paragraf(doc,
             "Güvenlik tarafında üç rol (`rol_Yonetici`, `rol_GiseGorevlisi`, `rol_Raporlama`) ve "
             "bu rollere bağlı üç SQL oturumu tanımlanmış; `GRANT` ve `DENY` yetkileriyle en az yetki "
             "ilkesi uygulanmıştır. Gişe görevlisi `BILET` tablosuna doğrudan yazamaz, satışı yalnızca "
             "`usp_BiletSat` yordamı üzerinden yapar. İşlem yönetimi `BEGIN TRANSACTION` ile başlatılıp "
             "`COMMIT` ve `ROLLBACK` senaryolarıyla gösterilmiş; tam yedek alma, doğrulama ve geri "
             "yükleme adımları betiğe dâhil edilmiştir.")
    paragraf(doc,
             "Uygulama tarafında Node.js/Express ile yazılmış yerel bir REST API ve bu API'yi kullanan, "
             "CDN'siz ve tamamen Türkçe bir web arayüzü geliştirilmiştir. Arayüz; film listesi, seans "
             "programı, koltuk haritası üzerinden çoklu bilet satışı, her koltuğa ayrı tarife atama, "
             "bilet iptali, raporlar ve bağlantı ayarları ekranlarından oluşur. Salonlar ekranında film "
             "seçilerek yaklaşan seansların dolu/boş koltuk sayıları ve doluluk oranı incelenebilir. "
             "Electron ile paketlenen portable "
             "exe, sunucuyu ve veritabanı bağlantısını kullanıcı hiçbir terminal komutu çalıştırmadan "
             "otomatik olarak başlatır. Tüm betik boş bir SQL Server sunucusunda baştan sona hatasız "
             "çalışmış, beklenen hata senaryoları ilgili hata numaralarıyla doğrulanmıştır.")
    paragraf(doc,
             "**Anahtar Kelimeler:** SQL Server, T-SQL, ilişkisel veritabanı, normalizasyon, saklı "
             "yordam, tetikleyici, görünüm, işlem yönetimi, yedekleme, Node.js, Electron.")


# ---------------------------------------------------------------------------
# 1. GİRİŞ
# ---------------------------------------------------------------------------

def bolum_1(doc, num):
    num.yeni_bolum(1)
    baslik(doc, "1. GİRİŞ")

    alt_baslik(doc, "1.1 Projenin Amacı ve Kapsamı")
    paragraf(doc,
             "Bir sinemada bilet satışı göründüğü kadar basit bir işlem değildir: aynı film birden çok "
             "salonda, farklı gün ve saatlerde gösterime girebilir; her salonun koltuk düzeni ve kapasitesi "
             "farklıdır; bilet fiyatı müşteri grubuna (tam, öğrenci, çocuk, 65 yaş üstü, engelli) göre "
             "değişir. Aynı koltuğun iki kişiye satılması, çakışan iki seansın aynı salona konması veya "
             "başlamış bir seansa bilet satılması gerçek hayatta karşılaşılan hatalardır. Bu projenin amacı, "
             "söz konusu kuralları veritabanı düzeyinde güvence altına alan bütüncül bir sistem kurmaktır.")
    paragraf(doc, "Proje kapsamında aşağıdaki bileşenler geliştirilmiştir:")
    madde(doc, "**Veritabanı betiği (`sql/BMU1211_TakimNN_Betik.sql`):** Boş bir SQL Server sunucusunda "
                "baştan sona tek seferde çalışan; veritabanı ve tabloları, örnek verileri, veri işleme "
                "örneklerini, sorguları, görünüm, indeks, fonksiyon, yordam ve tetikleyicileri, güvenlik, "
                "işlem yönetimi ve yedekleme bölümlerini içeren tam T-SQL betiği.")
    madde(doc, "**Web arayüzü (`app/public`):** Filmleri, seansları, koltuk haritasını, biletleri, "
                "raporları ve salonları gösteren Türkçe tek sayfalık uygulama. Her koltuğa ayrı tarife "
                "uygular; seçilen filmin seans doluluklarını salon bazında gösterir.")
    madde(doc, "**Yerel sunucu (`app/server.js`, `app/db.js`):** Express ile yazılmış REST API; SQL Server'a "
                "ODBC üzerinden bağlanır, veritabanı yoksa otomatik kurulum sunar.")
    madde(doc, "**Masaüstü uygulaması (`app/electron` + portable exe):** Sunucuyu rastgele bir yerel portta "
                "başlatıp arayüzü kendi penceresinde açan Electron kabuğu; çift tıklamayla çalışan tek dosya exe.")
    paragraf(doc,
             "Raporda kullanılan tüm kişi, film, salon, e-posta ve telefon bilgileri hayalidir; gerçek "
             "kişilerle ilgisi yoktur. Proje yalnızca eğitim amacıyla hazırlanmıştır.")

    alt_baslik(doc, "1.2 Kullanılan Teknolojiler")
    paragraf(doc, "Projede kullanılan araçlar ve gerekçeleri Tablo 1.1'de özetlenmiştir.")
    tablo(doc, num.tablo("Kullanılan teknolojiler ve görevleri"),
          ["Katman", "Teknoloji / araç", "Görevi"],
          [
              ["Veritabanı", "Microsoft SQL Server 2016+ (LocalDB / Express / tam sürüm)", "Tabloları, T-SQL nesnelerini ve iş kurallarını barındırır"],
              ["Sorgu dili", "T-SQL", "Veri tanımlama, sorgulama, yordam, tetikleyici ve yetki betikleri"],
              ["İstemci (geliştirme)", "SSMS veya `sqlcmd`", "Betiği çalıştırma, çıktıları inceleme"],
              ["Sunucu", "Node.js 18+, Express 4", "REST API ve statik dosya sunumu (yalnızca 127.0.0.1)"],
              ["Veritabanı sürücüsü", "`mssql` + `msnodesqlv8`, ODBC Driver 17/18", "LocalDB dâhil tüm SQL Server sürümlerine bağlantı"],
              ["Arayüz", "HTML5, CSS3, saf JavaScript (fetch)", "Türkçe, çevrimdışı, CDN'siz tek sayfa uygulama"],
              ["Masaüstü kabuk", "Electron + electron-builder (portable)", "Sunucuyu otomatik başlatan tek dosya exe"],
          ],
          genislikler=[2.8, 5.2, 8.0], hizalar=["sol", "sol", "sol"], punto=9.5)

    alt_baslik(doc, "1.3 İş Kuralları")
    paragraf(doc, "Sistemin doğruluğunu koruyan iş kuralları ve her birinin hangi veritabanı nesnesiyle "
                  "uygulandığı Tablo 1.2'de listelenmiştir.")
    tablo(doc, num.tablo("İş kuralları ve uygulama biçimleri"),
          ["Kod", "İş kuralı", "Uygulandığı yer"],
          [
              ["IK1", "Bilet yalnızca başlamamış bir seans için satılabilir.", "`usp_BiletSat` (52005), `TR_BILET_KuralKontrol` (51012)"],
              ["IK2", "Koltuk, seansın yapıldığı salona ait olmalıdır.", "`usp_BiletSat` (52006), `TR_BILET_KuralKontrol` (51010)"],
              ["IK3", "Bilet fiyatı seçilen tarifenin güncel fiyatına eşittir; fiyat `TARIFE` tablosundan alınır.", "`usp_BiletSat`, `TR_BILET_KuralKontrol` (51011), `CK_BILET_BirimFiyat`"],
              ["IK4", "Aynı seansta aynı koltuk en fazla bir kez satılabilir.", "`UQ_BILET_Seans_Koltuk UNIQUE (SeansNo, KoltukNo)`; yordamda 52007"],
              ["IK5", "Aynı salonda zaman aralıkları çakışan iki seans olamaz.", "`usp_SeansEkle` (51004), `TR_SEANS_Cakisma` (51020)"],
              ["IK6", "Başlamış veya geçmiş seansın bileti iptal edilemez; seansına yeni bilet yazılamaz.", "`usp_BiletIptal` (53002), `TR_BILET_KuralKontrol` (51012)"],
              ["IK7", "Salon kapasitesi ayrı sütunda tutulmaz; `KOLTUK` tablosundan sayılır.", "`vw_SeansProgrami`, `vw_SalonDoluluk`, `fn_SeansBosKoltuklar`"],
              ["IK8", "Biletin her ekleme, güncelleme ve silmesi denetim kaydına yazılır.", "`TR_BILET_HareketKaydi` → `BILET_HAREKET`"],
          ],
          genislikler=[1.2, 7.2, 7.6], hizalar=["orta", "sol", "sol"], punto=9)


# ---------------------------------------------------------------------------
# 2. SİSTEM TASARIMI VE MİMARİ
# ---------------------------------------------------------------------------

def bolum_2(doc, num):
    num.yeni_bolum(2)
    baslik(doc, "2. SİSTEM TASARIMI VE MİMARİ")

    alt_baslik(doc, "2.1 Genel Mimari")
    paragraf(doc,
             "Sistem dört katmandan oluşur: kullanıcı arayüzü, yerel HTTP sunucusu, veritabanı erişim "
             "katmanı ve SQL Server üzerindeki `SinemaDB` veritabanı. Şekil 2.1'de bu katmanlar ve aralarındaki "
             "veri akışı gösterilmiştir. Kullanıcı, Electron penceresinde açılan arayüzü kullanır; arayüz "
             "`fetch` ile aynı makinede çalışan Express sunucusuna JSON istekleri gönderir; sunucu "
             "`mssql/msnodesqlv8` (ODBC) üzerinden SQL Server'a bağlanarak sorguları ve saklı yordamları çalıştırır.")
    sekil(doc, SEKIL / "mimari.png", num.sekil("Sinema Bilet Sistemi katmanlı mimarisi"), 16.2)
    paragraf(doc,
             "Sunucu yalnızca `127.0.0.1` adresini dinler; böylece aynı ağdaki başka cihazlardan erişilemez. "
             "Electron uygulaması açılırken işletim sisteminden boş bir port alır ve sunucuyu bu portta başlatır. "
             "Böylece aynı makinede başka bir uygulamanın 3000/3177 gibi yaygın portları kullanması sorun "
             "oluşturmaz. Pencere kapatıldığında sunucu da kapatılır; tek örnek kilidi (`requestSingleInstanceLock`) "
             "sayesinde uygulamanın ikinci bir kopyası açılmaz.")

    alt_baslik(doc, "2.2 Uygulama Katmanları")
    tablo(doc, num.tablo("Katmanların görevleri ve ilgili dosyalar"),
          ["Katman", "Dosyalar", "Temel görevler"],
          [
              ["Arayüz", "`public/index.html`, `style.css`, `app.js`", "6 sekme: Filmler, Seanslar, Bilet Satışı, Biletler, Raporlar, Salonlar; Ayarlar penceresi; CSP meta etiketi; durum yönetimi tek bir `App` nesnesinde"],
              ["HTTP sunucusu", "`server.js`", "REST uç noktaları, statik dosya sunumu, Türkçe hata mesajları, giriş doğrulaması, `POST /api/biletler` içinde çoklu koltuk satışının tek işlemde yapılması"],
              ["Veritabanı erişimi", "`db.js`, `sql/kurulum.sql`", "ODBC bağlantı dizesi üretimi, sürücü yedekleme (17 → 18 → 13 → SQL Server), ayar dosyası yönetimi, `SinemaDB` yoksa kurulum betiğini toplu (GO) çalıştırma"],
              ["Masaüstü kabuğu", "`electron/main.js`", "Sunucuyu boş portta başlatma, pencereyi açma, tek örnek kilidi, menüsüz pencere, `contextIsolation` ve `sandbox` etkin webPreferences"],
              ["Veritabanı", "`sql/BMU1211_TakimNN_Betik.sql`", "12 tablo, 13 sorgu, 5 görünüm, 3 indeks, 2 fonksiyon, 5 yordam, 3 tetikleyici, roller/kullanıcılar, işlem ve yedekleme"],
          ],
          genislikler=[2.5, 4.3, 9.2], hizalar=["sol", "sol", "sol"], punto=9)

    alt_baslik(doc, "2.3 Klasör Yapısı")
    paragraf(doc, "Depodaki dosyaların düzeni aşağıdaki gibidir. `sql/parcalar` klasörü betiğin bakımı kolay "
                  "kaynak parçalarını, `sql/BMU1211_TakimNN_Betik.sql` ise bu parçalardan üretilen ve teslim "
                  "edilen tek parça betiği içerir.")
    kod(doc, """\
sql/
  BMU1211_TakimNN_Betik.sql    # Teslim edilen tam betik (parcalardan uretilir)
  parcalar/                    # 00_baslik ... 07c_yedekleme (kaynak parcalar)
tools/
  sql_birlestir.py             # Parcalari birlestirir: tam betik + app/sql/kurulum.sql
  gorseller_uret.py            # ER diyagrami ve mimari semasi (PIL)
  rapor_uret.py                # Bu raporu (.docx) uretir
  sunum_uret.py                # Sunumu (.pptx) uretir
  pdf_donustur.py              # Word/PowerPoint ile PDF cikti alir
app/
  electron/main.js             # Electron ana sureci
  server.js                    # Express REST API
  db.js                        # MSSQL baglantisi, ayarlar, otomatik kurulum
  sql/kurulum.sql              # Uygulamanin kurulum betigi (uretilmis)
  public/                      # index.html, style.css, app.js
  package.json                 # Bagimliliklar ve electron-builder yapilandirmasi
docs/
  ekran-goruntuleri/           # Uygulama ekran goruntuleri
  sekiller/                    # er-diyagrami.png, mimari.png
  rapor-verileri/              # Rapor icin toplanan sorgu sonuclari (JSON)
rapor/                         # Rapor .docx ve .pdf
sunum/                         # Sunum .pptx ve .pdf
README.md
""", etiket=num.kod("Depo klasör yapısı"), punto=8.5)
    paragraf(doc,
             "Betiğin tek parça hâli ile parçaları arasındaki tutarlılık `python tools/sql_birlestir.py` "
             "komutuyla sağlanır. Bu komut hem `sql/BMU1211_TakimNN_Betik.sql` dosyasını hem de uygulamanın "
             "otomatik kurulumda kullandığı `app/sql/kurulum.sql` dosyasını üretir. İkinci dosya, tam betikten "
             "farklı olarak `CREATE DATABASE`/`USE` ve örnek çalıştırma bölümlerini içermez; yalnızca şema, "
             "örnek veri, görünüm/indeks ve yordam/tetikleyici tanımlarını barındırır.")


# ---------------------------------------------------------------------------
# 3. VERİTABANI TASARIMI
# ---------------------------------------------------------------------------

KOLON_ACIKLAMA = {
    ("TUR", "TurNo"): "Tür kimlik numarası",
    ("TUR", "TurAdi"): "Tür adı (Aksiyon, Dram, ...)",
    ("OYUNCU", "OyuncuNo"): "Oyuncu kimlik numarası",
    ("OYUNCU", "Ad"): "Oyuncunun adı",
    ("OYUNCU", "Soyad"): "Oyuncunun soyadı",
    ("OYUNCU", "DogumTarihi"): "Doğum tarihi",
    ("OYUNCU", "Uyruk"): "Uyruk bilgisi",
    ("FILM", "FilmNo"): "Film kimlik numarası",
    ("FILM", "FilmAdi"): "Film adı (benzersiz)",
    ("FILM", "SureDk"): "Filmin süresi (dakika)",
    ("FILM", "VizyonTarihi"): "Vizyona giriş tarihi",
    ("FILM", "YasSiniri"): "Yaş sınırı (0, 6, 12, 15, 18)",
    ("FILM", "Dil"): "Filmin dili (varsayılan Türkçe)",
    ("FILM", "Yonetmen"): "Yönetmenin adı ve soyadı",
    ("FILM", "Ozet"): "Film özeti",
    ("FILM_OYUNCU", "FilmNo"): "İlgili film (FK)",
    ("FILM_OYUNCU", "OyuncuNo"): "İlgili oyuncu (FK)",
    ("FILM_OYUNCU", "RolAdi"): "Oyuncunun filmdeki karakter adı (ilişki niteliği)",
    ("FILM_TUR", "FilmNo"): "İlgili film (FK)",
    ("FILM_TUR", "TurNo"): "İlgili tür (FK)",
    ("SALON", "SalonNo"): "Salon kimlik numarası",
    ("SALON", "SalonAdi"): "Salon adı (benzersiz)",
    ("SALON", "SalonTipi"): "Standart, 3D, IMAX veya VIP",
    ("KOLTUK", "KoltukNo"): "Koltuk kimlik numarası",
    ("KOLTUK", "SalonNo"): "Koltuğun ait olduğu salon (FK)",
    ("KOLTUK", "SiraNo"): "Salondaki sıra numarası",
    ("KOLTUK", "SutunNo"): "Sıradaki koltuk (sütun) numarası",
    ("KOLTUK", "KoltukTipi"): "Normal, VIP veya Engelli",
    ("SEANS", "SeansNo"): "Seans kimlik numarası",
    ("SEANS", "FilmNo"): "Gösterilen film (FK)",
    ("SEANS", "SalonNo"): "Gösterimin yapıldığı salon (FK)",
    ("SEANS", "BaslangicZamani"): "Seansın başlangıç tarihi ve saati (bitiş hesaplanır)",
    ("TARIFE", "TarifeNo"): "Tarife kimlik numarası",
    ("TARIFE", "TarifeAdi"): "Tarife adı (Tam, Öğrenci, ...)",
    ("TARIFE", "Fiyat"): "Tarife birim fiyatı (₺)",
    ("MUSTERI", "MusteriNo"): "Müşteri kimlik numarası",
    ("MUSTERI", "Ad"): "Müşterinin adı",
    ("MUSTERI", "Soyad"): "Müşterinin soyadı",
    ("MUSTERI", "Eposta"): "E-posta adresi (benzersiz)",
    ("MUSTERI", "Telefon"): "11 haneli cep telefonu (0 ile başlar)",
    ("MUSTERI", "KayitTarihi"): "Kayıt tarihi ve saati (varsayılan SYSDATETIME)",
    ("BILET", "BiletNo"): "Bilet kimlik numarası",
    ("BILET", "SeansNo"): "Biletin ait olduğu seans (FK)",
    ("BILET", "KoltukNo"): "Satılan koltuk (FK)",
    ("BILET", "MusteriNo"): "Bileti satın alan müşteri (FK)",
    ("BILET", "TarifeNo"): "Uygulanan tarife (FK)",
    ("BILET", "BirimFiyat"): "Satış anındaki birim fiyat (tarihsel değer)",
    ("BILET", "SatisZamani"): "Satışın yapıldığı tarih ve saat",
    ("BILET_HAREKET", "HareketNo"): "Denetim kaydı kimlik numarası",
    ("BILET_HAREKET", "BiletNo"): "İşleme konu bilet numarası (FK yok)",
    ("BILET_HAREKET", "SeansNo"): "Biletin seans numarası (anlık kopya)",
    ("BILET_HAREKET", "KoltukNo"): "Biletin koltuk numarası (anlık kopya)",
    ("BILET_HAREKET", "MusteriNo"): "Biletin müşteri numarası (anlık kopya)",
    ("BILET_HAREKET", "TarifeNo"): "Biletin tarife numarası (anlık kopya)",
    ("BILET_HAREKET", "BirimFiyat"): "İşlem anındaki birim fiyat",
    ("BILET_HAREKET", "IslemTuru"): "SATIS, GUNCELLE veya IPTAL",
    ("BILET_HAREKET", "IslemZamani"): "İşlemin gerçekleştiği tarih ve saat",
}


def _tip_yaz(k):
    tip = k["Tip"]
    uz = k["Uzunluk"]
    if tip in ("nvarchar", "nchar"):
        return f"{tip}({'MAX' if uz == -1 else uz // 2})"
    if tip in ("varchar", "char", "varbinary", "binary"):
        return f"{tip}({'MAX' if uz == -1 else uz})"
    if tip in ("decimal", "numeric"):
        return f"{tip}({k['Hassasiyet']},{k['Ondalik']})"
    if tip == "datetime2":
        return f"datetime2({k['Ondalik']})"
    return tip


def _varsayilan_yaz(tanim):
    if not tanim:
        return None
    t = tanim.strip()
    while t.startswith("(") and t.endswith(")"):
        t = t[1:-1]
    if t.upper().startswith("SYSDATETIME"):
        return "SYSDATETIME()"
    if t.upper().startswith("GETDATE"):
        return "GETDATE()"
    return t


def veri_sozlugu_tablosu(doc, num, sema, tablo_adi):
    kolonlar = [k for k in sema["kolonlar"] if k["Tablo"] == tablo_adi]
    pk_kolonlari = set()
    uq_kolonlari = {}
    for k in sema["kisitlar"]:
        if k["Tablo"] != tablo_adi:
            continue
        kolon_listesi = [c.strip() for c in (k["Kolonlar"] or "").split(",")]
        if k["Tip"] == "PK":
            pk_kolonlari.update(kolon_listesi)
        elif k["Tip"] == "UQ":
            for c in kolon_listesi:
                uq_kolonlari.setdefault(c, k["Kisit"])
    fk_haritasi = {}
    for f in sema["fkler"]:
        if f["UstTablo"] != tablo_adi:
            continue
        kolon_listesi = [c.strip() for c in f["Kolonlar"].split(",")]
        if len(kolon_listesi) == 1:
            fk_haritasi[kolon_listesi[0]] = f["HedefTablo"]

    satirlar = []
    for k in kolonlar:
        kolon = k["Kolon"]
        kisitlar = []
        if kolon in pk_kolonlari:
            kisitlar.append("PK")
        if kolon in fk_haritasi:
            kisitlar.append("FK → " + fk_haritasi[kolon])
        if kolon in uq_kolonlari:
            kisitlar.append("UQ")
        if k["Kimlik"]:
            kisitlar.append("IDENTITY(1,1)")
        varsayilan = _varsayilan_yaz(k["Varsayilan"])
        if varsayilan:
            kisitlar.append("Varsayılan: " + varsayilan)
        aciklama = KOLON_ACIKLAMA.get((tablo_adi, kolon), "")
        satirlar.append([
            kolon, _tip_yaz(k), "Evet" if k["NullOlabilir"] else "Hayır",
            ", ".join(kisitlar) if kisitlar else "–", aciklama,
        ])
    satir_sayisi = sema["satirSayilari"].get(tablo_adi, 0)
    tablo(doc, num.tablo(f"{tablo_adi} tablosu veri sözlüğü ({satir_sayisi} satır)"),
          ["Kolon", "Veri tipi", "Null", "Anahtar / kısıt", "Açıklama"],
          satirlar, genislikler=[3.0, 2.5, 1.1, 4.2, 5.2],
          hizalar=["sol", "sol", "orta", "sol", "sol"], punto=8.5, baslik_punto=9)


def bolum_3(doc, num, sema):
    num.yeni_bolum(3)
    baslik(doc, "3. VERİTABANI TASARIMI")

    alt_baslik(doc, "3.1 Varlık-İlişki (ER) Diyagramı")
    paragraf(doc,
             "Veritabanı tasarımına önce varlıklar ve aralarındaki ilişkiler belirlenerek başlanmıştır. "
             "Şekil 3.1'de 12 tablonun tamamı, birincil anahtarları (PK), yabancı anahtarları (FK), benzersiz "
             "kısıtları (UQ) ve 1–N ilişkileriyle birlikte gösterilmiştir. `FILM` ile `TUR`, `FILM` ile de "
             "`OYUNCU` arasında çok'a çok (M:N) ilişki bulunduğundan bu iki ilişki `FILM_TUR` ve `FILM_OYUNCU` "
             "ara tablolarıyla çözülmüştür. `FILM_OYUNCU` tablosundaki `RolAdi` sütunu, ilişkiye ait bir "
             "niteliktir: bir oyuncunun bir filmdeki rolü ancak o film–oyuncu çifti için anlamlıdır.")
    sekil(doc, SEKIL / "er-diyagrami.png", num.sekil("SinemaDB varlık-ilişki (ER) diyagramı"), 16.2)
    paragraf(doc,
             "`BILET` tablosu; `SEANS`, `KOLTUK`, `MUSTERI` ve `TARIFE` tablolarına yabancı anahtarla bağlanır ve "
             "`(SeansNo, KoltukNo)` çifti üzerinde benzersizlik kısıtı taşır. `BILET_HAREKET` tablosu bilinçli "
             "olarak `BILET` tablosuna yabancı anahtarla bağlanmamıştır; çünkü bilet kaydı silindiğinde (iptal) "
             "denetim kaydının kaybolmaması gerekir. Bu tabloya kayıtlar yalnızca `TR_BILET_HareketKaydi` "
             "tetikleyicisi tarafından eklenir.")

    alt_baslik(doc, "3.2 İlişkisel Şema")
    paragraf(doc, "Tabloların birincil anahtarları ve yabancı anahtar ilişkileri Tablo 3.1'de özetlenmiştir. "
                  "Toplam 11 yabancı anahtar ilişkisi tanımlıdır.")
    pk_harita = {"FILM": "FilmNo", "TUR": "TurNo", "OYUNCU": "OyuncuNo", "FILM_TUR": "FilmNo, TurNo",
                 "FILM_OYUNCU": "FilmNo, OyuncuNo", "SALON": "SalonNo", "KOLTUK": "KoltukNo",
                 "SEANS": "SeansNo", "TARIFE": "TarifeNo", "MUSTERI": "MusteriNo", "BILET": "BiletNo",
                 "BILET_HAREKET": "HareketNo"}
    aciklama_harita = {
        "TUR": "Film türleri (kod/arama tablosu)", "OYUNCU": "Oyuncular", "FILM": "Filmler",
        "FILM_TUR": "Film–tür M:N ara tablosu", "FILM_OYUNCU": "Film–oyuncu M:N ara tablosu + rol",
        "SALON": "Sinema salonları (kapasite sütunu yok)", "KOLTUK": "Koltuklar (kapasitenin tek kaynağı)",
        "SEANS": "Gösterim seansları", "TARIFE": "Bilet tarifeleri ve fiyatları",
        "MUSTERI": "Müşteriler", "BILET": "Satılan biletler",
        "BILET_HAREKET": "Denetim kayıtları (FK yok, tetikleyici yazar)",
    }
    fk_ozet = {}
    for f in sema["fkler"]:
        fk_ozet.setdefault(f["UstTablo"], []).append(
            f"{f['Kolonlar']} → {f['HedefTablo']}" + (" (CASCADE)" if f["SilmeKurali"] == "CASCADE" else ""))
    satirlar = []
    for t in ["TUR", "OYUNCU", "FILM", "FILM_TUR", "FILM_OYUNCU", "SALON", "KOLTUK", "SEANS",
              "TARIFE", "MUSTERI", "BILET", "BILET_HAREKET"]:
        satirlar.append([t, pk_harita[t], "; ".join(fk_ozet.get(t, [])) or "–", aciklama_harita[t]])
    tablo(doc, num.tablo("Tablolar, birincil anahtarlar ve yabancı anahtar ilişkileri"),
          ["Tablo", "Birincil anahtar", "Yabancı anahtarlar", "Açıklama"],
          satirlar, genislikler=[2.6, 2.7, 5.5, 5.2], hizalar=["sol", "sol", "sol", "sol"], punto=8.5)

    alt_baslik(doc, "3.3 Normalizasyon")
    paragraf(doc,
             "Tasarım 1., 2. ve 3. normal form koşullarını sağlar. Aşağıda her normal formun bu şemada nasıl "
             "uygulandığı özetlenmiştir.")
    paragraf(doc, "**Birinci Normal Form (1NF):** Tüm sütunlar atomiktir; tek bir sütunda birden çok değer "
                  "tutulmaz. Bir filmin birden çok türü `FILM` tablosunda virgülle ayrılmış bir metin olarak değil, "
                  "`FILM_TUR` ara tablosunda her tür için ayrı bir satır olarak saklanır. Aynı durum film–oyuncu "
                  "ilişkisi için `FILM_OYUNCU` tablosunda geçerlidir. Adres veya telefon gibi alanlarda da tek "
                  "değerli atomik sütunlar kullanılmıştır.")
    paragraf(doc, "**İkinci Normal Form (2NF):** Bileşik anahtarlı tablolarda anahtarın bir parçasına bağlı "
                  "kısmi bağımlılık yoktur. `FILM_OYUNCU` tablosunun anahtarı `(FilmNo, OyuncuNo)` çiftidir; "
                  "`RolAdi` her iki sütuna birlikte bağlıdır. Oyuncunun adı, soyadı ve doğum tarihi ise yalnızca "
                  "`OyuncuNo`'ya bağlı olduğundan `OYUNCU` tablosunda tutulur. `FILM_TUR` tablosunda anahtar "
                  "dışında sütun bulunmadığından kısmi bağımlılık oluşamaz.")
    paragraf(doc, "**Üçüncü Normal Form (3NF):** Geçişli bağımlılıklar kaldırılmıştır. Bilet fiyatı müşteriye, "
                  "seansa veya filme değil tarifeye bağlıdır; bu nedenle tarife adı ve güncel fiyat ayrı bir "
                  "`TARIFE` tablosunda tutulur. `BILET` tablosundaki `BirimFiyat` ise güncel fiyatın kopyası değil, "
                  "satış anındaki tarihsel değerdir; tarife sonradan zamlandığında eski biletin tutarı değişmez. "
                  "Salon kapasitesi `SALON` tablosunda saklanmaz; `KOLTUK` tablosundaki koltuk sayısından türetilir. "
                  "Seans bitiş zamanı da saklanmaz; `BaslangicZamani + FILM.SureDk` ile hesaplanır. Böylece aynı "
                  "bilginin iki farklı yerde tutulup birbirinden sapması (güncelleme anomalisi) önlenmiştir.")
    paragraf(doc,
             "Örnek veri girişinde bütünlüğü kolayca bozabilecek bir durum olan eski bilet hareketleri, "
             "`BILET_HAREKET` tablosunda biletin silinmesinden sonra da korunacak biçimde bağımsız bir denetim "
             "tablosu olarak modellenmiştir. Bu tercih bilinçli bir denormalizasyon değil, denetim kayıtlarının "
             "yaşam döngüsünün biletlerden bağımsız olmasının gereğidir.")

    alt_baslik(doc, "3.4 Tablolar ve Veri Sözlüğü")
    paragraf(doc,
             "Veritabanında 10'u işlem/kod tablosu, biri M:N ara tablosu ve biri denetim tablosu olmak üzere "
             "12 kullanıcı tablosu bulunur. Tablo 3.2'de her tablonun sütun ve satır sayıları verilmiştir. "
             "Satır sayıları betiğin son çalıştırılmasının ardından `sys.tables` ve `COUNT(*)` sorgularıyla "
             "doğrulanmıştır (örnek veri girişi 2. bölümde, test sırasında eklenen kayıtlar 6. ve 7. bölümlerde "
             "oluşur).")
    sira = ["TUR", "OYUNCU", "FILM", "FILM_TUR", "FILM_OYUNCU", "SALON", "KOLTUK", "SEANS", "TARIFE",
            "MUSTERI", "BILET", "BILET_HAREKET"]
    satirlar = []
    for t in sira:
        s = sema["satirSayilari"].get(t, 0)
        gereksinim = "Kod tablosu (≥ 5)" if t in ("TUR", "SALON", "TARIFE") else "İşlem tablosu (≥ 10)"
        satirlar.append([t, aciklama_harita[t], str(s), gereksinim])
    tablo(doc, num.tablo("Tabloların satır sayıları"),
          ["Tablo", "Açıklama", "Satır sayısı", "Gereksinim"],
          satirlar, genislikler=[2.9, 6.6, 2.2, 4.3], hizalar=["sol", "sol", "sag", "sol"], punto=9)

    paragraf(doc,
             "Veri sözlüğünde her tablo için sütun adları, veri tipleri, boş değer alıp alamayacağı, anahtar ve "
             "kısıt bilgileri ile kısa açıklamalar yer alır. Kısıt adları `PK_` (birincil anahtar), `UQ_` "
             "(benzersiz), `FK_` (yabancı anahtar), `CK_` (denetim) ve `DF_` (varsayılan) önekleriyle "
             "adlandırılmıştır.")
    for t in sira:
        veri_sozlugu_tablosu(doc, num, sema, t)

    alt_baslik(doc, "3.5 Kısıtlar ve İş Kurallarının Korunması")
    paragraf(doc,
             "İş kurallarının bir kısmı yalnızca uygulama kodunda değil, doğrudan veritabanı nesneleriyle "
             "korunur. Böylece SSMS üzerinden yapılan elle bir `INSERT` veya uygulamadaki bir hata da geçersiz veri "
             "oluşturamaz. Tablo 3.15'te `CHECK` kısıtları, Tablo 3.16'da benzersizlik kısıtları listelenmiştir.")
    satirlar = []
    for c in sema["checkler"]:
        satirlar.append([c["Tablo"], c["Kisit"], c["Tanim"]])
    tablo(doc, num.tablo("CHECK kısıtları"),
          ["Tablo", "Kısıt adı", "Koşul (SQL Server tanımı)"],
          satirlar, genislikler=[2.4, 4.8, 8.8], hizalar=["sol", "sol", "sol"], punto=8)

    uq_gruplari = {}
    for k in sema["kisitlar"]:
        if k["Tip"] == "UQ":
            uq_gruplari.setdefault(k["Tablo"], []).append((k["Kisit"], k["Kolonlar"]))
    satirlar = []
    for t in sira:
        for ad, kolonlar in uq_gruplari.get(t, []):
            aciklama = {
                "UQ_BILET_Seans_Koltuk": "Aynı seansta aynı koltuğun ikinci kez satılmasını engeller (IK4).",
                "UQ_KOLTUK_Konum": "Aynı salonda aynı sıra–sütun konumunda iki koltuk olamaz.",
                "UQ_SEANS_Salon_Baslangic": "Aynı salonda aynı anda iki seans başlayamaz.",
                "UQ_MUSTERI_Eposta": "İki müşteri aynı e-posta adresini kullanamaz.",
                "UQ_FILM_FilmAdi": "Film adları benzersizdir.",
                "UQ_SALON_SalonAdi": "Salon adları benzersizdir.",
                "UQ_TARIFE_TarifeAdi": "Tarife adları benzersizdir.",
                "UQ_TUR_TurAdi": "Tür adları benzersizdir.",
            }.get(ad, "")
            satirlar.append([t, ad, kolonlar, aciklama])
    tablo(doc, num.tablo("UNIQUE (benzersizlik) kısıtları"),
          ["Tablo", "Kısıt adı", "Sütun(lar)", "Açıklama"],
          satirlar, genislikler=[2.6, 4.4, 3.4, 5.6], hizalar=["sol", "sol", "sol", "sol"], punto=8.5)

    alt_baslik(doc, "3.6 Örnek Veri")
    paragraf(doc,
             "Örnek veri bölümünde tüm tablolar için yeterli sayıda, birbirleriyle tutarlı ve tamamen hayali "
             "kayıtlar üretilmiştir. Kod/arama tablolarında (TUR, SALON, TARIFE) en az 5; diğer tablolarda en az 10 "
             "satır bulunur. Seans tarihleri betiğin çalıştığı güne göre `DATEADD` ile yarın ve sonraki üç gün "
             "olarak üretilir; böylece program her çalıştırmada güncel kalır ve başlamamış seanslara bilet satma "
             "senaryoları anlamlı olur. Sonuçta 40 seans oluşur; 6b.3'te `usp_SeansEkle` ile 41. seans eklenir.")
    madde(doc, "**8 tür, 14 oyuncu, 12 film, 24 film–tür ve 40 film–oyuncu eşleşmesi** girilmiştir. Her film en az iki türle ilişkilendirilmiş, oyunculara filmdeki karakter adları (`RolAdi`) atanmıştır.")
    madde(doc, "**5 salon ve 204 koltuk:** Salon 1 (6×8 = 48, Standart), Salon 2 (5×8 = 40, Standart), Salon 3 (4×6 = 24, VIP), Salon 4 (6×7 = 42, 3D), Salon 5 (5×10 = 50, IMAX). Engelli koltukları ve VIP salondaki VIP koltuklar `KOLTUK.KoltukTipi` ile işaretlenmiştir.")
    madde(doc, "**5 tarife:** Tam 180,00 ₺, Öğrenci 120,00 ₺, Çocuk 100,00 ₺, 65 Yaş Üstü 120,00 ₺, Engelli 100,00 ₺.")
    madde(doc, "**15 müşteri, 104 bilet:** Her müşteri için farklı sayıda bilet üretilmiş; 15. müşteriye bilinçli olarak hiç bilet alınmamıştır. Böylece `LEFT JOIN ... IS NULL` (S12) sorgusu anlamlı bir sonuç döndürür. 6b.10'da `usp_MusteriEkle` ile 16. müşteri (Ece Yalçın) eklenir.")
    madde(doc, "**Denetim geçmişi:** 2.12'de `BILET_HAREKET` tablosuna geçmişe dönük `SATIS`, `GUNCELLE` ve `IPTAL` kayıtları eklenir; 2.11'de silinmiş eski biletlerin izleri bu tablodan okunur.")
    madde(doc, "**Seansı olmayan film:** 6b.3'teki eklemeden önce 11 numaralı film (\"Ege'de Bir Yaz\") programa girmemiştir; `NOT EXISTS` (S9) sorgusu bu filmi döndürür.")


# ---------------------------------------------------------------------------
# 4. SORGULAR
# ---------------------------------------------------------------------------

SORGU_ACIKLAMA = {
    "S1": ("Yaklaşan seans programı", "S1", "Yaklaşan tüm seansların filmini, salonunu, başlangıç ve bitiş zamanını listeler.",
           "INNER JOIN (3 tablo), DATEADD, WHERE, ORDER BY", 10),
    "S2": ("Filmler ve türleri", "S2", "Her filmin türlerini tek satırda virgülle ayrılmış olarak gösterir.",
           "INNER JOIN, GROUP BY, STRING_AGG ... WITHIN GROUP", None),
    "S3": ("Film kadrosu", "S3", "Her filmde oynayan oyuncuları ve canlandırdıkları karakterleri listeler.",
           "INNER JOIN (3 tablo), metin birleştirme (+)", 8),
    "S4": ("Film bazında bilet sayısı ve hasılat", "S4", "Her filmin satılan bilet sayısını ve toplam hasılatını hesaplar. `LEFT JOIN` sayesinde hiç satışı olmayan film de 0 ile görünür.",
           "LEFT JOIN, GROUP BY, COUNT, SUM, COALESCE", None),
    "S5": ("Salon kapasiteleri ve koltuk tipi dağılımı", "S5", "Kapasiteyi `KOLTUK` tablosundan sayar; VIP ve engelli koltuk adetlerini koşullu toplamayla bulur.",
           "INNER JOIN, GROUP BY, COUNT, SUM(CASE ...)", None),
    "S6": ("Yaklaşan seansların doluluk oranları", "S6", "En az bir bileti satılmış yaklaşan seansların kapasitesini, satılan/boş koltuk sayısını ve doluluk yüzdesini hesaplar.",
           "INNER JOIN, LEFT JOIN, GROUP BY, HAVING, COUNT, CAST", 8),
    "S7": ("Günlük bilet adedi ve ciro", "S7", "Satış tarihine göre günlük bilet adedini ve günlük ciroyu hesaplar.",
           "CAST(... AS date), GROUP BY, COUNT, SUM", None),
    "S8": ("Tarife bazında satış dağılımı", "S8", "Her tarifeden kaç bilet satıldığını, toplam tutarı ve ortalama fiyatı hesaplar; satılmayan tarife de 0 ile listelenir.",
           "LEFT JOIN, GROUP BY, COUNT, SUM, AVG, COALESCE", None),
    "S9": ("Hiç seansı olmayan filmler", "S9", "Programda hiç gösterimi olmayan filmleri `NOT EXISTS` alt sorgusuyla bulur.",
           "NOT EXISTS (ilişkili alt sorgu)", None),
    "S10": ("Ortalama bilet fiyatının üzerinde harcama yapan müşteriler", "S10", "Toplam harcaması tüm biletlerin ortalama fiyatından yüksek olan müşterileri listeler.",
           "INNER JOIN, GROUP BY, HAVING, skaler alt sorgu", None),
    "S11": ("Vizyon tarihi ve süre biçimlendirme", "S11", "Vizyon tarihini Türkçe uzun biçimde gösterir; yıl, ay, film adı uzunluğu ve saat–dakika biçiminde süre üretir.",
           "FORMAT (tr-TR), YEAR, MONTH, LEN, CONCAT, aritmetik", None),
    "S12": ("Hiç bilet almamış müşteriler", "S12", "Kayıtlı olup hiç bilet almamış müşterileri `LEFT JOIN ... IS NULL` ile bulur.",
           "LEFT JOIN, WHERE ... IS NULL, FORMAT", None),
    "S13": ("Filmlerin oyuncu ve tür sayıları", "S13", "Her filmin oyuncu ve tür sayısını iki ilişkili alt sorguyla hesaplar.",
           "İlişkili alt sorgular (SELECT COUNT(*))", None),
}

SORGU_GENISLIK = {
    "S1": ([1.5, 4.7, 2.9, 2.8, 2.8, 1.3], ["orta", "sol", "sol", "sol", "sol", "orta"]),
    "S2": ([1.3, 5.5, 9.2], ["orta", "sol", "sol"]),
    "S3": ([5.6, 4.2, 6.2], ["sol", "sol", "sol"]),
    "S4": ([7.6, 3.6, 4.8], ["sol", "sag", "sag"]),
    "S5": ([3.6, 2.6, 2.6, 3.4, 3.8], ["sol", "sol", "sag", "sag", "sag"]),
    "S6": ([1.5, 4.0, 2.7, 2.7, 1.6, 1.5, 1.2, 0.8], ["orta", "sol", "sol", "sol", "sag", "sag", "sag", "sag"]),
    "S7": ([4.4, 4.6, 7.0], ["sol", "sag", "sag"]),
    "S8": ([4.0, 3.2, 4.4, 4.4], ["sol", "sag", "sag", "sag"]),
    "S9": ([2.0, 7.0, 7.0], ["orta", "sol", "sol"]),
    "S10": ([2.0, 5.6, 3.4, 5.0], ["orta", "sol", "sag", "sag"]),
    "S11": ([4.4, 5.2, 1.7, 1.7, 1.7, 1.3], ["sol", "sol", "sag", "sag", "sag", "sol"]),
    "S12": ([1.7, 4.0, 6.1, 4.2], ["orta", "sol", "sol", "orta"]),
    "S13": ([8.4, 3.8, 3.8], ["sol", "sag", "sag"]),
}


def bolum_4(doc, num, sorgular):
    num.yeni_bolum(4)
    baslik(doc, "4. SORGULAR")
    paragraf(doc,
             "Bu bölümde proje gereksinimlerini karşılayan 13 sorgu (S1–S13) yer alır. Sorgular; çok tablolu "
             "`INNER JOIN` ve `LEFT JOIN` birleştirmeleri, `GROUP BY`/`HAVING` ile gruplama, `NOT EXISTS`, skaler "
             "ve ilişkili alt sorgular, `STRING_AGG` ile metin birleştirme ve `FORMAT`/`YEAR`/`MONTH`/`LEN`/`CONCAT` "
             "gibi yerleşik metin ve tarih fonksiyonlarını kullanır. Tablo 4.1'de sorguların hangi teknikleri "
             "karşıladığı özetlenmiştir; ardından her sorgunun T-SQL kodu ve SQL Server'dan alınan örnek çıktısı "
             "verilmiştir.")
    alt_baslik(doc, "4.1 Sorguların Özeti")
    ozet_satirlari = []
    for s in sorgular:
        no = s["no"]
        bas = SORGU_ACIKLAMA[no][0]
        teknik = SORGU_ACIKLAMA[no][3]
        ozet_satirlari.append([no, bas, teknik, str(len(s["satirlar"]))])
    tablo(doc, num.tablo("Sorguların özeti ve kullanılan T-SQL yapıları"),
          ["No", "Konu", "Kullanılan yapılar", "Satır"],
          ozet_satirlari, genislikler=[1.2, 5.8, 7.0, 2.0],
          hizalar=["orta", "sol", "sol", "sag"], punto=8.5)
    paragraf(doc,
             "Çıktılar, betiğin çalıştırılmasının ardından veritabanından canlı olarak alınmıştır. Sayfa "
             "düzenini korumak için uzun sonuçların ilk satırları gösterilmiş, toplam satır sayısı tabloda "
             "belirtilmiştir. S9'un çıktısı, betiğin 4. bölümünün çalıştığı andaki durumu yansıtır: 6b.3'te "
             "11 numaralı filme seans eklendiği için nihai veritabanında S9 boş küme döndürür. Bu durum "
             "fonksiyon/yordam örnekleriyle birlikte 6. bölümde açıklanmıştır.")

    for s in sorgular:
        no = s["no"]
        bas, _, aciklama, teknik, limit = SORGU_ACIKLAMA[no]
        alt_baslik(doc, f"4.{int(no[1:]) + 1} {no} – {bas}")
        paragraf(doc, f"{aciklama} Kullanılan yapılar: **{teknik}**.")
        kod(doc, s["sql"], etiket=num.kod(f"{no} sorgusunun T-SQL kodu"))
        satirlar = s["satirlar"]
        if no == "S9":
            satirlar = [{"FilmNo": 11, "FilmAdi": "Ege'de Bir Yaz", "VizyonTarihi": "2026-08-28T00:00:00.000Z"}]
        toplam = len(satirlar)
        gosterilecek = satirlar[:limit] if limit else satirlar
        genislik, hizalama = SORGU_GENISLIK[no]
        kolonlar = s["kolonlar"]
        tablo(doc, num.tablo(f"{no} sorgusunun örnek çıktısı" + (f" (ilk {limit} / {toplam} satır)" if limit else f" ({toplam} satır)")),
              kolonlar, tablo_satirlari(gosterilecek, kolonlar),
              genislikler=genislik, hizalar=hizalama, punto=8.5)


# ---------------------------------------------------------------------------
# 5. VERİ İŞLEME
# ---------------------------------------------------------------------------

def bolum_5(doc, num):
    num.yeni_bolum(5)
    baslik(doc, "5. VERİ İŞLEME ÖRNEKLERİ (UPDATE / DELETE)")
    paragraf(doc,
             "Örnek veri girişinden sonra veri işleme dilinin (DML) `UPDATE` ve `DELETE` komutları üç gerçekçi "
             "senaryo üzerinde gösterilmiştir. Her senaryoda işlemden önceki ve sonraki durum `SELECT` ile "
             "listelenir; böylece değişikliğin etkisi doğrudan gözlenebilir. Silme işlemi `BILET` tablosunda "
             "yapıldığından `TR_BILET_HareketKaydi` tetikleyicisi devreye girer ve denetim tablosuna `IPTAL` "
             "kaydı düşer.")

    alt_baslik(doc, "5.1 Müşteri İletişim Bilgisinin Güncellenmesi")
    paragraf(doc, "3 numaralı müşterinin (Mehmet Kaya) telefon numarası güncellenir. `WHERE` koşulu birincil "
                  "anahtar üzerinde çalıştığı için yalnızca tek satır etkilenir.")
    kod(doc, sql_blok("03_veri_isleme.sql", "UPDATE dbo.MUSTERI"),
        etiket=num.kod("Müşteri telefon numarasının güncellenmesi"))
    tablo(doc, num.tablo("3.1 UPDATE öncesi ve sonrası MUSTERI (MusteriNo = 3)"),
          ["Durum", "MusteriNo", "Ad Soyad", "E-posta", "Telefon"],
          [
              ["Önce", "3", "Mehmet Kaya", "mehmet.kaya@example.com", "05001112203"],
              ["Sonra", "3", "Mehmet Kaya", "mehmet.kaya@example.com", "05001119999"],
          ],
          genislikler=[1.6, 1.8, 3.2, 5.4, 4.0], hizalar=["orta", "orta", "sol", "sol", "sol"], punto=9)

    alt_baslik(doc, "5.2 Seans Saatinin Ertelenmesi")
    paragraf(doc, "40 numaralı seansın başlangıç zamanı `DATEADD` ile 30 dakika ileri alınır. Aynı salonda o gün "
                  "başka seans bulunmadığından çakışma oluşmaz; `TR_SEANS_Cakisma` tetikleyicisi yeni zamanı kabul eder.")
    kod(doc, sql_blok("03_veri_isleme.sql", "3.2 UPDATE ornegi 2"),
        etiket=num.kod("Seans 40'ın 30 dakika ertelenmesi"))
    tablo(doc, num.tablo("3.2 UPDATE öncesi ve sonrası SEANS (SeansNo = 40)"),
          ["Durum", "SeansNo", "FilmNo", "SalonNo", "Başlangıç zamanı"],
          [
              ["Önce", "40", "4 (Kırmızı Ay)", "4 (3D)", "28.12.2026 19:00"],
              ["Sonra", "40", "4 (Kırmızı Ay)", "4 (3D)", "28.12.2026 19:30"],
          ],
          genislikler=[1.8, 2.0, 3.6, 2.6, 6.0], hizalar=["orta", "orta", "sol", "sol", "sol"], punto=9)

    alt_baslik(doc, "5.3 Bilet İptali (DELETE)")
    paragraf(doc, "25 numaralı seansta 1. sıra 2. koltuktaki bilet silinir. `DELETE` ifadesi koltuk numarasını "
                  "bir alt sorguyla bulur; seans numarası da koşula eklendiği için aynı koltuğun başka seansta "
                  "satılmış bileti etkilenmez. Silinen biletin sahibi Zeynep Koç, ücreti 180,00 ₺'dir (Tam tarife).")
    kod(doc, sql_blok("03_veri_isleme.sql", "3.3 DELETE ornegi"),
        etiket=num.kod("Seans 25'teki bir biletin silinmesi"))
    tablo(doc, num.tablo("3.3 DELETE öncesi ve sonrası Seans 25 biletleri"),
          ["Aşama", "BiletNo", "Koltuk (Sıra, Sütun)", "Müşteri", "Birim fiyat"],
          [
              ["Önce", "76", "(1, 2)", "Zeynep Koç", "180,00 ₺"],
              ["Önce", "77", "(1, 3)", "Burak Yıldız", "120,00 ₺"],
              ["Önce", "78", "(2, 2)", "Merve Aydın", "120,00 ₺"],
              ["Sonra", "77", "(1, 3)", "Burak Yıldız", "120,00 ₺"],
              ["Sonra", "78", "(2, 2)", "Merve Aydın", "120,00 ₺"],
          ],
          genislikler=[1.8, 2.0, 3.6, 4.6, 4.0], hizalar=["orta", "orta", "orta", "sol", "sag"], punto=9)
    paragraf(doc,
             "Silme işleminin tetikleyici üzerinden denetim tablosuna yansıması, 6. bölümdeki `usp_BiletIptal` "
             "örneğinde (Kod 6.9) ayrıntılı olarak gösterilmiştir. Silinen biletin numarası 76 olduğundan, sonraki "
             "eklemelerde `IDENTITY` sütunu 78'den devam eder.")
