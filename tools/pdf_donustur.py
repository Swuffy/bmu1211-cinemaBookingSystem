# -*- coding: utf-8 -*-
"""Word/PowerPoint (COM) ile .docx/.pptx dosyalarını PDF'e dönüştürür.

Kullanım: python tools/pdf_donustur.py <dosya.docx|dosya.pptx> [...]
Word varsa içindekiler tablosu ve alanlar PDF'ten önce güncellenir.
"""
import sys
from pathlib import Path


def word_pdf(kaynak: Path, hedef: Path):
    import win32com.client  # type: ignore
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        belge = word.Documents.Open(str(kaynak.resolve()), ReadOnly=False, AddToRecentFiles=False)
        try:
            belge.Fields.Update()
            for i in range(1, belge.TablesOfContents.Count + 1):
                belge.TablesOfContents(i).Update()
            for i in range(1, belge.Tables.Count + 1):
                try:
                    belge.Tables(i).AutoFitBehavior(1)
                except Exception:
                    pass
            # 17 = wdExportFormatPDF
            belge.ExportAsFixedFormat(OutputFileName=str(hedef.resolve()), ExportFormat=17,
                                      OpenAfterExport=False, OptimizeFor=0,
                                      CreateBookmarks=1, DocStructureTags=True)
        finally:
            belge.Close(SaveChanges=-1)
    finally:
        word.Quit()


def powerpoint_pdf(kaynak: Path, hedef: Path):
    import win32com.client  # type: ignore
    uygulama = win32com.client.DispatchEx("PowerPoint.Application")
    try:
        sunum = uygulama.Presentations.Open(str(kaynak.resolve()), ReadOnly=True,
                                            Untitled=False, WithWindow=False)
        try:
            # 32 = ppSaveAsPDF
            sunum.SaveAs(str(hedef.resolve()), 32)
        finally:
            sunum.Close()
    finally:
        uygulama.Quit()


def main():
    if len(sys.argv) < 2:
        print("Kullanım: python tools/pdf_donustur.py <dosya.docx|dosya.pptx> [...]")
        return 1
    for arg in sys.argv[1:]:
        kaynak = Path(arg)
        hedef = kaynak.with_suffix(".pdf")
        if kaynak.suffix.lower() == ".docx":
            word_pdf(kaynak, hedef)
        elif kaynak.suffix.lower() == ".pptx":
            powerpoint_pdf(kaynak, hedef)
        else:
            print("atlandı (desteklenmeyen tür):", kaynak)
            continue
        print("yazildi:", hedef, f"({hedef.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
