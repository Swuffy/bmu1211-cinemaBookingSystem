# -*- coding: utf-8 -*-
"""BMU1211 dönem projesi sunumunu (.pptx) üretir.

Çıktı: sunum/BMU1211_TakimNN_Sunum.pptx
Kullanım: python tools/sunum_uret.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

KOK = Path(__file__).resolve().parent.parent
SEKIL = KOK / "docs" / "sekiller"
EKRAN = KOK / "docs" / "ekran-goruntuleri"

W, H = 13.333, 7.5
BG = RGBColor(0x0F, 0x1B, 0x2D)
PANEL = RGBColor(0x17, 0x26, 0x3D)
PANEL2 = RGBColor(0x1E, 0x30, 0x4B)
AMBER = RGBColor(0xF5, 0xB3, 0x35)
WHITE = RGBColor(0xF1, 0xF5, 0xF9)
MUTED = RGBColor(0x9F, 0xB0, 0xC6)
GREEN = RGBColor(0x34, 0xD3, 0x99)
RED = RGBColor(0xF8, 0x71, 0x71)
BLUE = RGBColor(0x60, 0xA5, 0xFA)
LINE = RGBColor(0x2B, 0x3F, 0x5C)


def yazi(cerceve, metin, boy=18, renk=WHITE, kalin=False, italik=False, font="Segoe UI"):
    tf = cerceve.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = metin
    r.font.size = Pt(boy)
    r.font.color.rgb = renk
    r.font.bold = kalin
    r.font.italic = italik
    r.font.name = font
    return p


def kutu(slayt, x, y, w, h, renk=PANEL, cizgi=None, yuvarlak=True, kalinlik=1):
    sekil = slayt.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if yuvarlak else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if yuvarlak:
        try:
            sekil.adjustments[0] = 0.08
        except Exception:
            pass
    sekil.fill.solid()
    sekil.fill.fore_color.rgb = renk
    if cizgi:
        sekil.line.color.rgb = cizgi
        sekil.line.width = Pt(kalinlik)
    else:
        sekil.line.fill.background()
    sekil.shadow.inherit = False
    return sekil


def slayt_arka_plani(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    zemin = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    zemin.fill.solid()
    zemin.fill.fore_color.rgb = BG
    zemin.line.fill.background()
    zemin.shadow.inherit = False
    return s


def slayt_basligi(prs, slayt, baslik, ust_yazi="BMU1211  •  SİNEMA BİLGİ, SEANS VE BİLET YÖNETİM SİSTEMİ"):
    kutu(slayt, 0.55, 0.38, 0.09, 0.62, AMBER, yuvarlak=False)
    tb = slayt.shapes.add_textbox(Inches(0.8), Inches(0.22), Inches(11.8), Inches(0.32))
    yazi(tb, ust_yazi, 11, MUTED, kalin=True)
    tb2 = slayt.shapes.add_textbox(Inches(0.78), Inches(0.48), Inches(11.9), Inches(0.62))
    yazi(tb2, baslik, 29, WHITE, kalin=True)
    cizgi = slayt.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(11.75), Pt(1))
    cizgi.fill.solid()
    cizgi.fill.fore_color.rgb = LINE
    cizgi.line.fill.background()
    return slayt


def sayfa_no(slayt, no, toplam):
    tb = slayt.shapes.add_textbox(Inches(11.9), Inches(7.02), Inches(0.95), Inches(0.3))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = f"{no} / {toplam}"
    r.font.size = Pt(10)
    r.font.color.rgb = MUTED
    r.font.name = "Segoe UI"


def madde_listesi(slayt, maddeler, x, y, w, h, boy=17, renk=WHITE, isaret="▸", aralik=7, isaret_renk=AMBER):
    tb = slayt.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    ilk = True
    for madde in maddeler:
        p = tf.paragraphs[0] if ilk else tf.add_paragraph()
        ilk = False
        p.space_after = Pt(aralik)
        p.line_spacing = 1.08
        r1 = p.add_run()
        r1.text = isaret + "  "
        r1.font.size = Pt(boy)
        r1.font.color.rgb = isaret_renk
        r1.font.bold = True
        r1.font.name = "Segoe UI"
        # **kalın** desteği
        parcalar = madde.split("**")
        for i, parca in enumerate(parcalar):
            if not parca:
                continue
            r = p.add_run()
            r.text = parca
            r.font.size = Pt(boy)
            r.font.color.rgb = renk
            r.font.name = "Segoe UI"
            r.font.bold = (i % 2 == 1)
    return tb


def kart(slayt, x, y, w, h, baslik, satirlar, renk=AMBER, baslik_boy=16, metin_boy=12.5):
    kutu(slayt, x, y, w, h, PANEL, LINE, True)
    kutu(slayt, x, y, w, 0.48, PANEL2, None, True)
    tb = slayt.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.06), Inches(w - 0.3), Inches(0.36))
    yazi(tb, baslik, baslik_boy, renk, kalin=True)
    tb2 = slayt.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.58), Inches(w - 0.3), Inches(h - 0.65))
    tf = tb2.text_frame
    tf.word_wrap = True
    ilk = True
    for satir in satirlar:
        p = tf.paragraphs[0] if ilk else tf.add_paragraph()
        ilk = False
        p.space_after = Pt(4)
        parcalar = satir.split("**")
        for i, parca in enumerate(parcalar):
            if not parca:
                continue
            r = p.add_run()
            r.text = parca
            r.font.size = Pt(metin_boy)
            r.font.color.rgb = WHITE if i % 2 == 0 else AMBER
            r.font.bold = (i % 2 == 1)
            r.font.name = "Segoe UI"


def resim_yerlestir(slayt, yol, x, y, w, h, cerceve=True):
    """Resmi (x, y, w, h) kutusuna oranını koruyarak ortalar."""
    from PIL import Image
    with Image.open(yol) as im:
        en, boy = im.size
    oran = en / boy
    if w / h > oran:
        gh = h
        gw = h * oran
    else:
        gw = w
        gh = w / oran
    gx = x + (w - gw) / 2
    gy = y + (h - gh) / 2
    if cerceve:
        kutu(slayt, gx - 0.06, gy - 0.05, gw + 0.12, gh + 0.11, PANEL2, LINE, True)
    return slayt.shapes.add_picture(str(yol), Inches(gx), Inches(gy), Inches(gw), Inches(gh))


def tablo_ekle(slayt, kolonlar, satirlar, x, y, w, genislikler=None, boy=12.5, baslik_boy=12.5,
               satir_yuk=0.36, baslik_yuk=0.4, hizalar=None):
    n = len(satirlar) + 1
    tablo_sekil = slayt.shapes.add_table(n, len(kolonlar), Inches(x), Inches(y), Inches(w),
                                         Inches(baslik_yuk + satir_yuk * len(satirlar)))
    t = tablo_sekil.table
    # varsayilan tablo stilini kapat (bantli renkleri kendimiz veriyoruz)
    tbl_pr = tablo_sekil._element.graphic.graphicData.tbl.tblPr
    for attr in ("bandRow", "firstRow"):
        tbl_pr.set(attr, "0")
    if genislikler is None:
        genislikler = [w / len(kolonlar)] * len(kolonlar)
    for i, g in enumerate(genislikler):
        t.columns[i].width = Inches(g)
    t.rows[0].height = Inches(baslik_yuk)
    for j, kolon in enumerate(kolonlar):
        c = t.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = AMBER
        c.margin_left = Inches(0.08)
        c.margin_right = Inches(0.06)
        c.margin_top = Inches(0.03)
        c.margin_bottom = Inches(0.02)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = c.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if (hizalar and hizalar[j] == "orta") else (
            PP_ALIGN.RIGHT if (hizalar and hizalar[j] == "sag") else PP_ALIGN.LEFT)
        r = p.add_run()
        r.text = str(kolon)
        r.font.size = Pt(baslik_boy)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x14, 0x1E, 0x2E)
        r.font.name = "Segoe UI"
    for i, satir in enumerate(satirlar):
        t.rows[i + 1].height = Inches(satir_yuk)
        for j, deger in enumerate(satir):
            c = t.cell(i + 1, j)
            c.fill.solid()
            c.fill.fore_color.rgb = PANEL if i % 2 == 0 else PANEL2
            c.margin_left = Inches(0.08)
            c.margin_right = Inches(0.06)
            c.margin_top = Inches(0.02)
            c.margin_bottom = Inches(0.01)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (hizalar and hizalar[j] == "orta") else (
                PP_ALIGN.RIGHT if (hizalar and hizalar[j] == "sag") else PP_ALIGN.LEFT)
            r = p.add_run()
            r.text = str(deger)
            r.font.size = Pt(boy)
            r.font.color.rgb = WHITE
            r.font.name = "Segoe UI"
    return tablo_sekil


# ---------------------------------------------------------------------------
# Slaytlar
# ---------------------------------------------------------------------------

def slayt_kapak(prs):
    s = slayt_arka_plani(prs)
    # dekoratif bloklar
    kutu(s, 0.0, 0.0, 0.22, H, AMBER, yuvarlak=False)
    kutu(s, 9.1, 0.0, 4.23, H, PANEL, yuvarlak=False)
    kutu(s, 9.1, 0.0, 0.04, H, LINE, yuvarlak=False)
    tb = s.shapes.add_textbox(Inches(0.85), Inches(0.75), Inches(7.8), Inches(0.4))
    yazi(tb, "BMU1211 – VERİTABANI VE YÖNETİMİ  •  DÖNEM PROJESİ", 13, AMBER, kalin=True)
    tb = s.shapes.add_textbox(Inches(0.82), Inches(1.55), Inches(8.0), Inches(2.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = "Sinema Bilgi, Seans ve\nBilet Yönetim Sistemi"
    r.font.size = Pt(46); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = "Segoe UI"
    tb = s.shapes.add_textbox(Inches(0.85), Inches(3.85), Inches(7.8), Inches(0.5))
    yazi(tb, "Veritabanı Tasarımı, T-SQL Uygulaması ve Masaüstü Arayüz", 19, MUTED, italik=True)
    # ozellik cipleri
    cipler = ["12 Tablo", "13 Sorgu", "5 Görünüm", "5 Yordam", "3 Tetikleyici", "Electron Exe"]
    x = 0.85
    for cip in cipler:
        gen = 0.26 + len(cip) * 0.086
        kutu(s, x, 4.75, gen, 0.42, PANEL2, LINE, True)
        tb = s.shapes.add_textbox(Inches(x), Inches(4.8), Inches(gen), Inches(0.32))
        p = yazi(tb, cip, 11, AMBER, kalin=True)
        p.alignment = PP_ALIGN.CENTER
        x += gen + 0.12
    tb = s.shapes.add_textbox(Inches(0.85), Inches(6.15), Inches(7.8), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    for satir, boy, renk in (
        ("Takım NN  •  [Öğrenci 1] – [Öğrenci 2]", 14, WHITE),
        ("Danışman: [Unvan Ad Soyad]  •  [Ay Yıl]", 12.5, MUTED),
        ("Tüm veriler hayalidir (KVKK).", 11, MUTED),
    ):
        p = tf.paragraphs[0] if satir.startswith("Takım") else tf.add_paragraph()
        r = p.add_run(); r.text = satir
        r.font.size = Pt(boy); r.font.color.rgb = renk; r.font.name = "Segoe UI"
    # sag panel: SQL Server + katmanlar
    tb = s.shapes.add_textbox(Inches(9.45), Inches(0.85), Inches(3.5), Inches(0.4))
    yazi(tb, "SİSTEME BAKIŞ", 12, MUTED, kalin=True)
    ogeler = [
        ("SQL Server", "12 tablo • 11 FK • 2 M:N ara tablo", AMBER),
        ("T-SQL Nesneleri", "Görünüm, indeks, fonksiyon, yordam, tetikleyici", BLUE),
        ("Güvenlik", "3 rol • GRANT / DENY • EXECUTE AS", GREEN),
        ("İşlem & Yedek", "COMMIT / ROLLBACK • BACKUP / RESTORE", RED),
        ("Uygulama", "Express API + Türkçe arayüz + Electron exe", WHITE),
    ]
    y = 1.35
    for bas, alt, renk in ogeler:
        kutu(s, 9.45, y, 3.45, 0.95, PANEL2, LINE, True)
        kutu(s, 9.45, y, 0.07, 0.95, renk, yuvarlak=False)
        tb = s.shapes.add_textbox(Inches(9.65), Inches(y + 0.1), Inches(3.15), Inches(0.36))
        yazi(tb, bas, 14.5, renk, kalin=True)
        tb = s.shapes.add_textbox(Inches(9.65), Inches(y + 0.46), Inches(3.15), Inches(0.42))
        yazi(tb, alt, 10.5, MUTED)
        y += 1.08
    return s


def slayt_icerik(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Sunum İçeriği")
    maddeler = [
        ("01", "Projenin Amacı ve Kapsamı", "İş kuralları IK1–IK8, kullanılan teknolojiler"),
        ("02", "Veritabanı Tasarımı", "ER diyagramı, 12 tablo, M:N ilişkiler, normalizasyon"),
        ("03", "Sorgular ve Veri İşleme", "S1–S13, UPDATE / DELETE örnekleri"),
        ("04", "Programlanabilir Nesneler", "Görünümler, indeksler, fonksiyonlar, yordamlar, tetikleyiciler"),
        ("05", "Güvenlik, İşlem ve Yedekleme", "Roller, GRANT/DENY, COMMIT/ROLLBACK, BACKUP/RESTORE"),
        ("06", "Uygulama", "Express REST API, Türkçe arayüz, Electron portable exe"),
        ("07", "Test, Sonuç ve Görev Dağılımı", "Doğrulama sonuçları, değerlendirme, katkı oranları"),
    ]
    y = 1.55
    for kod, bas, alt in maddeler:
        kutu(s, 0.85, y, 11.6, 0.66, PANEL, LINE, True)
        tb = s.shapes.add_textbox(Inches(1.05), Inches(y + 0.12), Inches(0.7), Inches(0.42))
        yazi(tb, kod, 17, AMBER, kalin=True)
        tb = s.shapes.add_textbox(Inches(1.75), Inches(y + 0.05), Inches(4.2), Inches(0.55))
        yazi(tb, bas, 16, WHITE, kalin=True)
        tb = s.shapes.add_textbox(Inches(5.7), Inches(y + 0.13), Inches(6.6), Inches(0.45))
        yazi(tb, alt, 12.5, MUTED)
        y += 0.74
    sayfa_no(s, no, toplam)
    return s


def slayt_amac(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Projenin Amacı ve Kapsamı")
    madde_listesi(s, [
        "Sinemanın **film, oyuncu, salon, koltuk, seans, tarife, müşteri ve bilet** süreçlerini tek veritabanında yönetmek",
        "İş kurallarını yalnızca uygulamaya değil **veritabanına** da yerleştirmek: kısıtlar, tetikleyiciler, yordamlar, yetkiler",
        "Aynı koltuğun iki kez satılmasını, çakışan seansları ve başlamış seansa satışı **engellemek**",
        "Tüm bilet hareketlerini **denetim tablosunda** izlenebilir kılmak",
        "Son kullanıcı için **terminal gerektirmeyen**, Türkçe ve çevrimdışı çalışan bir masaüstü uygulaması sunmak",
    ], 0.85, 1.55, 7.2, 4.6, boy=16.5)
    kart(s, 8.45, 1.55, 4.0, 2.35, "Teslim Edilenler", [
        "**SQL betiği:** `BMU1211_TakimNN_Betik.sql`",
        "**Web arayüzü:** 6 sekme, koltuk haritası",
        "**Express API + MSSQL** bağlantı katmanı",
        "**Electron portable exe** (~115 MB)",
        "**Rapor + sunum** (docx/pdf, pptx/pdf)",
    ], AMBER, 16, 12.5)
    kart(s, 8.45, 4.1, 4.0, 1.95, "Kapsam Dışı / Gelecek", [
        "Ödeme ve bilet yazdırma entegrasyonu",
        "Kullanıcı girişi ve rol tabanlı oturum",
        "Rezervasyon süresi, e-posta/SMS bildirimi",
    ], BLUE, 16, 12.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_er(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Veritabanı Tasarımı – ER Diyagramı")
    resim_yerlestir(s, SEKIL / "er-diyagrami.png", 0.7, 1.42, 11.95, 5.25)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(6.78), Inches(11.7), Inches(0.4))
    yazi(tb, "12 tablo • 11 yabancı anahtar • 2 M:N ara tablo (FILM_TUR, FILM_OYUNCU) • Bağımsız denetim tablosu: BILET_HAREKET",
         12, MUTED)
    sayfa_no(s, no, toplam)
    return s


def slayt_tablolar(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Tablolar, Kısıtlar ve Normalizasyon")
    satirlar = [
        ["TUR, OYUNCU, FILM", "Kod / ana tablolar", "Film, tür, oyuncu; UQ adlar, CHECK süre/yaş"],
        ["FILM_TUR, FILM_OYUNCU", "M:N ara tablolar", "Bileşik PK; RolAdi ilişki niteliği; CASCADE"],
        ["SALON, KOLTUK", "Salon ve oturma planı", "Kapasite sütunu YOK → COUNT(KOLTUK); 204 koltuk"],
        ["SEANS, TARIFE", "Seans ve fiyat", "UQ (SalonNo, BaslangicZamani); bitiş saati hesaplanır"],
        ["MUSTERI, BILET", "Müşteri ve satış", "UQ (SeansNo, KoltukNo) → çift satış engeli; BirimFiyat anlık"],
        ["BILET_HAREKET", "Denetim (audit)", "FK yok; tetikleyici SATIS / GUNCELLE / IPTAL yazar"],
    ]
    tablo_ekle(s, ["Tablo(lar)", "Rolü", "Öne çıkan kısıt / tasarım kararı"], satirlar,
               0.8, 1.5, 11.75, [2.55, 2.05, 7.15], boy=12.5, satir_yuk=0.46)
    # Normalizasyon kartları
    kart(s, 0.8, 4.86, 3.8, 1.9, "1NF – Atomik değerler", [
        "Türler `FILM` içinde virgülle değil, `FILM_TUR` satırlarında",
        "Oyuncular `FILM_OYUNCU` ara tablosunda",
    ], AMBER, 15, 11.5)
    kart(s, 4.78, 4.86, 3.8, 1.9, "2NF – Kısmi bağımlılık yok", [
        "`(FilmNo, OyuncuNo)` → `RolAdi`",
        "Oyuncu adı/soyadı yalnızca `OYUNCU` tablosunda",
    ], BLUE, 15, 11.5)
    kart(s, 8.76, 4.86, 3.8, 1.9, "3NF – Geçişli bağımlılık yok", [
        "Tarife adı/fiyatı ayrı `TARIFE` tablosunda",
        "Kapasite ve bitiş zamanı saklanmaz, hesaplanır",
    ], GREEN, 15, 11.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_sorgular(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Sorgular (S1 – S13)")
    sol = [
        ["S1", "Yaklaşan seans programı", "INNER JOIN (3), DATEADD"],
        ["S2", "Filmler ve türleri", "STRING_AGG, GROUP BY"],
        ["S3", "Film kadrosu", "INNER JOIN (3), +"],
        ["S4", "Film bazında bilet ve hasılat", "LEFT JOIN, SUM, COALESCE"],
        ["S5", "Salon kapasiteleri", "COUNT, SUM(CASE)"],
        ["S6", "Seans doluluk oranları", "LEFT JOIN, HAVING, CAST"],
        ["S7", "Günlük bilet ve ciro", "CAST AS date, GROUP BY"],
    ]
    sag = [
        ["S8", "Tarife bazında satış", "LEFT JOIN, AVG, SUM"],
        ["S9", "Seansı olmayan filmler", "NOT EXISTS"],
        ["S10", "Ortalama üstü harcama", "HAVING + skaler alt sorgu"],
        ["S11", "Vizyon tarihi / süre biçimleme", "FORMAT(tr-TR), YEAR, CONCAT"],
        ["S12", "Hiç bilet almamış müşteriler", "LEFT JOIN … IS NULL"],
        ["S13", "Oyuncu ve tür sayıları", "İlişkili alt sorgular"],
    ]
    tablo_ekle(s, ["No", "Konu", "Kullanılan T-SQL yapıları"], sol, 0.8, 1.5, 5.95,
               [0.65, 2.55, 2.75], boy=11.5, satir_yuk=0.45)
    tablo_ekle(s, ["No", "Konu", "Kullanılan T-SQL yapıları"], sag, 6.75, 1.5, 5.8,
               [0.65, 2.5, 2.65], boy=11.5, satir_yuk=0.45)
    kart(s, 0.8, 5.28, 5.85, 1.45, "Veri İşleme Örnekleri", [
        "**UPDATE:** müşteri telefonu; seans 40'ın 30 dk ertelenmesi",
        "**DELETE:** seans 25'teki bir bilet → tetikleyici `IPTAL` yazar",
    ], AMBER, 14.5, 11.5)
    kart(s, 6.85, 5.28, 5.7, 1.45, "Çıktılar Doğrulandı", [
        "13 sorgunun tamamı SQL Server'da çalıştırıldı",
        "Raporda kod + örnek çıktı tabloları birlikte verildi",
    ], GREEN, 14.5, 11.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_nesneler(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Görünümler, İndeksler ve Fonksiyonlar")
    kart(s, 0.8, 1.5, 3.8, 3.05, "5 Görünüm", [
        "`vw_SeansProgrami` – program + kapasite",
        "`vw_FilmKadrosu` – film–oyuncu–rol",
        "`vw_FilmOzet` – türler + sayılar",
        "`vw_SalonDoluluk` – doluluk yüzdesi",
        "`vw_GunlukCiro` – günlük ciro",
        "Hem API'yi hem raporlama rolünü besler",
    ], BLUE, 16, 11.5)
    kart(s, 4.75, 1.5, 3.85, 3.05, "3 İndeks", [
        "`IX_SEANS_BaslangicZamani`",
        "`IX_BILET_MusteriNo`",
        "`IX_BILET_TarifeNo`",
        "`INCLUDE` sütunlarıyla kapsayan indeksler",
        "Tarih aralığı, müşteri geçmişi ve tarife raporları için",
    ], AMBER, 16, 11.5)
    kart(s, 8.75, 1.5, 3.8, 3.05, "2 Fonksiyon", [
        "`fn_SeansBitisZamani(@SeansNo)`",
        "→ skaler, `datetime2(0)` döndürür",
        "`fn_SeansBosKoltuklar(@SeansNo)`",
        "→ inline tablo değerli fonksiyon",
        "Satılmamış koltukları `NOT EXISTS` ile listeler",
    ], GREEN, 16, 11.5)
    kart(s, 0.8, 4.78, 11.75, 1.7, "Neden Önemli?", [
        "**Temiz sorgu:** karmaşık birleştirmeler görünümlerde gizlenir; uygulama ve raporlar aynı sanal tabloları kullanır.",
        "**Performans:** sık kullanılan sorgu desenleri için tabloya geri dönüş yapmadan yanıt üretebilen indeksler tanımlandı.",
        "**Yeniden kullanım:** seans bitişi ve boş koltuk hesabı hem sorgularda hem yordamlarda fonksiyonlarla tek yerden yapılır.",
    ], AMBER, 16, 12)
    sayfa_no(s, no, toplam)
    return s


def slayt_yordam_tetikleyici(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Saklı Yordamlar ve Tetikleyiciler")
    sol = [
        ["`usp_SeansEkle`", "OUTPUT seans no; çakışma denetimi", "51001–51004"],
        ["`usp_BiletSat`", "Fiyat TARIFE'den; 7 ön koşul + işlem", "52001–52007"],
        ["`usp_BiletIptal`", "Başlamış seans iptal edilemez", "53001–53002"],
        ["`usp_MusteriEkle`", "E-posta benzersizliği", "54001"],
        ["`usp_MusteriBiletleri`", "Müşteri bilet geçmişi", "–"],
    ]
    tablo_ekle(s, ["Yordam", "Görevi", "Hata kodları"], sol, 0.8, 1.5, 6.15,
               [1.95, 2.85, 1.35], boy=11, baslik_boy=11.5, satir_yuk=0.42)
    sag = [
        ["`TR_BILET_KuralKontrol`", "Koltuk–salon, fiyat–tarife, başlamış seans", "51010–51012"],
        ["`TR_BILET_HareketKaydi`", "SATIS / GUNCELLE / IPTAL denetim kaydı", "–"],
        ["`TR_SEANS_Cakisma`", "Aynı salonda çakışan seansı engeller", "51020"],
    ]
    tablo_ekle(s, ["Tetikleyici (BILET / SEANS)", "Görevi", "Hata"], sag, 0.8, 4.25, 11.75,
               [3.1, 6.65, 2.0], boy=11.5, satir_yuk=0.42)
    kart(s, 7.2, 1.5, 5.35, 2.65, "Neden Yordam + Tetikleyici Birlikte?", [
        "Yordamlar **uygulamanın** giriş kapısıdır; işlemi tek yerde yönetir.",
        "Tetikleyiciler **doğrudan tablo** işlemlerinde de kuralları korur.",
        "Benzersizlik kısıtı en son güvencedir: yordam ve tetikleyici atlansa bile çift satış engellenir.",
        "Tetikleyici `inserted`/`deleted` ile küme tabanlı çalışır.",
    ], GREEN, 15.5, 11.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_guvenlik(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Güvenlik: Roller, Kullanıcılar, GRANT / DENY")
    satirlar = [
        ["`rol_Yonetici`", "`yonetici_kullanici`", "Şema üzerinde SELECT/INSERT/UPDATE/DELETE + EXECUTE", "–"],
        ["`rol_GiseGorevlisi`", "`gise_kullanici`", "Tabloları/görünümleri okur; 4 yordamı çalıştırır", "BILET'e doğrudan yazma, BILET_HAREKET okuma, SEANS/TARIFE değiştirme"],
        ["`rol_Raporlama`", "`rapor_kullanici`", "Yalnızca 5 görünümü okur", "MUSTERI, BILET, BILET_HAREKET okuma"],
    ]
    tablo_ekle(s, ["Rol", "Kullanıcı", "GRANT", "DENY"], satirlar, 0.8, 1.5, 11.75,
               [1.95, 1.85, 3.6, 4.35], boy=11, satir_yuk=0.68)
    kart(s, 0.8, 4.15, 3.8, 2.35, "En Az Yetki", [
        "Gişe görevlisi bilet satışını yalnızca `usp_BiletSat` ile yapar; fiyat ve salon kuralları atlatılamaz.",
        "Raporlama rolü kişisel verilere erişemez.",
    ], AMBER, 15, 11.5)
    kart(s, 4.78, 4.15, 3.8, 2.35, "Yetki Sınaması", [
        "`EXECUTE AS USER` ile kullanıcı taklit edilir.",
        "Yasak işlemler **hata 229** ile reddedildi.",
        "`yonetici_kullanici` güncellemesi başarılı oldu.",
    ], BLUE, 15, 11.5)
    kart(s, 8.76, 4.15, 3.8, 2.35, "Parolalar", [
        "Tabloda açık metin yok; `CREATE LOGIN` parolayı özetleyerek saklar.",
        "Demo parolaları teslim sonrası değiştirilmelidir.",
    ], GREEN, 15, 11.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_islem_yedek(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "İşlem Yönetimi ve Yedekleme")
    kart(s, 0.8, 1.5, 5.8, 2.6, "COMMIT – İki bilet tek işlemde", [
        "Seans 24'te koltuk (1,1) ve (1,2) aynı müşteriye satılır.",
        "İki `usp_BiletSat` çağrısı aynı dış işlemde çalışır.",
        "`COMMIT TRANSACTION` → iki bilet de kalıcıdır.",
    ], GREEN, 16, 12)
    kart(s, 6.78, 1.5, 5.77, 2.6, "ROLLBACK – Hata olursa hiçbiri kalmaz", [
        "İlk koltuk (1,3) satılır; ikinci koltuk (3,3) dolu olduğu için hata 52007 oluşur.",
        "`SET XACT_ABORT ON` + `CATCH` içinde `ROLLBACK TRANSACTION`.",
        "Kontrol: `KalanBiletSayisi = 0` → ilk bilet de geri alındı.",
    ], RED, 16, 12)
    kart(s, 0.8, 4.25, 11.75, 2.25, "BACKUP / RESTORE Akışı (7c bölümü)", [
        "**1.** `BACKUP DATABASE SinemaDB TO DISK = @yedekYolu WITH INIT, FORMAT` — yedek yolu sunucudan dinamik belirlenir.",
        "**2.** `RESTORE VERIFYONLY` — yedeğin geçerliliği doğrulanır.",
        "**3.** `SINGLE_USER WITH ROLLBACK IMMEDIATE` → `RESTORE DATABASE ... WITH REPLACE` → `MULTI_USER`.",
        "**4.** Kontrol: geri yükleme sonrası 104 bilet, ciro görünümü yedeklenen veriyi koruyor.",
    ], AMBER, 16, 12)
    sayfa_no(s, no, toplam)
    return s


def slayt_mimari(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Sistem Mimarisi: Arayüz → API → Veritabanı")
    resim_yerlestir(s, SEKIL / "mimari.png", 0.7, 1.42, 11.95, 4.55)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(6.15), Inches(11.7), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = ("Electron (`electron/main.js`) boş bir yerel portta Express sunucusunu başlatır ve pencereyi "
              "http://127.0.0.1:<port> adresine açar. Kullanıcı terminal veya komut çalıştırmaz; sunucu yalnızca "
              "yerel ağ arayüzünü dinler.")
    r.font.size = Pt(12.5); r.font.color.rgb = MUTED; r.font.name = "Segoe UI"
    sayfa_no(s, no, toplam)
    return s


def slayt_uygulama_1(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Uygulama – Filmler, Seanslar ve Bilet Satışı")
    for yol, bas, x in (
        (EKRAN / "01-filmler.jpg", "Filmler: türler, kadro, özet", 0.8),
        (EKRAN / "02-seanslar.jpg", "Seans programı: gün / salon / kalan koltuk", 4.85),
        (EKRAN / "03-bilet-satisi.jpg", "Bilet satışı: koltuk haritası, tarife, müşteri", 8.9),
    ):
        resim_yerlestir(s, yol, x, 1.5, 3.65, 3.2)
        tb = s.shapes.add_textbox(Inches(x), Inches(4.82), Inches(3.65), Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = bas
        r.font.size = Pt(12); r.font.color.rgb = WHITE; r.font.name = "Segoe UI"; r.font.bold = True
    kart(s, 0.8, 5.55, 3.65, 1.15, "Koltuk Haritası", [
        "Normal / VIP / Engelli / Satılmış renkleri; en fazla 10 koltuk; toplam anlık hesaplanır.",
    ], AMBER, 13.5, 10.5)
    kart(s, 4.85, 5.55, 3.65, 1.15, "Tek İşlemde Çoklu Satış", [
        "Koltuklardan biri doluysa tüm satış geri alınır; Türkçe hata mesajı gösterilir.",
    ], GREEN, 13.5, 10.5)
    kart(s, 8.9, 5.55, 3.65, 1.15, "Çevrimdışı Türkçe Arayüz", [
        "CDN yok; CSP meta etiketi; tüm dosyalar yerelden sunulur.",
    ], BLUE, 13.5, 10.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_uygulama_2(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Uygulama – Biletler, Raporlar, Salonlar ve Ayarlar")
    yerlesim = [
        (EKRAN / "04-biletler.jpg", "Biletler: arama ve onaylı iptal", 0.8, 1.5, 5.75, 2.25),
        (EKRAN / "05-raporlar.jpg", "Raporlar: özet, ciro, hasılat, doluluk", 6.85, 1.5, 5.65, 2.25),
        (EKRAN / "06-salonlar.jpg", "Salonlar: kapasite KOLTUK'tan sayılır", 0.8, 4.15, 5.75, 2.25),
        (EKRAN / "07-ayarlar.jpg", "Ayarlar: sunucu, sürücü, kimlik doğrulama", 6.85, 4.15, 5.65, 2.25),
    ]
    for yol, bas, x, y, w, h in yerlesim:
        resim_yerlestir(s, yol, x, y, w, h)
        tb = s.shapes.add_textbox(Inches(x), Inches(y + h + 0.02), Inches(w), Inches(0.3))
        p = yazi(tb, bas, 11, MUTED)
        p.alignment = PP_ALIGN.CENTER
    sayfa_no(s, no, toplam)
    return s


def slayt_api_exe(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "REST API ve Electron Portable EXE")
    kart(s, 0.8, 1.5, 6.05, 4.95, "Express REST API (/app/server.js)", [
        "`GET /api/durum` – bağlantı ve veritabanı durumu",
        "`GET /api/filmler`, `/api/seanslar`, `/api/seanslar/:id/koltuklar`",
        "`GET /api/tarifeler`, `/api/musteriler?q=`, `/api/biletler?q=`",
        "`POST /api/musteriler` – `usp_MusteriEkle`",
        "`POST /api/biletler` – çoklu koltuk, tek işlem",
        "`POST /api/biletler/:id/iptal` – `usp_BiletIptal`",
        "`GET /api/salonlar`, `/api/raporlar`, `/api/ozet`",
        "`POST /api/ayarlar`, `POST /api/kurulum`",
        "Hatalar `{ \"hata\": \"Türkçe mesaj\" }` ve uygun HTTP koduyla döner",
    ], BLUE, 16, 11.5)
    kart(s, 7.05, 1.5, 5.5, 2.35, "Electron Kabuğu", [
        "Rastgele boş portta sunucuyu başlatır, pencereyi bu adrese açar",
        "Tek örnek kilidi; menüsüz pencere; `contextIsolation` + `sandbox`",
        "Ayarlar `%APPDATA%\\sinema-bilet-sistemi\\ayarlar.json`",
    ], AMBER, 16, 11.5)
    kart(s, 7.05, 4.05, 5.5, 2.4, "Portable EXE", [
        "`npm run exe` → `app/dist/SinemaBiletSistemi-1.0.0-x64.exe` (~115 MB)",
        "`msnodesqlv8` için `asarUnpack`, `npmRebuild: false`",
        "Çift tıkla çalışır; exe testinde `/api/durum` → `veritabaniHazir: true`",
        "`dist/` ve `node_modules/` depoya eklenmedi; kaynaktan üretilir",
    ], GREEN, 16, 11.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_test(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Test ve Doğrulama")
    satirlar = [
        ["Tam betik (sqlcmd, `-b`)", "Temiz sunucuda baştan sona; ikinci kez tekrar", "Çıkış kodu 0, hata yok"],
        ["Nesne ve satır sayıları", "12 tablo; 104 bilet, 41 seans, 16 müşteri, 204 koltuk", "Şema ve veri doğrulandı"],
        ["Beklenen hatalar", "51004, 51010–51012, 51020, 52006, 52007, 53001, 54001, 547, 2627, 229", "Tamamı TRY/CATCH içinde yakalandı"],
        ["Yedekleme / geri yükleme", "BACKUP + VERIFYONLY + RESTORE WITH REPLACE", "104 bilet korundu"],
        ["Otomatik kurulum", "DB silinip `POST /api/kurulum` çağrıldı", "SinemaDB yeniden kuruldu"],
        ["API uçtan uca", "Satış → çakışma 400 → rollback → iptal → rapor", "Tümü beklendiği gibi"],
        ["Arayüz", "Gömülü tarayıcıda gerçek tıklamalar", "Konsol hatası yok"],
        ["Portable exe", "Çalıştırıldı, gömülü sunucu ve DB bağlantısı", "Hazır yanıtı alındı"],
    ]
    tablo_ekle(s, ["Test", "Yöntem", "Sonuç"], satirlar, 0.8, 1.5, 11.75,
               [2.5, 5.6, 3.65], boy=11, baslik_boy=11.5, satir_yuk=0.5)
    sayfa_no(s, no, toplam)
    return s


def slayt_sonuc(prs, no, toplam):
    s = slayt_arka_plani(prs)
    slayt_basligi(prs, s, "Sonuç ve Teşekkürler")
    madde_listesi(s, [
        "**Tutarlı model:** 12 tablo, 11 FK, 2 M:N ara tablo, 3NF; hesaplanmış değer saklanmaz",
        "**Güçlü kurallar:** çift satış UNIQUE ile; fiyat/salon/zaman tetikleyicilerle; çakışan seans yordam + tetikleyiciyle engellenir",
        "**Tam denetim:** her bilet hareketi BILET_HAREKET tablosunda",
        "**Güvenlik:** rol tabanlı yetki, GRANT/DENY, EXECUTE AS sınamaları",
        "**Kurtarma:** COMMIT/ROLLBACK, BACKUP/VERIFYONLY/RESTORE",
        "**Kullanılabilir ürün:** Express API, Türkçe çevrimdışı arayüz, terminal gerektirmeyen Electron exe",
    ], 0.85, 1.55, 6.3, 4.4, boy=15.5)
    kart(s, 7.45, 1.55, 5.1, 2.35, "Gelecek Geliştirmeler", [
        "Kullanıcı girişi ve rol tabanlı oturum",
        "Ödeme, bilet yazdırma, e-posta/SMS bildirimi",
        "Rezervasyon süresi ve otomatik yedekleme",
    ], BLUE, 16, 12)
    kutu(s, 7.45, 4.15, 5.1, 2.25, PANEL, LINE, True)
    kutu(s, 7.45, 4.15, 5.1, 0.1, AMBER, yuvarlak=False)
    tb = s.shapes.add_textbox(Inches(7.65), Inches(4.45), Inches(4.75), Inches(1.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = "Teşekkürler!"
    r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = AMBER; r.font.name = "Segoe UI"
    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Sorularınızı yanıtlamaktan memnuniyet duyarız.\nTakım NN • [Öğrenci 1] – [Öğrenci 2]"
    r2.font.size = Pt(13); r2.font.color.rgb = MUTED; r2.font.name = "Segoe UI"
    tb = s.shapes.add_textbox(Inches(0.85), Inches(6.4), Inches(6.3), Inches(0.5))
    yazi(tb, "github.com/Swuffy/bmu1211-cinemaBookingSystem", 13, MUTED)
    sayfa_no(s, no, toplam)
    return s


def main():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    toplam = 16
    slayt_kapak(prs)
    slayt_icerik(prs, 2, toplam)
    slayt_amac(prs, 3, toplam)
    slayt_er(prs, 4, toplam)
    slayt_tablolar(prs, 5, toplam)
    slayt_sorgular(prs, 6, toplam)
    slayt_nesneler(prs, 7, toplam)
    slayt_yordam_tetikleyici(prs, 8, toplam)
    slayt_guvenlik(prs, 9, toplam)
    slayt_islem_yedek(prs, 10, toplam)
    slayt_mimari(prs, 11, toplam)
    slayt_uygulama_1(prs, 12, toplam)
    slayt_uygulama_2(prs, 13, toplam)
    slayt_api_exe(prs, 14, toplam)
    slayt_test(prs, 15, toplam)
    slayt_sonuc(prs, 16, toplam)

    hedef_klasor = KOK / "sunum"
    hedef_klasor.mkdir(parents=True, exist_ok=True)
    hedef = hedef_klasor / "BMU1211_TakimNN_Sunum.pptx"
    prs.save(str(hedef))
    print("yazildi:", hedef.relative_to(KOK))


if __name__ == "__main__":
    main()
