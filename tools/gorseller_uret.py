# -*- coding: utf-8 -*-
"""Rapor ve README icin sekil gorsellerini (ER diyagrami, mimari) uretir.

Kullanim: python tools/gorseller_uret.py
Cikti  : docs/sekiller/er-diyagrami.png, docs/sekiller/mimari.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "docs" / "sekiller"
CIKTI.mkdir(parents=True, exist_ok=True)

FONT_DIZIN = Path(r"C:\Windows\Fonts")
SEGOE = FONT_DIZIN / "segoeui.ttf"
SEGOE_B = FONT_DIZIN / "segoeuib.ttf"
SEGOE_SB = FONT_DIZIN / "seguisb.ttf"
SEGOE_I = FONT_DIZIN / "segoeuii.ttf"
CONSOLAS = FONT_DIZIN / "consola.ttf"

# ---------------------------------------------------------------------------
# Ortak yardimcilar
# ---------------------------------------------------------------------------

def font(yol, boy):
    return ImageFont.truetype(str(yol), boy)


def metin_kutu(draw, xy, metin, fnt, renk, cap="la"):
    draw.text(xy, metin, font=fnt, fill=renk, anchor=cap)


def yuvarlak_kutu(draw, kutu, dolgu, cizgi, yaricap=16, kalinlik=2):
    draw.rounded_rectangle(kutu, radius=yaricap, fill=dolgu, outline=cizgi, width=kalinlik)


# ---------------------------------------------------------------------------
# 1) ER Diyagrami (Crow's Foot)
# ---------------------------------------------------------------------------

RENK = {
    "zemin": "#f7f5ef",
    "baslik": "#14243d",
    "baslik_metin": "#ffffff",
    "govde": "#ffffff",
    "govde_cizgi": "#c9d2df",
    "satir": "#1e293b",
    "tip": "#64748b",
    "ayrac": "#e2e8f0",
    "cizgi": "#334155",
    "denetim": "#b45309",
    "pk": ("#fef3c7", "#b45309", "#92400e"),
    "fk": ("#dbeafe", "#2563eb", "#1d4ed8"),
    "uq": ("#ede9fe", "#7c3aed", "#6d28d9"),
}

TABLOLAR = {
    "TUR": {
        "x": 70, "y": 80, "w": 300,
        "not": "Film türleri",
        "satirlar": [("TurNo", "smallint", ["PK"]), ("TurAdi", "nvarchar(30)", ["UQ"])],
    },
    "OYUNCU": {
        "x": 70, "y": 350, "w": 320,
        "not": "Oyuncular",
        "satirlar": [
            ("OyuncuNo", "int", ["PK"]), ("Ad", "nvarchar(40)", []),
            ("Soyad", "nvarchar(40)", []), ("DogumTarihi", "date", []),
            ("Uyruk", "nvarchar(30)", []),
        ],
    },
    "FILM": {
        "x": 1080, "y": 90, "w": 400,
        "not": "Filmler",
        "satirlar": [
            ("FilmNo", "int", ["PK"]), ("FilmAdi", "nvarchar(120)", ["UQ"]),
            ("SureDk", "smallint", []), ("VizyonTarihi", "date", []),
            ("YasSiniri", "tinyint", []), ("Dil", "nvarchar(20)", []),
            ("Yonetmen", "nvarchar(80)", []), ("Ozet", "nvarchar(500)", []),
        ],
    },
    "FILM_TUR": {
        "x": 520, "y": 110, "w": 320,
        "not": "M:N ara tablo",
        "satirlar": [("FilmNo", "int", ["PK", "FK"]), ("TurNo", "smallint", ["PK", "FK"])],
    },
    "FILM_OYUNCU": {
        "x": 520, "y": 320, "w": 360,
        "not": "M:N ara tablo + rol",
        "satirlar": [
            ("FilmNo", "int", ["PK", "FK"]), ("OyuncuNo", "int", ["PK", "FK"]),
            ("RolAdi", "nvarchar(60)", []),
        ],
    },
    "SEANS": {
        "x": 1740, "y": 110, "w": 400,
        "not": "Seanslar",
        "satirlar": [
            ("SeansNo", "int", ["PK"]), ("FilmNo", "int", ["FK"]),
            ("SalonNo", "smallint", ["FK"]), ("BaslangicZamani", "datetime2(0)", []),
        ],
    },
    "SALON": {
        "x": 1740, "y": 450, "w": 380,
        "not": "Sinema salonları",
        "satirlar": [
            ("SalonNo", "smallint", ["PK"]), ("SalonAdi", "nvarchar(40)", ["UQ"]),
            ("SalonTipi", "nvarchar(20)", []),
        ],
    },
    "KOLTUK": {
        "x": 2260, "y": 450, "w": 380,
        "not": "Koltuklar (kapasite kaynağı)",
        "satirlar": [
            ("KoltukNo", "int", ["PK"]), ("SalonNo", "smallint", ["FK"]),
            ("SiraNo", "tinyint", []), ("SutunNo", "tinyint", []),
            ("KoltukTipi", "nvarchar(10)", []),
        ],
    },
    "TARIFE": {
        "x": 70, "y": 760, "w": 320,
        "not": "Bilet tarifeleri",
        "satirlar": [
            ("TarifeNo", "smallint", ["PK"]), ("TarifeAdi", "nvarchar(30)", ["UQ"]),
            ("Fiyat", "decimal(10,2)", []),
        ],
    },
    "MUSTERI": {
        "x": 70, "y": 1010, "w": 400,
        "not": "Müşteriler",
        "satirlar": [
            ("MusteriNo", "int", ["PK"]), ("Ad", "nvarchar(40)", []),
            ("Soyad", "nvarchar(40)", []), ("Eposta", "nvarchar(120)", ["UQ"]),
            ("Telefon", "char(11)", []), ("KayitTarihi", "datetime2(0)", []),
        ],
    },
    "BILET": {
        "x": 1080, "y": 800, "w": 430,
        "not": "Satılan biletler",
        "satirlar": [
            ("BiletNo", "int", ["PK"]), ("SeansNo", "int", ["FK", "UQ"]),
            ("KoltukNo", "int", ["FK", "UQ"]), ("MusteriNo", "int", ["FK"]),
            ("TarifeNo", "smallint", ["FK"]), ("BirimFiyat", "decimal(10,2)", []),
            ("SatisZamani", "datetime2(0)", []),
        ],
    },
    "BILET_HAREKET": {
        "x": 1950, "y": 980, "w": 480,
        "not": "Denetim (audit) kayıtları",
        "satirlar": [
            ("HareketNo", "int", ["PK"]), ("BiletNo", "int", []),
            ("SeansNo", "int", []), ("KoltukNo", "int", []),
            ("MusteriNo", "int", []), ("TarifeNo", "smallint", []),
            ("BirimFiyat", "decimal(10,2)", []), ("IslemTuru", "nvarchar(10)", []),
            ("IslemZamani", "datetime2(0)", []),
        ],
    },
}

BASLIK_BOY = 46
SATIR_BOY = 30
ALT_BOSLUK = 14


def kutu_hesapla(tablo):
    t = TABLOLAR[tablo]
    t["h"] = BASLIK_BOY + len(t["satirlar"]) * SATIR_BOY + ALT_BOSLUK
    return t


for ad in TABLOLAR:
    kutu_hesapla(ad)


def nokta(tablo, kenar, deger):
    t = TABLOLAR[tablo]
    x, y, w, h = t["x"], t["y"], t["w"], t["h"]
    if kenar == "sol":
        return (x, deger)
    if kenar == "sag":
        return (x + w, deger)
    if kenar == "ust":
        return (deger, y)
    if kenar == "alt":
        return (deger, y + h)
    raise ValueError(kenar)


F_SEKIL_BASLIK = font(SEGOE_B, 34)
F_SEKIL_ALT = font(SEGOE, 19)
F_TABLO_AD = font(SEGOE_B, 23)
F_TABLO_NOT = font(SEGOE_I, 14)
F_KOLON = font(SEGOE_SB, 17)
F_TIP = font(CONSOLAS, 15)
F_ROZET = font(SEGOE_B, 11)
F_ETIKET = font(SEGOE_B, 17)
F_ETIKET_KUCUK = font(SEGOE, 14)
F_EFSANE = font(SEGOE, 15)


def er_ciz():
    W, H = 2720, 1450
    img = Image.new("RGB", (W, H), RENK["zemin"])
    d = ImageDraw.Draw(img)

    # Baslik
    metin_kutu(d, (70, 34), "SinemaDB — Varlık-İlişki (ER) Diyagramı", F_SEKIL_BASLIK, RENK["baslik"])
    metin_kutu(d, (W - 70, 48), "Kalın alanlar PK · Mavi FK · Mor UQ · 1 — N bire-çok ilişki", F_SEKIL_ALT, "#475569", "ra")

    # Once çizgiler
    iliskiler = [
        # (parent, parent_kenar, parent_konum, child, child_kenar, child_konum, ara_noktalar, etiket)
        ("TUR", "sag", 150, "FILM_TUR", "sol", 150, [], "türü"),
        ("OYUNCU", "sag", 420, "FILM_OYUNCU", "sol", 420, [], "oynar"),
        ("FILM", "sol", 170, "FILM_TUR", "sag", 170, [], "türü"),
        ("FILM", "sol", 380, "FILM_OYUNCU", "sag", 380, [], "oyuncusu"),
        ("FILM", "sag", 200, "SEANS", "sol", 200, [], "oynatılır"),
        ("SALON", "ust", 1900, "SEANS", "alt", 1900, [], "ev sahipliği"),
        ("SALON", "sag", 525, "KOLTUK", "sol", 525, [], "koltukları"),
        ("TARIFE", "sag", 850, "BILET", "sol", 850, [], "fiyatlandırır"),
        ("MUSTERI", "sag", 1040, "BILET", "sol", 1040, [], "satın alır"),
        ("SEANS", "alt", 1800, "BILET", "sag", 900,
         [(1800, 360), (1620, 360), (1620, 900)], "bileti"),
        ("KOLTUK", "alt", 2440, "BILET", "sag", 1010,
         [(2440, 720), (1680, 720), (1680, 1010)], "koltuğu"),
    ]

    for parent, pk, pkon, child, ck, ckon, ara, etiket in iliskiler:
        bas = nokta(parent, pk, pkon)
        son = nokta(child, ck, ckon)
        noktalar = [bas] + ara + [son]
        # Cizgi
        for i in range(len(noktalar) - 1):
            d.line([noktalar[i], noktalar[i + 1]], fill=RENK["cizgi"], width=3)
        # Parent ucunda "1" cizgisi (dikey cizik)
        ilk_yon = (noktalar[1][0] - noktalar[0][0], noktalar[1][1] - noktalar[0][1])
        uz = max((ilk_yon[0] ** 2 + ilk_yon[1] ** 2) ** 0.5, 1)
        ux, uy = ilk_yon[0] / uz, ilk_yon[1] / uz
        px, py = -uy, ux
        tx = bas[0] + ux * 20
        ty = bas[1] + uy * 20
        d.line([(tx - px * 11, ty - py * 11), (tx + px * 11, ty + py * 11)],
               fill=RENK["cizgi"], width=3)
        # Child ucunda Crow's foot
        son_yon = (son[0] - noktalar[-2][0], son[1] - noktalar[-2][1])
        uz2 = max((son_yon[0] ** 2 + son_yon[1] ** 2) ** 0.5, 1)
        vx, vy = son_yon[0] / uz2, son_yon[1] / uz2
        qx, qy = -vy, vx
        kuyruk = (son[0] - vx * 28, son[1] - vy * 28)
        for carpan in (-11, 0, 11):
            d.line([kuyruk, (son[0] + qx * carpan, son[1] + qy * carpan)],
                   fill=RENK["cizgi"], width=3)
        # 1 / N etiketleri
        metin_kutu(d, (bas[0] + ux * 30 + px * 22, bas[1] + uy * 30 + py * 22), "1", F_ETIKET, "#0f172a", "mm")
        metin_kutu(d, (son[0] - vx * 44 + qx * 24, son[1] - vy * 44 + qy * 24), "N", F_ETIKET, "#0f172a", "mm")
        # Iliski adi (orta nokta)
        if ara:
            # en uzun dikey parcadan orta nokta
            en_uzun = max(
                range(len(noktalar) - 1),
                key=lambda i: (noktalar[i + 1][0] - noktalar[i][0]) ** 2 + (noktalar[i + 1][1] - noktalar[i][1]) ** 2,
            )
            ax, ay = noktalar[en_uzun]
            bx, by = noktalar[en_uzun + 1]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            dikey = abs(bx - ax) < abs(by - ay)
            if dikey:
                metin_kutu(d, (mx + 12, my), etiket, F_ETIKET_KUCUK, "#475569", "lm")
            else:
                metin_kutu(d, (mx, my - 14), etiket, F_ETIKET_KUCUK, "#475569", "mm")
        else:
            mx, my = (bas[0] + son[0]) / 2, (bas[1] + son[1]) / 2
            dikey = abs(son[0] - bas[0]) < abs(son[1] - bas[1])
            if dikey:
                metin_kutu(d, (mx + 12, my), etiket, F_ETIKET_KUCUK, "#475569", "lm")
            else:
                metin_kutu(d, (mx, my - 14), etiket, F_ETIKET_KUCUK, "#475569", "mm")

    # Denetim baglantisi (FK yok, tetikleyici yazar) - kesikli cizgi
    denetim = [(1280, 1070), (1280, 1150), (1950, 1150)]
    for i in range(len(denetim) - 1):
        (x1, y1), (x2, y2) = denetim[i], denetim[i + 1]
        uzunluk = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        adim = 18
        t = 0
        while t < uzunluk:
            a = t / uzunluk
            b = min(t + 10, uzunluk) / uzunluk
            d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a),
                    (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=RENK["denetim"], width=3)
            t += adim
    # ok ucu
    d.polygon([(1950, 1150), (1936, 1143), (1936, 1157)], fill=RENK["denetim"])
    metin_kutu(d, (1370, 1126), "denetim kaydı — tetikleyici yazar (FK kısıtı yok)", F_ETIKET_KUCUK, RENK["denetim"], "mm")

    # Kutular
    for ad, t in TABLOLAR.items():
        x, y, w, h = t["x"], t["y"], t["w"], t["h"]
        # govde
        yuvarlak_kutu(d, (x, y, x + w, y + h), RENK["govde"], RENK["govde_cizgi"], 16, 2)
        # baslik (ust koseleri yuvarlak kalmasi icin ust yuvarlak kutu + alt dikdortgen)
        yuvarlak_kutu(d, (x, y, x + w, y + BASLIK_BOY + 16), RENK["baslik"], RENK["baslik"], 16, 2)
        d.rectangle((x + 2, y + BASLIK_BOY, x + w - 2, y + BASLIK_BOY + 18), fill=RENK["govde"])
        d.line([(x, y + BASLIK_BOY), (x + w, y + BASLIK_BOY)], fill=RENK["baslik"], width=2)
        metin_kutu(d, (x + 16, y + BASLIK_BOY // 2), ad, F_TABLO_AD, RENK["baslik_metin"], "lm")
        metin_kutu(d, (x + w - 14, y + BASLIK_BOY // 2 + 1), t["not"], F_TABLO_NOT, "#cbd5e1", "rm")

        sy = y + BASLIK_BOY + 8
        for i, (kolon, tip, rozetler) in enumerate(t["satirlar"]):
            ry = sy + i * SATIR_BOY
            if i > 0:
                d.line([(x + 10, ry - 2), (x + w - 10, ry - 2)], fill=RENK["ayrac"], width=1)
            metin_kutu(d, (x + 16, ry + SATIR_BOY / 2), kolon, F_KOLON, RENK["satir"], "lm")
            # rozetler sagdan sola
            rx = x + w - 12
            for rz in reversed(rozetler):
                dolgu, cizgi, yazi = RENK[rz.lower()]
                bw = 38 if len(rz) == 2 else 34
                kutu = (rx - bw, ry + 5, rx, ry + SATIR_BOY - 5)
                d.rounded_rectangle(kutu, radius=6, fill=dolgu, outline=cizgi, width=1)
                metin_kutu(d, ((kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2 + 1), rz, F_ROZET, yazi, "mm")
                rx -= bw + 5
            # tip: rozetlerin solunda, isim ile cakismayacak sekilde ortala
            tip_x = x + w * 0.55
            if tip_x > rx - 90:
                tip_x = rx - 92
            metin_kutu(d, (tip_x, ry + SATIR_BOY / 2 + 1), tip, F_TIP, RENK["tip"], "lm")

    # Efsane
    ey = 1360
    yuvarlak_kutu(d, (70, ey, W - 70, ey + 56), "#ffffff", RENK["govde_cizgi"], 14, 2)
    ex = 96
    for rz, aciklama in (
        ("PK", "Birincil Anahtar (Primary Key)"),
        ("FK", "Yabancı Anahtar (Foreign Key)"),
        ("UQ", "Benzersiz (Unique) — BILET'te (SeansNo, KoltukNo) bileşik benzersizdir"),
    ):
        dolgu, cizgi, yazi = RENK[rz.lower()]
        d.rounded_rectangle((ex, ey + 14, ex + 40, ey + 42), radius=6, fill=dolgu, outline=cizgi, width=1)
        metin_kutu(d, (ex + 20, ey + 28), rz, F_ROZET, yazi, "mm")
        metin_kutu(d, (ex + 50, ey + 28), aciklama, F_EFSANE, RENK["satir"], "lm")
        ex += 70 + int(d.textlength(aciklama, font=F_EFSANE)) + 46
    d.line([(ex, ey + 28), (ex + 60, ey + 28)], fill=RENK["denetim"], width=3)
    metin_kutu(d, (ex + 70, ey + 28), "FK kısıtı olmayan denetim bağı", F_EFSANE, "#7c3f06", "lm")

    yol = CIKTI / "er-diyagrami.png"
    img.save(yol, "PNG", optimize=True)
    print("yazildi:", yol.relative_to(KOK))


# ---------------------------------------------------------------------------
# 2) Mimari diyagrami
# ---------------------------------------------------------------------------

def mimari_ciz():
    W, H = 1800, 970
    img = Image.new("RGB", (W, H), RENK["zemin"])
    d = ImageDraw.Draw(img)

    f_bas = font(SEGOE_B, 30)
    f_kutu_bas = font(SEGOE_B, 21)
    f_kutu_alt = font(SEGOE_I, 15)
    f_madde = font(SEGOE, 16)
    f_madde_b = font(SEGOE_SB, 16)
    f_ok = font(SEGOE_B, 14)
    f_kucuk = font(SEGOE, 14)

    metin_kutu(d, (50, 30), "Sinema Bilet Sistemi — Katmanlı Mimari", f_bas, RENK["baslik"])
    metin_kutu(d, (W - 50, 42), "SQL Server + Node.js/Express + Electron", font(SEGOE, 18), "#475569", "ra")

    # Electron kabugu seridi
    yuvarlak_kutu(d, (50, 88, W - 50, 122), "#fff7e6", "#f0c36d", 12, 2)
    metin_kutu(d, (W / 2, 105),
               "Electron kabuğu (electron/main.js): sunucuyu rastgele boş bir portta başlatır, pencereyi http://127.0.0.1:port adresine açar",
               font(SEGOE_SB, 14), "#7c3f06", "mm")

    def kart(x, y, w, h, baslik, alt, maddeler, renk="#1d4ed8"):
        d.rounded_rectangle((x + 4, y + 6, x + w + 4, y + h + 6), radius=18, fill="#e4e0d5")
        yuvarlak_kutu(d, (x, y, x + w, y + h), "#ffffff", "#c9d2df", 18, 2)
        yuvarlak_kutu(d, (x, y, x + w, y + 82), renk, renk, 18, 2)
        d.rectangle((x + 2, y + 68, x + w - 2, y + 84), fill="#ffffff")
        d.line([(x, y + 82), (x + w, y + 82)], fill=renk, width=2)
        metin_kutu(d, (x + 20, y + 28), baslik, f_kutu_bas, "#ffffff", "lm")
        metin_kutu(d, (x + 20, y + 58), alt, f_kutu_alt, "#dbeafe", "lm")
        cy = y + 100
        for m in maddeler:
            if isinstance(m, tuple):
                kalin, normal = m
                d.ellipse((x + 22, cy + 8, x + 30, cy + 16), fill=renk)
                parca = d.textlength(kalin, font=f_madde_b)
                metin_kutu(d, (x + 40, cy), kalin, f_madde_b, RENK["satir"])
                metin_kutu(d, (x + 40 + parca, cy), normal, f_madde, "#334155")
                cy += 30
            else:
                for satir in m.split("\n"):
                    parca = f_madde.getlength("• ")
                    metin_kutu(d, (x + 22, cy), "•", f_madde, renk)
                    metin_kutu(d, (x + 40, cy), satir, f_madde, "#334155")
                    cy += 26

    # 1. Katman: Arayuz
    kart(50, 144, 370, 400, "Kullanıcı Arayüzü", "public/ — HTML + CSS + JS",
         [("index.html", " tek sayfa, 6 sekme"), ("style.css", " koyu sinema teması"),
          ("app.js", " fetch ile REST API"), "Filmler, Seanslar, Koltuk Seçimi", "Bilet Satışı, Biletler, Raporlar",
          "Salonlar, Bağlantı Ayarları", "Çevrimdışı çalışır (CDN yok)"], "#b45309")

    # 2. Sunucu
    kart(600, 144, 450, 400, "Yerel HTTP Sunucusu", "server.js — Express (127.0.0.1)",
         [("GET /api/filmler", " · seanslar · koltuklar"), ("GET /api/biletler", " · müşteriler · raporlar"),
          ("POST /api/biletler", " → çoklu koltuk, tek işlem"), "POST /api/biletler/:id/iptal", "POST /api/musteriler, /api/ayarlar, /api/kurulum",
          "Bağlantı durumu: /api/durum", "Hatalar Türkçe JSON mesajıyla döner"], "#1d4ed8")

    # 3. Veritabani katmani
    kart(1230, 144, 470, 400, "Veritabanı Katmanı", "db.js — mssql + msnodesqlv8 (ODBC)",
         [("ODBC Driver 17", " (18/13/SQL Server yedeği)"), "Windows veya SQL kimlik doğrulaması",
          ("ayarlar.json", " → %APPDATA%\\sinema-bilet-sistemi"), "bağlantı: master → SinemaDB",
          "kurulumYap() → app/sql/kurulum.sql", "Yoksa CREATE DATABASE + toplu betik", "Ayarlar API'de parola döndürmez"], "#047857")

    # 4. SQL Server kutusu
    x, y, w, h = 600, 648, 1100, 252
    d.rounded_rectangle((x + 4, y + 6, x + w + 4, y + h + 6), radius=18, fill="#e4e0d5")
    yuvarlak_kutu(d, (x, y, x + w, y + h), "#ffffff", "#c9d2df", 18, 2)
    yuvarlak_kutu(d, (x, y, x + w, y + 60), "#14243d", "#14243d", 18, 2)
    d.rectangle((x + 2, y + 46, x + w - 2, y + 62), fill="#ffffff")
    metin_kutu(d, (x + 20, y + 30), "SQL Server — SinemaDB (LocalDB veya sınıf sunucusu)", f_kutu_bas, "#ffffff", "lm")
    ogeler = [
        ("12 Tablo", "M:N: FILM_TUR, FILM_OYUNCU"), ("5 Görünüm", "vw_SeansProgrami, vw_FilmOzet, ..."),
        ("2 Fonksiyon", "fn_SeansBitisZamani, fn_SeansBosKoltuklar"), ("5 Yordam", "usp_BiletSat, usp_BiletIptal, ..."),
        ("3 Tetikleyici", "kural, denetim, çakışma"), ("3 İndeks", "SEANS tarih, BILET müşteri/tarife"),
        ("3 Rol + 3 Kullanıcı", "GRANT / DENY yetkileri"), ("Yedek + İşlem", "BACKUP/RESTORE, COMMIT/ROLLBACK"),
    ]
    kutu_w = (w - 60) / 2
    for i, (bas, alt) in enumerate(ogeler):
        kol = i % 2
        sat = i // 2
        bx = x + 24 + kol * (kutu_w + 12)
        by = y + 72 + sat * 42
        d.rounded_rectangle((bx, by, bx + kutu_w, by + 34), radius=9, fill="#f1f5f9", outline="#dbe2ec", width=1)
        metin_kutu(d, (bx + 14, by + 17), bas, font(SEGOE_B, 15), "#0f172a", "lm")
        metin_kutu(d, (bx + 14 + font(SEGOE_B, 15).getlength(bas) + 12, by + 18), alt, f_kucuk, "#475569", "lm")

    # Oklar
    def ok(x1, y1, x2, y2, renk, etiket=None, egri=False):
        d.line([(x1, y1), (x2, y2)], fill=renk, width=4)
        # ok basi
        import math
        aci = math.atan2(y2 - y1, x2 - x1)
        uz = 14
        d.polygon([
            (x2, y2),
            (x2 - uz * math.cos(aci - 0.42), y2 - uz * math.sin(aci - 0.42)),
            (x2 - uz * math.cos(aci + 0.42), y2 - uz * math.sin(aci + 0.42)),
        ], fill=renk)
        if etiket:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            gen = f_ok.getlength(etiket) + 16
            d.rounded_rectangle((mx - gen / 2, my - 13, mx + gen / 2, my + 13), radius=8, fill=RENK["zemin"])
            metin_kutu(d, (mx, my + 1), etiket, f_ok, renk, "mm")

    ok(420, 310, 600, 310, "#b45309", "HTTP/JSON")
    ok(420, 400, 600, 400, "#b45309", "tarayıcı")
    ok(1050, 320, 1230, 320, "#1d4ed8", "havuz.request()")
    ok(825, 544, 825, 648, "#1d4ed8", "EXEC usp_* / sorgu")
    ok(1465, 544, 1465, 648, "#047857", "T-SQL (ODBC)")

    # Alt not
    metin_kutu(d, (W / 2, 938), "Kullanıcı terminal veya komut çalıştırmaz: çift tıklanan portable exe içindeki Electron, Express sunucusunu ve SQL bağlantısını otomatik başlatır.",
               font(SEGOE_I, 15), "#475569", "mm")

    yol = CIKTI / "mimari.png"
    img.save(yol, "PNG", optimize=True)
    print("yazildi:", yol.relative_to(KOK))


if __name__ == "__main__":
    er_ciz()
    mimari_ciz()
