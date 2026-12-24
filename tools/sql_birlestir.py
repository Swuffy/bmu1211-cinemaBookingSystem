# -*- coding: utf-8 -*-
"""SQL parcalarini tek betikte birlestirir.

Cikti 1: sql/BMU1211_TakimNN_Betik.sql  (teslim edilecek tam betik)
Cikti 2: app/sql/kurulum.sql            (uygulamanin otomatik kurulum betigi:
                                         tablolar + ornek veri + gorunumler +
                                         yordam/tetikleyici tanimlari; geri
                                         yukleme/guvenlik/demo bolumleri yok)
"""
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
PARCALAR = KOK / "sql" / "parcalar"

TAM_SIRA = [
    "00_baslik.sql",
    "01a_veritabani.sql",
    "01b_tablolar.sql",
    "02_ornek_veri.sql",
    "03_veri_isleme.sql",
    "04_sorgular.sql",
    "05a_gorunumler_indeksler.sql",
    "05b_gorunum_ornekleri.sql",
    "06a_yordamlar_nesneler.sql",
    "06b_ornek_calistirmalar.sql",
    "07a_guvenlik.sql",
    "07b_islem_yonetimi.sql",
    "07c_yedekleme.sql",
]

KURULUM_SIRA = [
    "01b_tablolar.sql",
    "02_ornek_veri.sql",
    "05a_gorunumler_indeksler.sql",
    "06a_yordamlar_nesneler.sql",
]

KURULUM_BASLIK = """/* ============================================================================
   SinemaDB - Uygulama Kurulum Betigi (otomatik uretilmistir)
   Kaynak: sql/parcalar klasorundeki parcalar | Uretici: tools/sql_birlestir.py
   Bu betik SinemaDB veritabani secili iken calistirilir; tablolari, ornek
   veriyi, gorunumleri, indeksleri, fonksiyonlari, sakli yordamlari ve
   tetikleyicileri olusturur. Tam teslim betigi: sql/BMU1211_TakimNN_Betik.sql
   ============================================================================ */

"""


def birlestir(parcalar):
    metin = []
    for ad in parcalar:
        icerik = (PARCALAR / ad).read_text(encoding="utf-8").rstrip() + "\n"
        metin.append(icerik)
    return "\n".join(metin) + "\n"


def yaz(yol, icerik):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text("\ufeff" + icerik, encoding="utf-8", newline="\r\n")
    print("yazildi:", yol.relative_to(KOK))


if __name__ == "__main__":
    yaz(KOK / "sql" / "BMU1211_TakimNN_Betik.sql", birlestir(TAM_SIRA))
    yaz(KOK / "app" / "sql" / "kurulum.sql", KURULUM_BASLIK + birlestir(KURULUM_SIRA))
