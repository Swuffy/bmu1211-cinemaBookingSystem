# -*- coding: utf-8 -*-
"""BMU1211 dönem projesi raporunu (.docx) üretir.

Girdi : docs/rapor-verileri/sorgu-sonuclari.json, sema-bilgisi.json, sql/parcalar, docs/sekiller, docs/ekran-goruntuleri
Çıktı : rapor/BMU1211_TakimNN_Rapor.docx

Kullanım: python tools/rapor_uret.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rapor_ortak import yeni_belge, icindekiler, Numaralayici
from rapor_veri import KOK, json_oku
import rapor_bolum_a as A
import rapor_bolum_b as B


def main():
    sema = json_oku("sema-bilgisi.json")
    sorgular = json_oku("sorgu-sonuclari.json")
    num = Numaralayici()

    doc = yeni_belge()
    A.kapak(doc)
    A.ozet(doc)
    icindekiler(doc)

    A.bolum_1(doc, num)
    A.bolum_2(doc, num)
    A.bolum_3(doc, num, sema)
    A.bolum_4(doc, num, sorgular)
    A.bolum_5(doc, num)
    B.bolum_6(doc, num)
    B.bolum_7(doc, num)
    B.bolum_8(doc, num)
    B.bolum_9(doc, num)
    B.bolum_10(doc, num)
    B.bolum_11(doc, num)
    B.bolum_12(doc, num)
    B.bolum_13(doc, num)
    B.kaynakca(doc)

    hedef_klasor = KOK / "rapor"
    hedef_klasor.mkdir(parents=True, exist_ok=True)
    hedef = hedef_klasor / "BMU1211_TakimNN_Rapor.docx"
    doc.save(str(hedef))
    print("yazildi:", hedef.relative_to(KOK))


if __name__ == "__main__":
    main()
