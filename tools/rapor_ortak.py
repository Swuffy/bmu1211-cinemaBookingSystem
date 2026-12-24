# -*- coding: utf-8 -*-
"""BMU1211 raporu icin python-docx bicimlendirme yardimcilari.

Kurallar:
- Govde metni: Times New Roman 12 punto
- Basliklar: numarali (ornek: "3.1 Veritabani Tasarimi"), Times New Roman, koyu
- SQL kodlari: Consolas 9 punto, acik gri zemin
- Tablo basliklari tablonun USTUNDE, sekil basliklari seklin ALTINDA
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

LACIVERT = RGBColor(0x14, 0x24, 0x3D)
KOYU_GRI = RGBColor(0x33, 0x33, 0x33)
ORTA_GRI = RGBColor(0x55, 0x55, 0x55)
TABLO_BASLIK_ZEMIN = "14243D"
TABLO_ALT_ZEMIN = "F2F4F9"
KOD_ZEMIN = "F4F5F7"
KOD_CERCEVE = "D5DAE3"


class Numaralayici:
    """Bolum bazli Tablo / Sekil / Kod numaralari uretir."""

    def __init__(self):
        self.bolum = "0"
        self.sayac = {"tablo": 0, "sekil": 0, "kod": 0}

    def yeni_bolum(self, bolum):
        self.bolum = str(bolum)
        self.sayac = {"tablo": 0, "sekil": 0, "kod": 0}

    def _sonraki(self, tur):
        self.sayac[tur] += 1
        return f"{self.bolum}.{self.sayac[tur]}"

    def tablo(self, baslik):
        return f"Tablo {self._sonraki('tablo')} – {baslik}"

    def sekil(self, baslik):
        return f"Şekil {self._sonraki('sekil')} – {baslik}"

    def kod(self, baslik):
        return f"Kod {self._sonraki('kod')} – {baslik}"


# ---------------------------------------------------------------------------
# Düşük seviyeli XML yardımcıları
# ---------------------------------------------------------------------------

def _kenarlik(paragraf, renk=KOD_CERCEVE, kalinlik=4, taraf="sol"):
    p_pr = paragraf._p.get_or_add_pPr()
    cerceve = p_pr.find(qn("w:pBdr"))
    if cerceve is None:
        cerceve = OxmlElement("w:pBdr")
        p_pr.append(cerceve)
    kenar = OxmlElement(f"w:{taraf}")
    kenar.set(qn("w:val"), "single")
    kenar.set(qn("w:sz"), str(kalinlik))
    kenar.set(qn("w:space"), "6")
    kenar.set(qn("w:color"), renk)
    cerceve.append(kenar)


def _zemin(paragraf, renk):
    p_pr = paragraf._p.get_or_add_pPr()
    golge = OxmlElement("w:shd")
    golge.set(qn("w:val"), "clear")
    golge.set(qn("w:color"), "auto")
    golge.set(qn("w:fill"), renk)
    p_pr.append(golge)


def _hucre_zemin(hucre, renk):
    tc_pr = hucre._tc.get_or_add_tcPr()
    golge = OxmlElement("w:shd")
    golge.set(qn("w:val"), "clear")
    golge.set(qn("w:color"), "auto")
    golge.set(qn("w:fill"), renk)
    tc_pr.append(golge)


def _bosluk_koru(paragraf):
    for run in paragraf.runs:
        for t in run._r.findall(qn("w:t")):
            t.set(qn("xml:space"), "preserve")


def _font(run, ad="Times New Roman", boy=12, kalin=False, italik=False, renk=None):
    run.font.name = ad
    run.font.size = Pt(boy)
    run.font.bold = kalin
    run.font.italic = italik
    if renk is not None:
        run.font.color.rgb = renk
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    for ozellik in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(ozellik), ad)


def _paragraf_ayari(paragraf, once=0, sonra=6, satir=1.15, hiza=None, girinti=None, sarkma=None):
    pf = paragraf.paragraph_format
    pf.space_before = Pt(once)
    pf.space_after = Pt(sonra)
    pf.line_spacing = satir
    if hiza is not None:
        paragraf.alignment = hiza
    if girinti is not None:
        pf.left_indent = Cm(girinti)
    if sarkma is not None:
        pf.first_line_indent = Cm(-sarkma)


def _alan_ekle(paragraf, alan_kodu, yer_tutucu="1", font_boy=10, kalin=False):
    """Word alani (PAGE, NUMPAGES, TOC ...) ekler."""
    run = paragraf.add_run()
    _font(run, boy=font_boy, kalin=kalin)
    bas = OxmlElement("w:fldChar")
    bas.set(qn("w:fldCharType"), "begin")
    run._r.append(bas)

    run2 = paragraf.add_run()
    _font(run2, boy=font_boy, kalin=kalin)
    kod = OxmlElement("w:instrText")
    kod.set(qn("xml:space"), "preserve")
    kod.text = f" {alan_kodu} "
    run2._r.append(kod)

    run3 = paragraf.add_run()
    _font(run3, boy=font_boy, kalin=kalin)
    ayir = OxmlElement("w:fldChar")
    ayir.set(qn("w:fldCharType"), "separate")
    run3._r.append(ayir)

    run4 = paragraf.add_run(yer_tutucu)
    _font(run4, boy=font_boy, kalin=kalin)

    run5 = paragraf.add_run()
    _font(run5, boy=font_boy, kalin=kalin)
    bit = OxmlElement("w:fldChar")
    bit.set(qn("w:fldCharType"), "end")
    run5._r.append(bit)


def _satir_bolunmesin(satir):
    tr_pr = satir._tr.get_or_add_trPr()
    eleman = OxmlElement("w:cantSplit")
    tr_pr.append(eleman)


def _baslik_tekrarla(satir):
    tr_pr = satir._tr.get_or_add_trPr()
    eleman = OxmlElement("w:tblHeader")
    tr_pr.append(eleman)


def _icerik_metin(paragraf, metin, boy=12, renk=None, varsayilan_kalin=False):
    """**kalin** ve `kod` isaretlerini destekleyen basit satir ici bicimlendirme."""
    import re
    parcalar = re.split(r"(\*\*.+?\*\*|`.+?`)", metin)
    for parca in parcalar:
        if not parca:
            continue
        if parca.startswith("**") and parca.endswith("**"):
            run = paragraf.add_run(parca[2:-2])
            _font(run, boy=boy, kalin=True, renk=renk or KOYU_GRI)
        elif parca.startswith("`") and parca.endswith("`"):
            run = paragraf.add_run(parca[1:-1])
            _font(run, ad="Consolas", boy=max(boy - 1.5, 8.5), renk=renk or KOYU_GRI)
        else:
            run = paragraf.add_run(parca)
            _font(run, boy=boy, kalin=varsayilan_kalin, renk=renk or KOYU_GRI)


# ---------------------------------------------------------------------------
# Belge ve stiller
# ---------------------------------------------------------------------------

def yeni_belge():
    doc = Document()

    # Sayfa düzeni: A4, 2.5 cm kenar boşlukları
    for bolum in doc.sections:
        bolum.page_width = Cm(21.0)
        bolum.page_height = Cm(29.7)
        bolum.top_margin = Cm(2.5)
        bolum.bottom_margin = Cm(2.5)
        bolum.left_margin = Cm(2.5)
        bolum.right_margin = Cm(2.5)
        bolum.header_distance = Cm(1.25)
        bolum.footer_distance = Cm(1.25)

    # Normal stili: Times New Roman 12 punto
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = KOYU_GRI
    r_pr = normal.element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    for ozellik in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(ozellik), "Times New Roman")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    # Başlık stilleri
    for ad, boy, once, sonra, renk in (
        ("Heading 1", 16, 0, 12, LACIVERT),
        ("Heading 2", 13.5, 14, 6, LACIVERT),
        ("Heading 3", 12, 10, 4, KOYU_GRI),
    ):
        stil = doc.styles[ad]
        stil.font.name = "Times New Roman"
        stil.font.size = Pt(boy)
        stil.font.bold = True
        stil.font.italic = False
        stil.font.color.rgb = renk
        r_pr = stil.element.get_or_add_rPr()
        r_fonts = r_pr.find(qn("w:rFonts"))
        if r_fonts is None:
            r_fonts = OxmlElement("w:rFonts")
            r_pr.append(r_fonts)
        for ozellik in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            r_fonts.set(qn(ozellik), "Times New Roman")
        # Tema fontlarını kaldır
        for ozellik in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if r_fonts.get(qn(ozellik)) is not None:
                del r_fonts.attrib[qn(ozellik)]
        pf = stil.paragraph_format
        pf.space_before = Pt(once)
        pf.space_after = Pt(sonra)
        pf.keep_with_next = True
        pf.line_spacing = 1.15

    # İçindekiler alanının Word'de güncellenmesi için
    ayarlar = doc.settings.element
    guncelle = OxmlElement("w:updateFields")
    guncelle.set(qn("w:val"), "true")
    ayarlar.append(guncelle)

    # Alt bilgi: Sayfa X / Y (ilk sayfa hariç)
    bolum = doc.sections[0]
    bolum.different_first_page_header_footer = True
    alt = bolum.footer
    p = alt.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _paragraf_ayari(p, once=0, sonra=0, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("BMU1211 – Sinema Bilgi, Seans ve Bilet Yönetim Sistemi   |   Sayfa ")
    _font(r, boy=9, renk=ORTA_GRI)
    _alan_ekle(p, "PAGE", "1", 9)
    r = p.add_run(" / ")
    _font(r, boy=9, renk=ORTA_GRI)
    _alan_ekle(p, "NUMPAGES", "1", 9)
    return doc


# ---------------------------------------------------------------------------
# İçerik ekleme
# ---------------------------------------------------------------------------

def baslik(doc, metin, seviye=1, yeni_sayfa=None):
    if yeni_sayfa is None:
        yeni_sayfa = seviye == 1
    if yeni_sayfa:
        doc.add_page_break()
    p = doc.add_heading(metin, level=seviye)
    if seviye == 1:
        # Bölüm başlığının altına ince çizgi
        p_pr = p._p.get_or_add_pPr()
        cerceve = OxmlElement("w:pBdr")
        alt = OxmlElement("w:bottom")
        alt.set(qn("w:val"), "single")
        alt.set(qn("w:sz"), "8")
        alt.set(qn("w:space"), "4")
        alt.set(qn("w:color"), "14243D")
        cerceve.append(alt)
        p_pr.append(cerceve)
    return p


def alt_baslik(doc, metin, seviye=2):
    return doc.add_heading(metin, level=seviye)


def paragraf(doc, metin, hiza="iki", once=0, sonra=6, boy=12, girinti=None, kalin=False):
    p = doc.add_paragraph()
    h = {"iki": WD_ALIGN_PARAGRAPH.JUSTIFY, "sol": WD_ALIGN_PARAGRAPH.LEFT,
         "orta": WD_ALIGN_PARAGRAPH.CENTER, "sag": WD_ALIGN_PARAGRAPH.RIGHT}[hiza]
    _paragraf_ayari(p, once=once, sonra=sonra, hiza=h, girinti=girinti)
    _icerik_metin(p, metin, boy=boy, varsayilan_kalin=kalin)
    return p


def madde(doc, metin, seviye=0, isaret="•"):
    p = doc.add_paragraph()
    _paragraf_ayari(p, once=0, sonra=3, hiza=WD_ALIGN_PARAGRAPH.JUSTIFY,
                    girinti=0.75 + 0.6 * seviye, sarkma=0.45)
    isaret_run = p.add_run(isaret + "  ")
    _font(isaret_run, boy=12)
    _icerik_metin(p, metin, boy=12)
    return p


def kod(doc, metin, etiket=None, punto=9, max_satir=None):
    """SQL / komut kod blogu. `etiket` verilirse ustunde 'Kod X.Y – ...' yazar."""
    if etiket:
        p_et = doc.add_paragraph()
        _paragraf_ayari(p_et, once=8, sonra=2, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.LEFT)
        _paragraf_ayari(p_et, once=8, sonra=2, satir=1.0)
        p_et.paragraph_format.keep_with_next = True
        r = p_et.add_run(etiket)
        _font(r, boy=9.5, kalin=True, renk=LACIVERT)
    satirlar = metin.replace("\t", "    ").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    # Bas ve sondaki bos satirlari at
    while satirlar and not satirlar[0].strip():
        satirlar.pop(0)
    while satirlar and not satirlar[-1].strip():
        satirlar.pop()
    kesildi = False
    if max_satir and len(satirlar) > max_satir:
        satirlar = satirlar[:max_satir]
        kesildi = True
    p = doc.add_paragraph()
    _paragraf_ayari(p, once=2, sonra=8, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.LEFT, girinti=0.25)
    p.paragraph_format.right_indent = Cm(0.1)
    _zemin(p, KOD_ZEMIN)
    _kenarlik(p, renk=KOD_CERCEVE, kalinlik=4, taraf="left")
    _kenarlik(p, renk=KOD_CERCEVE, kalinlik=4, taraf="top")
    _kenarlik(p, renk=KOD_CERCEVE, kalinlik=4, taraf="bottom")
    _kenarlik(p, renk=KOD_CERCEVE, kalinlik=4, taraf="right")
    for i, satir in enumerate(satirlar):
        run = p.add_run(satir if satir else " ")
        _font(run, ad="Consolas", boy=punto, renk=RGBColor(0x1F, 0x29, 0x37))
        if i < len(satirlar) - 1:
            run.add_break()
    if kesildi:
        r = p.add_run("\n… (kodun devamı betikte)")
        _font(r, ad="Consolas", boy=punto, italik=True, renk=ORTA_GRI)
    _bosluk_koru(p)
    return p


def tablo(doc, baslik_metni, kolonlar, satirlar, genislikler=None, punto=9.5,
          hizalar=None, baslik_punto=9.5, satir_boyu=None):
    """Tablo basligi USTTE olacak sekilde tablo ekler.

    genislikler: santimetre cinsinden liste; toplam ~16 cm olmali.
    hizalar: her sutun icin 'sol' | 'orta' | 'sag' | 'sayi'
    """
    p_bas = doc.add_paragraph()
    _paragraf_ayari(p_bas, once=8, sonra=3, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.LEFT)
    p_bas.paragraph_format.keep_with_next = True
    r = p_bas.add_run(baslik_metni)
    _font(r, boy=9.5, kalin=True, renk=LACIVERT)

    tablo_nesne = doc.add_table(rows=1, cols=len(kolonlar))
    tablo_nesne.style = "Table Grid"
    tablo_nesne.alignment = WD_TABLE_ALIGNMENT.CENTER
    tablo_nesne.autofit = False

    # Sutun genislikleri
    if genislikler is None:
        genislikler = [16.0 / len(kolonlar)] * len(kolonlar)
    toplam = sum(genislikler)
    tbl_pr = tablo_nesne._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(int(toplam / 2.54 * 1440)))
    tbl_w.set(qn("w:type"), "dxa")
    duzen = OxmlElement("w:tblLayout")
    duzen.set(qn("w:type"), "fixed")
    tbl_pr.append(duzen)
    # Hücre içi boşluklar
    hucre_marji = OxmlElement("w:tblCellMar")
    for taraf, deger in (("top", 45), ("bottom", 45), ("left", 85), ("right", 85)):
        eleman = OxmlElement(f"w:{taraf}")
        eleman.set(qn("w:w"), str(deger))
        eleman.set(qn("w:type"), "dxa")
        hucre_marji.append(eleman)
    tbl_pr.append(hucre_marji)

    grid = tablo_nesne._tbl.tblGrid
    for gc, gen in zip(grid.findall(qn("w:gridCol")), genislikler):
        gc.set(qn("w:w"), str(int(gen / 2.54 * 1440)))

    # Baslik satiri
    bas_satir = tablo_nesne.rows[0]
    _satir_bolunmesin(bas_satir)
    _baslik_tekrarla(bas_satir)
    for i, kolon in enumerate(kolonlar):
        hucre = bas_satir.cells[i]
        hucre.width = Cm(genislikler[i])
        _hucre_zemin(hucre, TABLO_BASLIK_ZEMIN)
        p = hucre.paragraphs[0]
        _paragraf_ayari(p, once=1, sonra=1, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(str(kolon))
        _font(r, boy=baslik_punto, kalin=True, renk=RGBColor(0xFF, 0xFF, 0xFF))

    for sira, satir in enumerate(satirlar):
        tr = tablo_nesne.add_row()
        _satir_bolunmesin(tr)
        for i, deger in enumerate(satir):
            hucre = tr.cells[i]
            hucre.width = Cm(genislikler[i])
            if sira % 2 == 1:
                _hucre_zemin(hucre, TABLO_ALT_ZEMIN)
            p = hucre.paragraphs[0]
            hiza = (hizalar[i] if hizalar else "sol")
            h = {"sol": WD_ALIGN_PARAGRAPH.LEFT, "orta": WD_ALIGN_PARAGRAPH.CENTER,
                 "sag": WD_ALIGN_PARAGRAPH.RIGHT, "sayi": WD_ALIGN_PARAGRAPH.RIGHT}[hiza]
            _paragraf_ayari(p, once=1, sonra=1, satir=1.0, hiza=h)
            metin = "" if deger is None else str(deger)
            _icerik_metin(p, metin, boy=punto)
    # Tablodan sonra kucuk bosluk
    p_son = doc.add_paragraph()
    _paragraf_ayari(p_son, once=0, sonra=2, satir=1.0)
    r = p_son.add_run("")
    _font(r, boy=4)
    return tablo_nesne


def sekil(doc, yol, baslik_metni, genislik_cm=14.5):
    """Resmi ortalar, basligi ALTINA yazar."""
    p = doc.add_paragraph()
    _paragraf_ayari(p, once=8, sonra=2, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.CENTER)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(yol), width=Cm(genislik_cm))
    p_bas = doc.add_paragraph()
    _paragraf_ayari(p_bas, once=0, sonra=10, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_bas.add_run(baslik_metni)
    _font(r, boy=9.5, kalin=True, renk=LACIVERT)
    return p


def icindekiler(doc, baslik_metni="İÇİNDEKİLER"):
    doc.add_page_break()
    p = doc.add_paragraph()
    _paragraf_ayari(p, once=0, sonra=12, satir=1.0, hiza=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run(baslik_metni)
    _font(r, boy=16, kalin=True, renk=LACIVERT)
    # TOC alani
    p2 = doc.add_paragraph()
    _paragraf_ayari(p2, once=0, sonra=0, satir=1.15)
    _alan_ekle(p2, 'TOC \\o "1-2" \\h \\z \\u', "İçindekiler tablosu Word'de güncellenir.", 11)


def sayfa_sonu(doc):
    doc.add_page_break()
