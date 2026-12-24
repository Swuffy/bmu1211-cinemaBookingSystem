# -*- coding: utf-8 -*-
"""Rapor üreticisi için veri okuma ve biçimlendirme yardımcıları."""
import json
import re
from datetime import datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
PARCALAR = KOK / "sql" / "parcalar"
VERI = KOK / "docs" / "rapor-verileri"
DOKULAR = KOK / "docs"

PARA_KOLONLARI = {
    "Hasilat", "ToplamTutar", "OrtalamaFiyat", "GunlukCiro", "ToplamHarcama",
    "Ciro", "BirimFiyat",
}
TARIH_KOLONLARI = {"SatisGunu", "VizyonTarihi", "KayitTarihi"}


def json_oku(ad):
    with open(VERI / ad, "r", encoding="utf-8") as f:
        return json.load(f)


def parca(ad):
    return (PARCALAR / ad).read_text(encoding="utf-8")


def _ayrac_mi(satir):
    s = satir.strip()
    return s.startswith("--") and set(s.replace("-", "").strip()) == set()


def sql_blok(dosya, iceren):
    """Bir SQL parça dosyasındaki, `iceren` metnini içeren GO bloğunu döndürür.

    `iceren` bir SQL ifadesinin başıysa (CREATE, ALTER, BACKUP, EXECUTE, GRANT, DENY)
    yalnızca o ifadeden (ve hemen üstündeki açıklama yorumlarından) başlayarak döndürür.
    Bir yorum başlığıysa (ör. "5.1 UPDATE ornegi") o bloğun tamamını döndürür.
    """
    metin = parca(dosya).replace("\r\n", "\n")
    bloklar = re.split(r"\nGO\s*(?:\n|$)", metin)
    sql_kelimeleri = ("CREATE", "ALTER", "BACKUP", "EXECUTE", "GRANT", "DENY", "RESTORE")
    ilk_kelime = iceren.split()[0].upper()
    for blok in bloklar:
        if iceren not in blok:
            continue
        satirlar = blok.strip("\n").split("\n")
        if ilk_kelime in sql_kelimeleri:
            ilk = None
            for i, s in enumerate(satirlar):
                if s.strip().upper().startswith(iceren.upper()):
                    ilk = i
                    break
            if ilk is not None:
                bas = ilk
                while (bas > 0 and satirlar[bas - 1].strip().startswith("--")
                       and not _ayrac_mi(satirlar[bas - 1])):
                    bas -= 1
                satirlar = satirlar[bas:]
        else:
            # Blok başındaki açıklama yorumlarını koru, ayraç çizgilerini at
            bas = 0
            while bas < len(satirlar) and (not satirlar[bas].strip() or _ayrac_mi(satirlar[bas])):
                bas += 1
            satirlar = satirlar[bas:]
        while satirlar and not satirlar[0].strip():
            satirlar.pop(0)
        while satirlar and not satirlar[-1].strip():
            satirlar.pop()
        return "\n".join(satirlar)
    raise KeyError(f"{dosya} içinde bulunamadı: {iceren}")


def _tarih_mi(deger):
    return isinstance(deger, str) and re.match(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}(\.\d+)?Z?)?$", deger)


def hucre(deger, kolon=None):
    """JSON'dan gelen değeri rapor tablosu için okunur metne çevirir."""
    if deger is None:
        return "–"
    if isinstance(deger, str) and _tarih_mi(deger):
        iso = deger.replace("Z", "")
        try:
            dt = datetime.fromisoformat(iso)
        except ValueError:
            return deger
        if kolon in TARIH_KOLONLARI:
            return dt.strftime("%d.%m.%Y")
        return dt.strftime("%d.%m.%Y %H:%M")
    if isinstance(deger, bool):
        return "Evet" if deger else "Hayır"
    if isinstance(deger, (int, float)):
        if kolon in PARA_KOLONLARI:
            return f"{deger:,.2f} ₺".replace(",", "_").replace(".", ",").replace("_", ".")
        if isinstance(deger, float):
            return f"{deger:.2f}".replace(".", ",")
        return str(deger)
    return str(deger)


def tablo_satirlari(satirlar, kolonlar):
    return [[hucre(s.get(k), k) for k in kolonlar] for s in satirlar]
