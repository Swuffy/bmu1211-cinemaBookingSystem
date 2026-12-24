# -*- coding: utf-8 -*-
"""Rapor bölümleri: 6–13. bölümler, kaynakça."""
from rapor_ortak import (
    baslik, alt_baslik, paragraf, madde, kod, tablo, sekil,
    _font, _paragraf_ayari,
)
from rapor_veri import DOKULAR, sql_blok

SEKIL = DOKULAR / "sekiller"
EKRAN = DOKULAR / "ekran-goruntuleri"


# ---------------------------------------------------------------------------
# 6. GÖRÜNÜMLER, İNDEKSLER, FONKSİYONLAR, YORDAMLAR, TETİKLEYİCİLER
# ---------------------------------------------------------------------------

def bolum_6(doc, num):
    num.yeni_bolum(6)
    baslik(doc, "6. GÖRÜNÜMLER, İNDEKSLER, FONKSİYONLAR, YORDAMLAR VE TETİKLEYİCİLER")
    paragraf(doc,
             "Bu bölümde veritabanının programlanabilir nesneleri tanıtılmıştır: sorguları sadeleştiren "
             "görünümler, sorgu performansını artıran indeksler, hesaplama yapan fonksiyonlar, iş kurallarını "
             "tek noktadan uygulayan saklı yordamlar ve veritabanı bütünlüğünü doğrudan `INSERT`/`UPDATE` "
             "işlemlerine karşı da koruyan tetikleyiciler.")

    # --- 6.1 Görünümler -----------------------------------------------------
    alt_baslik(doc, "6.1 Görünümler")
    paragraf(doc,
             "Beş görünüm tanımlanmıştır. Görünümler karmaşık birleştirmeleri ve alt sorguları tek bir sanal "
             "tablo gibi sunar; hem raporlama sorgularını hem de uygulamanın API uç noktalarını besler. "
             "Raporlama rolü yalnızca görünümleri okuyabildiği için hassas tablo sütunlarına (ör. müşteri "
             "iletişim bilgileri) erişemez.")
    tablo(doc, num.tablo("Görünümler ve kullanım amaçları"),
          ["Görünüm", "İçerik", "Kullanıldığı yer"],
          [
              ["`vw_SeansProgrami`", "Seans + film + salon; bitiş zamanı, kapasite, satılan ve boş koltuk sayısı", "`GET /api/seanslar`, gişe rolü, `usp_SeansEkle` testi"],
              ["`vw_FilmKadrosu`", "Film–oyuncu–rol listesi (M:N birleştirme)", "`GET /api/filmler`, gişe ve raporlama rolleri"],
              ["`vw_FilmOzet`", "Film bilgileri + `STRING_AGG` ile tür listesi + oyuncu ve seans sayıları", "`GET /api/filmler` (film kartları)"],
              ["`vw_SalonDoluluk`", "Seans bazında kapasite, satılan, boş ve doluluk yüzdesi", "`GET /api/raporlar` (doluluk tablosu)"],
              ["`vw_GunlukCiro`", "Günlük bilet sayısı, ciro ve farklı müşteri sayısı", "`GET /api/raporlar`, raporlama rolü"],
          ],
          genislikler=[3.2, 6.8, 6.0], hizalar=["sol", "sol", "sol"], punto=8.5)
    for view, aciklama in (
        ("vw_SeansProgrami", "Seans programı görünümü; kapasite ve doluluk alt sorgularla hesaplanır."),
        ("vw_FilmKadrosu", "Film kadrosu görünümü; iki M:N ara tablosunu birleştirir."),
        ("vw_FilmOzet", "Film özeti görünümü; türleri `STRING_AGG` ile tek metinde toplar."),
        ("vw_SalonDoluluk", "Salon doluluk görünümü; `LEFT JOIN` ile satılmayan koltuklar da sayılır."),
        ("vw_GunlukCiro", "Günlük ciro görünümü; `CAST` ile tarih kısmına göre gruplar."),
    ):
        kod(doc, sql_blok("05a_gorunumler_indeksler.sql", f"CREATE VIEW dbo.{view}"),
            etiket=num.kod(aciklama))

    # --- 6.2 İndeksler ------------------------------------------------------
    alt_baslik(doc, "6.2 İndeksler")
    paragraf(doc,
             "Birincil anahtar ve benzersizlik kısıtlarının oluşturduğu indeksler dışında, sık kullanılan üç "
             "sorgu deseni için `INCLUDE` sütunlarıyla kapsayan (covering) indeksler tanımlanmıştır. Amaç, "
             "tabloya geri dönüş (key lookup) yapmadan yalnızca indeks üzerinden yanıt üretmektir.")
    tablo(doc, num.tablo("Tanımlanan indeksler"),
          ["İndeks", "Tablo ve sütunlar", "Gerekçe"],
          [
              ["`IX_SEANS_BaslangicZamani`", "`SEANS (BaslangicZamani) INCLUDE (FilmNo, SalonNo)`", "Yaklaşan seansların tarih aralığına göre filtrelenmesi (S1, `vw_SeansProgrami`)"],
              ["`IX_BILET_MusteriNo`", "`BILET (MusteriNo) INCLUDE (SeansNo, TarifeNo, BirimFiyat)`", "Müşteri bilet geçmişi (`usp_MusteriBiletleri`) ve müşteri bazlı raporlar"],
              ["`IX_BILET_TarifeNo`", "`BILET (TarifeNo) INCLUDE (BirimFiyat)`", "Tarife bazında satış ve ciro raporları (S8)"],
          ],
          genislikler=[4.2, 5.8, 6.0], hizalar=["sol", "sol", "sol"], punto=8.5)
    kod(doc, "\nGO\n\n".join([
        sql_blok("05a_gorunumler_indeksler.sql", "CREATE INDEX IX_SEANS_BaslangicZamani"),
        sql_blok("05a_gorunumler_indeksler.sql", "CREATE INDEX IX_BILET_MusteriNo"),
        sql_blok("05a_gorunumler_indeksler.sql", "CREATE INDEX IX_BILET_TarifeNo"),
    ]), etiket=num.kod("İndeks tanımları"))
    paragraf(doc,
             "Güncelleme maliyetini artırmamak için yalnızca gerçekten kullanılan sütunlar indekslenmiş; her "
             "sütun için ayrı indeks oluşturulmamıştır. `BILET` üzerindeki benzersizlik kısıtı da `(SeansNo, "
             "KoltukNo)` üzerinde otomatik bir indeks oluşturarak koltuk çakışması denetimini hızlandırır.")

    # --- 6.3 Fonksiyonlar ---------------------------------------------------
    alt_baslik(doc, "6.3 Fonksiyonlar")
    paragraf(doc,
             "Biri skaler, biri satır kümeli (inline tablo değerli) olmak üzere iki kullanıcı tanımlı fonksiyon "
             "yazılmıştır. Skaler fonksiyon bir seansın bitiş zamanını hesaplar; tablo değerli fonksiyon ise "
             "verilen seansta satılmamış koltukları sanal bir tablo olarak döndürür.")
    tablo(doc, num.tablo("Kullanıcı tanımlı fonksiyonlar"),
          ["Fonksiyon", "Tür", "Parametre", "Dönüş / Amaç"],
          [
              ["`fn_SeansBitisZamani`", "Skaler (`RETURNS datetime2(0)`)", "`@SeansNo int`", "Seansın başlangıcına filmin süresini ekleyerek bitiş zamanını döndürür"],
              ["`fn_SeansBosKoltuklar`", "Inline tablo değerli (`RETURNS TABLE`)", "`@SeansNo int`", "Seansın salonundaki, `BILET`'te kaydı olmayan koltukları döndürür (`NOT EXISTS`)"],
          ],
          genislikler=[4.2, 4.0, 2.6, 5.2], hizalar=["sol", "sol", "sol", "sol"], punto=8.5)
    kod(doc, sql_blok("06a_yordamlar_nesneler.sql", "CREATE FUNCTION dbo.fn_SeansBitisZamani"),
        etiket=num.kod("Skaler fonksiyon: fn_SeansBitisZamani"))
    kod(doc, sql_blok("06a_yordamlar_nesneler.sql", "CREATE FUNCTION dbo.fn_SeansBosKoltuklar"),
        etiket=num.kod("Tablo değerli fonksiyon: fn_SeansBosKoltuklar"))

    # --- 6.4 Saklı yordamlar ------------------------------------------------
    alt_baslik(doc, "6.4 Saklı Yordamlar")
    paragraf(doc,
             "Veritabanındaki tüm yazma işlemleri saklı yordamlar üzerinden yapılır. Yordamlar giriş "
             "doğrulaması yapar, iş kurallarını denetler, işlemi `BEGIN TRANSACTION` içinde gerçekleştirir ve "
             "hataları `THROW` ile anlamlı hata numaraları ve Türkçe mesajlarla bildirir. Tablo 6.4'te beş "
             "yordamın görevleri özetlenmiştir.")
    tablo(doc, num.tablo("Saklı yordamlar"),
          ["Yordam", "Parametreler", "Görevi", "Hata kodları"],
          [
              ["`usp_SeansEkle`", "`@FilmNo`, `@SalonNo`, `@BaslangicZamani`, `@YeniSeansNo OUTPUT`", "Gelecekteki, aynı salonda çakışmayan yeni seans ekler; yeni seans numarasını `OUTPUT` ile döndürür", "51001–51004"],
              ["`usp_BiletSat`", "`@SeansNo`, `@KoltukNo`, `@MusteriNo`, `@TarifeNo`", "Fiyatı `TARIFE`'den alır; seans, müşteri, tarife, koltuk, salon uyumu, başlamamış olma ve koltuk doluluk denetimlerini yapar; bileti ekler", "52001–52007"],
              ["`usp_BiletIptal`", "`@BiletNo`", "Başlamamış seansın biletini siler; denetim kaydı tetikleyiciyle yazılır", "53001, 53002"],
              ["`usp_MusteriEkle`", "`@Ad`, `@Soyad`, `@Eposta`, `@Telefon`", "E-posta benzersizliğini denetleyerek yeni müşteri ekler ve numarasını döndürür", "54001"],
              ["`usp_MusteriBiletleri`", "`@MusteriNo`", "Bir müşterinin biletlerini film, salon, koltuk ve tarife bilgileriyle listeler", "–"],
          ],
          genislikler=[3.2, 3.8, 6.5, 2.5], hizalar=["sol", "sol", "sol", "sol"], punto=8)
    paragraf(doc,
             "En kritik yordam olan `usp_BiletSat` aşağıda tam olarak verilmiştir. Yordam içindeki `TRY/CATCH` "
             "bloğu, benzersizlik kısıtından kaynaklanan 2601/2627 numaralı hataları yakalayıp kullanıcıya 52007 "
             "numaralı anlaşılır mesajı döndürür. `SET XACT_ABORT ON` sayesinde herhangi bir çalışma zamanı "
             "hatasında açık işlem otomatik olarak geri alınır. Yordamın ürettiği hata numaraları Tablo 6.5'te "
             "listelenmiştir.")
    kod(doc, sql_blok("06a_yordamlar_nesneler.sql", "CREATE PROCEDURE dbo.usp_BiletSat"),
        etiket=num.kod("usp_BiletSat saklı yordamı"))
    tablo(doc, num.tablo("usp_BiletSat hata kodları ve mesajları"),
          ["Kod", "Durum", "Mesaj"],
          [
              ["52001", "Seans bulunamadı", "Seans bulunamadı."],
              ["52002", "Müşteri bulunamadı", "Müşteri bulunamadı."],
              ["52003", "Tarife bulunamadı", "Tarife bulunamadı."],
              ["52004", "Koltuk bulunamadı", "Koltuk bulunamadı."],
              ["52005", "Seans başlamış/geçmiş", "Başlamış veya geçmiş bir seansa bilet satılamaz."],
              ["52006", "Koltuk başka salona ait", "Seçilen koltuk bu seansın salonuna ait değil."],
              ["52007", "Koltuk zaten satılmış", "Bu koltuk bu seans için zaten satılmış."],
          ],
          genislikler=[1.5, 4.6, 9.9], hizalar=["orta", "sol", "sol"], punto=9)

    # --- 6.5 Tetikleyiciler -------------------------------------------------
    alt_baslik(doc, "6.5 Tetikleyiciler")
    paragraf(doc,
             "Üç `AFTER` tetikleyici tanımlanmıştır. Tetikleyiciler, kuralları yalnızca saklı yordamlar üzerinden "
             "değil doğrudan tablo üzerinden yapılan `INSERT`, `UPDATE` ve `DELETE` işlemlerinde de uygular. "
             "Böylece uygulama dışından (örneğin SSMS'ten) yapılan hatalı bir işlem de engellenir.")
    tablo(doc, num.tablo("Tetikleyiciler"),
          ["Tetikleyici", "Tablo", "Olay", "Görevi", "Hata"],
          [
              ["`TR_BILET_KuralKontrol`", "`BILET`", "AFTER INSERT, UPDATE", "Koltuk–salon uyumu, birim fiyat–tarife eşitliği ve başlamamış seans koşulunu denetler (IK2, IK3, IK6)", "51010–51012"],
              ["`TR_BILET_HareketKaydi`", "`BILET`", "AFTER INSERT, UPDATE, DELETE", "Her eklemeyi `SATIS`, güncellemeyi `GUNCELLE`, silmeyi `IPTAL` olarak `BILET_HAREKET`'e yazar (IK8)", "–"],
              ["`TR_SEANS_Cakisma`", "`SEANS`", "AFTER INSERT, UPDATE", "Aynı salonda zaman aralıkları çakışan iki seansı engeller (IK5)", "51020"],
          ],
          genislikler=[3.6, 1.9, 2.9, 6.1, 1.5], hizalar=["sol", "sol", "sol", "sol", "orta"], punto=8.5)
    paragraf(doc,
             "`TR_BILET_HareketKaydi` tetikleyicisi, birden çok satırı etkileyen işlemlerde bile `inserted` ve "
             "`deleted` sanal tablolarını satır bazında birleştirdiği için küme tabanlı çalışır. Güncelleme "
             "işleminde `inserted` ile eşleşen `deleted` satırı varsa `GUNCELLE`, silme işleminde yalnızca "
             "`deleted` içinde bulunan satırlar için `IPTAL` kaydı üretir. Denetim tablosunda bilet numarası "
             "dışında seans, koltuk, müşteri, tarife ve fiyat bilgileri de anlık kopya olarak tutulur; böylece "
             "bilet ve ilgili kayıtları silinse bile geçmiş tam olarak okunabilir.")
    kod(doc, sql_blok("06a_yordamlar_nesneler.sql", "CREATE TRIGGER dbo.TR_BILET_KuralKontrol"),
        etiket=num.kod("TR_BILET_KuralKontrol tetikleyicisi"))
    kod(doc, sql_blok("06a_yordamlar_nesneler.sql", "CREATE TRIGGER dbo.TR_BILET_HareketKaydi"),
        etiket=num.kod("TR_BILET_HareketKaydi (denetim) tetikleyicisi"))
    paragraf(doc,
             "`TR_SEANS_Cakisma` tetikleyicisi, yeni eklenen veya güncellenen seansın `[Baslangic, Bitis)` aralığının "
             "aynı salondaki diğer seansların aralığıyla kesişip kesişmediğini iki taraflı eşitsizlikle denetler: "
             "`yeni.Baslangic < eski.Bitis AND eski.Baslangic < yeni.Bitis`. Aralıklar yarı açık olduğundan bir "
             "seansın bittiği dakikada başlayan yeni seans çakışma sayılmaz.")

    # --- 6.6 Örnek çalıştırmalar -------------------------------------------
    alt_baslik(doc, "6.6 Örnek Çalıştırmalar ve Kural İhlali Sınamaları")
    paragraf(doc,
             "Betiğin 6b bölümünde fonksiyon, yordam ve tetikleyiciler gerçek senaryolarla çalıştırılmış; bir "
             "kısmı bilinçli olarak hatalı denemelerden oluşan 16 sınama `TRY/CATCH` içinde yapılmıştır. Hatalı "
             "denemeler betiği durdurmaz; SQL Server'ın döndürdüğü hata numarası ve mesajı `PRINT` ile yazdırılır. "
             "Tablo 6.7'de başarılı işlemler, Tablo 6.8'de beklenen hatalar özetlenmiştir.")
    tablo(doc, num.tablo("Başarılı örnek çalıştırmalar (6b.1 – 6b.11)"),
          ["No", "Çalıştırma", "Beklenen sonuç", "Gerçekleşen"],
          [
              ["6b.1", "`fn_SeansBitisZamani(1)`", "Seans 1'in bitiş zamanı", "25.12.2026 12:58 (11:00 + 118 dk)"],
              ["6b.2", "`fn_SeansBosKoltuklar(25)`", "Seans 25'in boş koltukları", "Boş koltuk sayısı ve ilk 5 koltuk listelendi"],
              ["6b.3", "`usp_SeansEkle` (Film 11, Salon 2, 5 gün sonra 19:00)", "Yeni seans eklenir, `OUTPUT` numara döndürür", "Seans 41 eklendi (PROGRAMDA İLK KEZ: Ege'de Bir Yaz)"],
              ["6b.5", "`usp_BiletSat` (Seans 25, koltuk 1-1, müşteri 15, Öğrenci)", "Bilet satılır, `SATIS` hareketi yazılır", "Bilet eklendi; `BILET_HAREKET`'te `SATIS` görüldü"],
              ["6b.8", "`usp_BiletIptal` (6b.5'te satılan bilet)", "Bilet silinir, `IPTAL` hareketi yazılır", "Bilet silindi; aynı bilet için `SATIS` ve `IPTAL` hareketleri listelendi"],
              ["6b.10", "`usp_MusteriEkle` (Ece Yalçın)", "Yeni müşteri eklenir", "MusteriNo 16 ile kayıt açıldı"],
              ["6b.11", "`usp_MusteriBiletleri(1)`", "Müşteri 1'in biletleri", "Film, salon, koltuk, tarife ve fiyat bilgileriyle listelendi"],
          ],
          genislikler=[1.2, 5.0, 4.4, 5.4], hizalar=["orta", "sol", "sol", "sol"], punto=8.5)

    tablo(doc, num.tablo("Beklenen hatalar ve kural ihlali sınamaları"),
          ["No", "Sınama", "Beklenen", "Sonuç"],
          [
              ["6b.4", "Çakışan seansa `usp_SeansEkle` (19:15)", "51004", "Yakalandı: bu salonda seçilen zaman aralığında başka bir seans bulunmaktadır."],
              ["6b.6", "Aynı koltuğu ikinci kez `usp_BiletSat`", "52007", "Yakalandı: bu koltuk bu seans için zaten satılmış."],
              ["6b.7", "Başka salondan koltukla `usp_BiletSat`", "52006", "Yakalandı: seçilen koltuk bu seansın salonuna ait değil."],
              ["6b.9", "Olmayan bileti `usp_BiletIptal` (`@BiletNo = -1`)", "53001", "Yakalandı: bilet bulunamadı."],
              ["6b.10b", "Aynı e-posta ile ikinci `usp_MusteriEkle`", "54001", "Yakalandı: bu e-posta adresiyle kayıtlı bir müşteri zaten var."],
              ["6c.1", "`CK_FILM_Sure`: süre 0", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.2", "`CK_FILM_YasSiniri`: yaş sınırı 7", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.3", "`CK_TARIFE_Fiyat`: fiyat −10,00", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.4", "`CK_MUSTERI_Telefon`: telefon `12345`", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.5", "`UQ_MUSTERI_Eposta`: kayıtlı e-posta", "2627", "Benzersizlik kısıtı ihlali yakalandı."],
              ["6c.6", "`CK_KOLTUK_Konum`: sıra numarası 0", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.7", "`UQ_BILET_Seans_Koltuk`: dolu koltuğa ikinci bilet", "2627", "Benzersizlik kısıtı ihlali yakalandı."],
              ["6c.8", "`CK_BILET_BirimFiyat`: birim fiyat −5,00", "547", "`CHECK` kısıtı ihlali yakalandı."],
              ["6c.9", "`TR_BILET_KuralKontrol`: başka salonun koltuğu (doğrudan `INSERT`)", "51010", "Tetikleyici hatası yakalandı."],
              ["6c.10", "`TR_BILET_KuralKontrol`: tarife fiyatından farklı birim fiyat (doğrudan `INSERT`)", "51011", "Tetikleyici hatası yakalandı."],
              ["6c.11", "`TR_SEANS_Cakisma`: aynı salonda çakışan seans (doğrudan `INSERT`)", "51020", "Tetikleyici hatası yakalandı."],
          ],
          genislikler=[1.2, 5.6, 1.5, 7.7], hizalar=["orta", "sol", "orta", "sol"], punto=8)
    paragraf(doc,
             "Sınamalardan 6c.7, `UNIQUE (SeansNo, KoltukNo)` kısıtının çakışan bilet satışını yordam devre dışı "
             "bırakılsa bile engellediğini; 6c.9–6c.11 ise tetikleyicilerin doğrudan tablo işlemlerinde de iş "
             "kurallarını koruduğunu göstermektedir. 6c.12'de sınama sonrası `BILET` ve `BILET_HAREKET` satır "
             "sayıları karşılaştırılmıştır: silinen biletler tabloda görünmezken denetim tablosunda `IPTAL` "
             "kayıtları kalmıştır.")


# ---------------------------------------------------------------------------
# 7. GÜVENLİK
# ---------------------------------------------------------------------------

def bolum_7(doc, num):
    num.yeni_bolum(7)
    baslik(doc, "7. GÜVENLİK: ROLLER, KULLANICILAR VE YETKİLER")
    paragraf(doc,
             "Veritabanı güvenliği en az yetki ilkesine göre tasarlanmıştır: her kullanıcı yalnızca görevinin "
             "gerektirdiği nesnelere ve işlemlere erişir. Önce üç sunucu oturumu (`LOGIN`) ve bu oturumlara bağlı "
             "üç veritabanı kullanıcısı (`USER`) oluşturulmuş, ardından her kullanıcı ilgili role eklenmiştir. "
             "Yetkiler tablo yerine rol düzeyinde verildiğinden yeni bir gişe görevlisi eklendiğinde yalnızca "
             "rolüne eklenmesi yeterlidir.")

    alt_baslik(doc, "7.1 Roller, Kullanıcılar ve Parolalar")
    tablo(doc, num.tablo("Roller ve kullanıcılar"),
          ["Rol", "Kullanıcı (LOGIN / USER)", "Parola (demo)", "Görünen görev"],
          [
              ["`rol_Yonetici`", "`yonetici_kullanici`", "`Yonet.2026!Guclu`", "Tam yetkili yönetici: şema üzerinde tüm DML ve yordamlar"],
              ["`rol_GiseGorevlisi`", "`gise_kullanici`", "`Gise.2026!Guclu`", "Gişe görevlisi: okuma + yordamlarla bilet satışı/iptali"],
              ["`rol_Raporlama`", "`rapor_kullanici`", "`Rapor.2026!Guclu`", "Raporlama: yalnızca görünümleri okur"],
          ],
          genislikler=[3.1, 3.9, 3.5, 5.5], hizalar=["sol", "sol", "sol", "sol"], punto=9)
    paragraf(doc,
             "Parolalar betikte açık metin olarak bir tabloda saklanmaz; SQL Server `CREATE LOGIN` ifadesini "
             "kendisi özetleyerek (hash) saklar. Parolalar yalnızca proje demosu içindir; `CHECK_POLICY = OFF` "
             "yalnızca sınıf ortamında parola karmaşıklığı kurallarına takılmamak için kullanılmıştır. Gerçek "
             "kurulumda güçlü parolalar kullanılmalı ve örnek parolalar değiştirilmelidir.")

    alt_baslik(doc, "7.2 Yetki Matrisi")
    paragraf(doc,
             "Tablo 7.2'de rollerin tablo ve görünümler üzerindeki yetkileri özetlenmiştir. `DENY` ifadeleri "
             "`GRANT` ifadelerinden önce uygulanır; böylece bir kullanıcı birden fazla rolde olsa bile açıkça "
             "yasaklanan işlemi yapamaz.")
    tablo(doc, num.tablo("Rollerin yetkileri"),
          ["Rol", "GRANT (izin verilenler)", "DENY (açıkça yasaklananlar)"],
          [
              ["`rol_Yonetici`", "`SELECT, INSERT, UPDATE, DELETE ON SCHEMA::dbo`; `EXECUTE ON SCHEMA::dbo`", "–"],
              ["`rol_GiseGorevlisi`", "`SELECT` on `FILM, TUR, OYUNCU, FILM_TUR, FILM_OYUNCU, SALON, KOLTUK, SEANS, TARIFE, MUSTERI, BILET` ve `vw_SeansProgrami, vw_FilmOzet, vw_FilmKadrosu, vw_SalonDoluluk`; `SELECT` on `fn_SeansBosKoltuklar`; `EXECUTE` on `usp_BiletSat, usp_BiletIptal, usp_MusteriEkle, usp_MusteriBiletleri`", "`INSERT, UPDATE, DELETE` on `BILET`; `SELECT` on `BILET_HAREKET`; `UPDATE, DELETE` on `TARIFE`; `INSERT, UPDATE, DELETE` on `SEANS`"],
              ["`rol_Raporlama`", "`SELECT` on `vw_SeansProgrami, vw_FilmKadrosu, vw_FilmOzet, vw_SalonDoluluk, vw_GunlukCiro`", "`SELECT` on `MUSTERI, BILET, BILET_HAREKET`"],
          ],
          genislikler=[3.0, 7.6, 5.4], hizalar=["sol", "sol", "sol"], punto=8.5)
    paragraf(doc,
             "Gişe görevlisinin `BILET` tablosunu okuyabilmesi (koltuk haritasında dolu koltukları görmek için) "
             "ancak doğrudan yazamaması, bilet satışı ve iptalinin yalnızca `usp_BiletSat` ve `usp_BiletIptal` "
             "yordamları üzerinden yapılmasını zorunlu kılar. Böylece fiyat, salon uyumu ve seans zamanı gibi iş "
             "kuralları atlatılamaz. Raporlama rolünün müşteri tablosuna erişememesi, raporların kişisel veri "
             "içermeden üretilmesini sağlar.")
    kod(doc, sql_blok("07a_guvenlik.sql", "GRANT EXECUTE ON dbo.usp_BiletSat"),
        etiket=num.kod("Gişe görevlisi rolüne yordam ve görünüm yetkileri"))
    kod(doc, sql_blok("07a_guvenlik.sql", "DENY INSERT, UPDATE, DELETE ON dbo.BILET         TO rol_GiseGorevlisi"),
        etiket=num.kod("Gişe görevlisi için DENY (açıkça yasaklama) ifadeleri"))

    alt_baslik(doc, "7.3 Yetki Sınamaları")
    paragraf(doc,
             "Yetkilerin gerçekten çalıştığını kanıtlamak için betikte `EXECUTE AS USER` ile kullanıcı taklit "
             "edilir; izin verilen işlemlerin başarılı olduğu, yasaklanan işlemlerin ise SQL Server'ın 229 numaralı "
             "yetki hatasıyla reddedildiği `TRY/CATCH` içinde gösterilir. İşlem sonunda `REVERT` ile özgün "
             "bağlama dönülür.")
    kod(doc, sql_blok("07a_guvenlik.sql", "EXECUTE AS USER = N'rapor_kullanici'"),
        etiket=num.kod("rapor_kullanici yetki sınaması"))
    tablo(doc, num.tablo("Yetki sınamalarının sonuçları"),
          ["Kullanıcı", "Denenen işlem", "Beklenen sonuç", "Gerçekleşen"],
          [
              ["`rapor_kullanici`", "`SELECT TOP (3) ... FROM vw_GunlukCiro`", "Başarılı (GRANT SELECT)", "Günlük ciro satırları döndü"],
              ["`rapor_kullanici`", "`SELECT COUNT(*) FROM MUSTERI`", "Hata 229 (DENY SELECT)", "Beklenen hata 229 yakalandı"],
              ["`gise_kullanici`", "`DELETE FROM BILET WHERE BiletNo = 1`", "Hata 229 (DENY DELETE)", "Beklenen hata 229 yakalandı"],
              ["`gise_kullanici`", "`SELECT TOP (1) * FROM BILET_HAREKET`", "Hata 229 (DENY SELECT)", "Beklenen hata 229 yakalandı"],
              ["`gise_kullanici`", "`EXEC usp_BiletSat` (Seans 26, koltuk 1-1, müşteri 15, Tam)", "Başarılı (GRANT EXECUTE)", "Bilet 109 satıldı; `SATIS` hareketi yazıldı"],
              ["`yonetici_kullanici`", "`UPDATE MUSTERI SET Telefon = ... WHERE MusteriNo = 3`", "Başarılı (tam yetki)", "Telefon 05001112203 değerine döndürüldü"],
          ],
          genislikler=[3.0, 5.6, 3.4, 4.0], hizalar=["sol", "sol", "sol", "sol"], punto=8.5)


# ---------------------------------------------------------------------------
# 8. İŞLEM YÖNETİMİ
# ---------------------------------------------------------------------------

def bolum_8(doc, num):
    num.yeni_bolum(8)
    baslik(doc, "8. İŞLEM YÖNETİMİ (COMMIT / ROLLBACK)")
    paragraf(doc,
             "Bilet satışı gibi birden çok satırı etkileyen işlemlerin ya tamamen gerçekleşmesi ya da hiç "
             "gerçekleşmemesi gerekir (atomicity). Örneğin bir müşteri aynı seansta iki koltuk birden alırken "
             "ikinci koltuk başkası tarafından satılmışsa, ilk koltuğun bileti de iptal edilmelidir. Betiğin "
             "7b bölümünde bu durum iki senaryoyla gösterilmiştir: `COMMIT` ile başarıyla tamamlanan işlem ve "
             "`ROLLBACK` ile geri alınan işlem.")
    tablo(doc, num.tablo("İşlem yönetimi senaryoları"),
          ["Senaryo", "Adımlar", "Beklenen sonuç"],
          [
              ["7b.1 COMMIT", "Seans 24'te (1,1) ve (1,2) koltukları aynı müşteri (15) için tek işlemde satılır", "İki bilet de kalıcı olarak yazılır (`COMMIT`); iki `SATIS` hareketi oluşur"],
              ["7b.2 ROLLBACK", "Seans 24'te boş olan (1,3) satılır, ardından dolu olan (3,3) satılmaya çalışılır; hata 52007 oluşur", "İkinci satış başarısız olur; `ROLLBACK` ile ilk bilet de geri alınır; (1,3)'te kalan bilet sayısı 0'dır"],
          ],
          genislikler=[2.8, 7.2, 6.0], hizalar=["sol", "sol", "sol"], punto=9)

    alt_baslik(doc, "8.1 COMMIT: İki Biletin Tek İşlemde Satılması")
    kod(doc, sql_blok("07b_islem_yonetimi.sql", "7b.1 COMMIT"),
        etiket=num.kod("Birden çok biletin tek işlemde satılması (COMMIT)"))
    paragraf(doc,
             "İki `usp_BiletSat` çağrısı aynı dış işlem içinde çalışır. Yordamların içindeki `BEGIN TRANSACTION` "
             "ifadeleri iç içe işlem (nested transaction) oluşturur; asıl kalıcılık en dıştaki `COMMIT "
             "TRANSACTION` ile sağlanır. Her iki koltuk da boş olduğundan işlem başarıyla tamamlanır ve sonuç "
             "sorgusu iki bileti de (1, 1) ve (1, 2) numaralı koltuklarda listeler.")

    alt_baslik(doc, "8.2 ROLLBACK: Hata Durumunda İşlemin Geri Alınması")
    kod(doc, sql_blok("07b_islem_yonetimi.sql", "7b.2 ROLLBACK"),
        etiket=num.kod("İkinci bilet hata verince ilk biletin geri alınması (ROLLBACK)"))
    paragraf(doc,
             "İlk satış başarılı olduğu hâlde ikinci satışta `usp_BiletSat` 52007 numaralı hatayı fırlatır. "
             "Yordamın `CATCH` bloğu iç işlemi geri alır; `SET XACT_ABORT ON` nedeniyle dış işlem de geri "
             "alınamaz (uncommittable) duruma gelir. Dış `CATCH` bloğu `@@TRANCOUNT > 0` koşuluyla `ROLLBACK "
             "TRANSACTION` çalıştırır ve ilk bilet de geri alınır. Sonuçta yapılan kontrol sorgusu `KalanBiletSayisi` "
             "olarak 0 döndürür: hata sonrası ne (1,3) ne de (3,3) koltuğunda bilet kalmıştır. Bu davranış, "
             "uygulamadaki `POST /api/biletler` uç noktasının çoklu koltuk satışında da aynen kullanılır.")
    tablo(doc, num.tablo("COMMIT ve ROLLBACK karşılaştırması"),
          ["Ölçüt", "COMMIT (7b.1)", "ROLLBACK (7b.2)"],
          [
              ["Başlangıç işlemi", "`BEGIN TRANSACTION`", "`BEGIN TRANSACTION`"],
              ["Yapılan satış denemesi", "2 başarılı", "1 başarılı, 1 hatalı (52007)"],
              ["Sonuç", "`COMMIT TRANSACTION`", "`CATCH` içinde `ROLLBACK TRANSACTION`"],
              ["Veritabanındaki etki", "İki bilet kalıcı", "Hiç bilet kalmaz; denetim kayıtları da geri alınır"],
              ["Kontrol sorgusu", "İki koltuk da dolu", "`KalanBiletSayisi = 0`"],
          ],
          genislikler=[4.4, 5.6, 6.0], hizalar=["sol", "sol", "sol"], punto=9)


# ---------------------------------------------------------------------------
# 9. YEDEKLEME VE GERİ YÜKLEME
# ---------------------------------------------------------------------------

def bolum_9(doc, num):
    num.yeni_bolum(9)
    baslik(doc, "9. YEDEKLEME VE GERİ YÜKLEME")
    paragraf(doc,
             "Betiğin son bölümünde `SinemaDB` veritabanının tam yedeği alınır, yedeğin okunabilirliği doğrulanır "
             "ve veritabanı bu yedekten geri yüklenir. Yedek dosyasının yolu sabit kodlanmamıştır: sunucunun "
             "varsayılan yedek klasörü (`SERVERPROPERTY('InstanceDefaultBackupPath')`) kullanılır; bu değer boşsa "
             "veritabanı veri dosyasının bulunduğu klasör (`sys.master_files`) seçilir. Böylece betik farklı "
             "makinelerde ve farklı SQL Server sürümlerinde de çalışır.")
    kod(doc, sql_blok("07c_yedekleme.sql", "7c.1 Tam yedek alaniyor"),
        etiket=num.kod("Tam yedek alma ve doğrulama"))
    kod(doc, sql_blok("07c_yedekleme.sql", "7c.2 Yedekten geri yukleniyor"),
        etiket=num.kod("Yedekten geri yükleme (RESTORE DATABASE ... WITH REPLACE)"))
    tablo(doc, num.tablo("Yedekleme ve geri yükleme adımları"),
          ["Adım", "Komut / işlem", "Açıklama"],
          [
              ["1", "`BACKUP DATABASE SinemaDB TO DISK = @yedekYolu WITH INIT, FORMAT, NAME, DESCRIPTION`", "Mevcut yedek dosyasının üzerine yazılır (`INIT`), yeni medya kümesi oluşturulur (`FORMAT`), yedeğe ad ve açıklama eklenir"],
              ["2", "`RESTORE VERIFYONLY FROM DISK = @yedekYolu`", "Yedeğin bozuk olmadığı ve geri yüklenebilir olduğu doğrulanır"],
              ["3", "`ALTER DATABASE SinemaDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE`", "Geri yükleme sırasında veritabanına başka bağlantıların erişmesi engellenir"],
              ["4", "`RESTORE DATABASE SinemaDB FROM DISK = @yedekYolu WITH REPLACE`", "Veritabanı yedekten geri yüklenir; mevcut dosyaların üzerine yazılır"],
              ["5", "`ALTER DATABASE SinemaDB SET MULTI_USER`", "Veritabanı yeniden tüm kullanıcılara açılır"],
              ["6", "`SELECT COUNT(*) FROM dbo.BILET` ve `vw_GunlukCiro`", "Geri yükleme sonrası bilet sayısı ve günlük ciro kontrol edilir"],
          ],
          genislikler=[1.2, 7.2, 7.6], hizalar=["orta", "sol", "sol"], punto=8.5)
    paragraf(doc,
             "Geri yükleme sonrası kontrol sorgusu `BiletSayisi = 104` döndürmüştür; bu değer yedek alınmadan "
             "önceki bilet sayısıyla aynıdır. `vw_GunlukCiro` görünümünün ilk satırı da yedeklenen ciro verisini "
             "korumaktadır. Yedekleme bölümü her çalıştırmada aynı dosya adını kullandığından art arda çalıştırma "
             "için `INIT` seçeneği zorunludur; aksi hâlde SQL Server aynı dosyaya ikinci yedeği eklemek ister ve "
             "medya kümesi hatası verebilir.")
    paragraf(doc,
             "Tam yedek dışında üretim ortamında önerilen ek yöntemler şunlardır: günlük fark yedekleri "
             "(`BACKUP DATABASE ... WITH DIFFERENTIAL`), sık aralıklı işlem günlüğü yedekleri (`BACKUP LOG`) ve "
             "yedek dosyalarının farklı bir diskte veya bulutta saklanması. Bu projede tek betikle tekrar "
             "üretilebilir bir gösterim hedeflendiği için tam yedek yeterli görülmüştür.")


# ---------------------------------------------------------------------------
# 10. UYGULAMA
# ---------------------------------------------------------------------------

def bolum_10(doc, num):
    num.yeni_bolum(10)
    baslik(doc, "10. UYGULAMA: ARAYÜZ, REST API VE MASAÜSTÜ EXE")
    paragraf(doc,
             "Veritabanını son kullanıcı için anlamlı kılan, Node.js/Express ile yazılmış yerel sunucu ve Türkçe "
             "arayüzdür. Arayüz tek bir HTML sayfası olarak kurgulanmıştır; harici bir CSS/JS kütüphanesi veya CDN "
             "kullanılmaz, tüm dosyalar yerelden sunulur. Bu sayede internet bağlantısı olmayan laboratuvar "
             "bilgisayarlarında da sorunsuz çalışır. Şekil 10.1–10.7'de uygulamanın ekran görüntüleri yer alır.")

    alt_baslik(doc, "10.1 Arayüz Ekranları")
    paragraf(doc,
             "**Filmler ekranı (Şekil 10.1):** `vw_FilmOzet` ve `vw_FilmKadrosu` görünümlerinden beslenen film "
             "kartları; tür, süre, yaş sınırı, vizyon tarihi, tür etiketleri, oyuncu kadrosu ve film özetini "
             "gösterir. Üstteki arama kutusu ve tür filtresiyle filmler süzülebilir.")
    sekil(doc, EKRAN / "01-filmler.jpg", num.sekil("Filmler ekranı: film kartları, tür ve kadro bilgileri"), 14.2)

    paragraf(doc,
             "**Seans programı (Şekil 10.2):** `vw_SeansProgrami` görünümünden gelen yaklaşan seanslar gün ve "
             "tarihe göre gruplanır; her seans için film, salon, saat, kapasite ve kalan koltuk bilgisi gösterilir. "
             "Bir seansa tıklandığında bilet satışı ekranına geçilir.")
    sekil(doc, EKRAN / "02-seanslar.jpg", num.sekil("Seans programı ekranı"), 14.2)

    paragraf(doc,
             "**Bilet satışı (Şekil 10.3):** Seçilen seansın salon planı `KOLTUK` tablosundan çizilir. Koltuklar "
             "normal, VIP, engelli ve satılmış durumlarına göre renklendirilir; perde yönü ve sıra numaraları "
             "gösterilir. En fazla 10 koltuk seçilebilir. Her koltuğun tarifesi ayrı belirlenir; fiyat ve toplam "
             "anlık güncellenir. Kayıtlı müşteri aranabilir veya yeni müşteri eklenebilir. **Bileti Satın Al** "
             "düğmesi seçilen koltukların tamamını tek işlemde satar.")
    sekil(doc, EKRAN / "03-bilet-satisi.jpg", num.sekil("Bilet satışı: koltuk başına tarife, koltuk haritası ve müşteri seçimi"), 14.2)

    paragraf(doc,
             "**Biletler (Şekil 10.4):** Satılmış biletler film, salon, koltuk, müşteri, tarife ve fiyat "
             "bilgileriyle listelenir; arama kutusuyla müşteri, film veya bilet numarasına göre süzülebilir. "
             "Başlamamış seansların biletleri onay penceresinden sonra `usp_BiletIptal` ile iptal edilir; başlamış "
             "seansların biletlerinde iptal düğmesi pasiftir.")
    sekil(doc, EKRAN / "04-biletler.jpg", num.sekil("Biletler ekranı: bilet listesi ve iptal işlemleri"), 14.2)

    paragraf(doc,
             "**Raporlar (Şekil 10.5):** Anlık özet kartları (film, salon, seans, bilet sayısı ve toplam ciro), "
             "`vw_GunlukCiro` tablosu, tarife dağılımı, film bazında hasılat çubukları, `vw_SalonDoluluk` "
             "tablosundan en dolu seanslar ve `BILET_HAREKET` tablosundan son denetim hareketleri gösterilir.")
    sekil(doc, EKRAN / "05-raporlar.jpg", num.sekil("Raporlar ekranı: özet kartları ve grafikler"), 14.2)

    paragraf(doc,
             "**Salonlar (Şekil 10.6):** Film seçildiğinde yaklaşan seanslar salon ve başlangıç saatine göre "
             "dolu/boş koltuk sayıları ve yüzde dolulukla listelenir. Salon kartlarında kapasite `KOLTUK` "
             "tablosundan hesaplanır; koltuk tipi dağılımı ve görsel oturma planı da gösterilir.")
    sekil(doc, EKRAN / "06-salonlar.jpg", num.sekil("Salonlar ekranı: film seçimine göre seans dolulukları ve koltuk planları"), 14.2)

    paragraf(doc,
             "**Ayarlar (Şekil 10.7):** Veritabanı sunucusu, veritabanı adı, ODBC sürücüsü, kimlik doğrulama türü "
             "(Windows veya SQL Server) ve şifreli bağlantı seçeneği bu pencereden değiştirilebilir. **Kaydet ve "
             "Bağlan** düğmesi ayarları kalıcı olarak saklar ve bağlantıyı yeniden kurar. Parola, API yanıtlarında "
             "istemciye geri gönderilmez.")
    sekil(doc, EKRAN / "07-ayarlar.jpg", num.sekil("Bağlantı ayarları penceresi"), 12.5)

    alt_baslik(doc, "10.2 REST API Uç Noktaları")
    paragraf(doc,
             "Sunucu `server.js` içinde tanımlanan uç noktalar aracılığıyla arayüze JSON verisi sunar. İstek "
             "gövdeleri ve sorgu parametreleri doğrulanır; iş kuralı hataları `400`, bulunamayan kayıtlar `404`, "
             "veritabanı hazır değilse `503` HTTP koduyla ve `{ \"hata\": \"Türkçe mesaj\" }` biçiminde döner.")
    tablo(doc, num.tablo("REST API uç noktaları"),
          ["Yöntem", "Yol", "Açıklama"],
          [
              ["GET", "`/api/durum`", "Sunucu/veritabanı durumu ve parolasız bağlantı ayarları"],
              ["POST", "`/api/ayarlar`", "Bağlantı ayarlarını kaydeder ve yeniden bağlanır"],
              ["POST", "`/api/kurulum`", "`SinemaDB` yoksa oluşturur ve `app/sql/kurulum.sql` betiğini çalıştırır"],
              ["GET", "`/api/ozet`", "Film, salon, koltuk, seans, müşteri, bilet sayıları ve toplam ciro"],
              ["GET", "`/api/filmler`", "Filmler; türler ve oyuncu kadrosu dâhil (`vw_FilmOzet`, `vw_FilmKadrosu`)"],
              ["GET", "`/api/seanslar?filmNo=&tarih=`", "Yaklaşan seanslar (`vw_SeansProgrami`)"],
              ["GET", "`/api/seanslar/:id/koltuklar`", "Seans bilgisi ve koltuk haritası (`Satildi` bayrağıyla)"],
              ["GET", "`/api/tarifeler`", "Tarifeler ve fiyatları"],
              ["GET", "`/api/musteriler?q=`", "Müşteri arama"],
              ["POST", "`/api/musteriler`", "Yeni müşteri ekleme (`usp_MusteriEkle`)"],
              ["GET", "`/api/biletler?q=&limit=`", "Bilet listesi (film, salon, koltuk, müşteri, tarife)"],
              ["POST", "`/api/biletler`", "`{ seansNo, koltuklar[], musteriNo, tarifeNo }` — çoklu koltuk satışı, tek işlem"],
              ["POST", "`/api/biletler/:id/iptal`", "Bilet iptali (`usp_BiletIptal`)"],
              ["GET", "`/api/salonlar`", "Salon bilgileri, kapasite (`COUNT(KOLTUK)`) ve koltuk planı"],
              ["GET", "`/api/raporlar`", "Özet, günlük ciro, salon doluluk, film hasılatı, tarife dağılımı, son hareketler"],
          ],
          genislikler=[1.6, 5.4, 9.0], hizalar=["orta", "sol", "sol"], punto=8.5)

    alt_baslik(doc, "10.3 Çoklu Koltuk Satışında İşlem Bütünlüğü")
    paragraf(doc,
             "Arayüzde birden çok koltuk seçilip satıldığında sunucu, her koltuk için `usp_BiletSat` yordamını "
             "aynı veritabanı işlemi içinde çağırır. Koltuklardan herhangi biri başka bir kullanıcı tarafından o "
             "anda satılmışsa yordam 52007 hatası fırlatır; sunucu işlemi geri alır ve istemciye 400 koduyla "
             "**\"Bu koltuk bu seans için zaten satılmış.\"** mesajını döndürür. Böylece kısmi satış (bir koltuğun "
             "satılıp diğerinin satılmaması) oluşmaz. Bu davranış hem SQL betiğindeki 7b.2 senaryosuyla hem de "
             "uygulama API'si üzerinden yapılan canlı testle doğrulanmıştır.")
    paragraf(doc,
             "Arayüz tarafında satış sonrası koltuk haritası, bilet listesi ve özet kartları yeniden yüklenir; "
             "kullanıcıya satılan biletlerin numaraları, koltukları ve toplam tutarı gösteren bir sonuç paneli "
             "sunulur. İptal işlemi geri döndürülemez olduğundan tarayıcının `confirm` penceresiyle onay istenir.")
    kod(doc, """\
POST /api/biletler
{ "seansNo": 25, "koltuklar": [145, 146], "musteriNo": 3, "tarifeNo": 2 }

# Basarili yanit (ozet)
HTTP 200
{ "basarili": 2, "biletler": [ { "BiletNo": 107, "Koltuk": "1-1", "BirimFiyat": 120.00 }, ... ],
  "toplam": 240.00 }

# Koltuklardan biri doluysa (islem tamamen geri alinir)
HTTP 400
{ "hata": "Bu koltuk bu seans için zaten satılmış." }
""", etiket=num.kod("Çoklu koltuk satışı isteği ve olası yanıtlar"), punto=8.5)

    alt_baslik(doc, "10.4 Electron ve Portable EXE")
    paragraf(doc,
             "Uygulamanın terminal gerektirmeden çalışması için Electron kabuğu yazılmış ve `electron-builder` ile "
             "tek dosyalık portable exe üretilmiştir. `electron/main.js` uygulama açıldığında önce "
             "`server.js` modülünü çağırarak HTTP sunucusunu rastgele boş bir portta başlatır; sunucu hazır "
             "olduğunda pencereyi `http://127.0.0.1:<port>` adresine yönlendirir. Böylece kullanıcı çift "
             "tıklamayla uygulamayı açar, filmleri ve seansları görür; veritabanı yoksa arayüzdeki **Veritabanını "
             "Kur** düğmesiyle kurulumu tamamlar.")
    tablo(doc, num.tablo("Electron yapılandırması ve güvenlik önlemleri"),
          ["Konu", "Uygulama"],
          [
              ["Tek örnek", "`app.requestSingleInstanceLock()` ile ikinci kopya açılmaz; mevcut pencere öne getirilir"],
              ["Pencere güvenliği", "`contextIsolation: true`, `sandbox: true`, `nodeIntegration: false`; menü çubuğu kaldırılmıştır"],
              ["İçerik güvenlik politikası", "`index.html` içinde `<meta http-equiv=\"Content-Security-Policy\">` ile yalnızca aynı kaynaktan (`'self'`) yükleme ve satır içi stil izinleri tanımlanmıştır"],
              ["Paketleme", "`win.target: portable`, `arch: x64`, `npmRebuild: false`"],
              ["Yerel modül", "`asarUnpack: [\"node_modules/msnodesqlv8/**\"]` ile ODBC eklentisi paket dışında tutulur"],
              ["Ayarlar", "Electron'da `app.getPath('userData')/ayarlar.json`, yalnız sunucuda `app/data/ayarlar.json`"],
              ["Bağlantı", "Windows veya SQL kimlik doğrulaması; ODBC Driver 18 → 17 → 13 → SQL Server sırasıyla yedek sürücü denemesi"],
          ],
          genislikler=[3.6, 12.4], hizalar=["sol", "sol"], punto=9)
    paragraf(doc,
             "Üretilen `SinemaBiletSistemi-1.0.0-x64.exe` (yaklaşık 115 MB) çalıştırılarak denenmiş; exe kendi "
             "gömülü Express sunucusunu rastgele bir portta başlatmış ve `/api/durum` isteğine `veritabaniHazir: "
             "true` yanıtı vermiştir. Derleme çıktısı (`app/dist`) ve `node_modules` boyutları nedeniyle depoya "
             "eklenmemiş, `npm install && npm run exe` komutlarıyla yeniden üretilebilir bırakılmıştır.")


# ---------------------------------------------------------------------------
# 11. TEST VE DOĞRULAMA
# ---------------------------------------------------------------------------

def bolum_11(doc, num):
    num.yeni_bolum(11)
    baslik(doc, "11. TEST VE DOĞRULAMA")
    paragraf(doc,
             "Proje teslim edilmeden önce hem SQL betiği hem de uygulama uçtan uca test edilmiştir. Bu bölümde "
             "yapılan testler ve sonuçları özetlenmiştir.")

    alt_baslik(doc, "11.1 SQL Betiği Testleri")
    tablo(doc, num.tablo("SQL betiği test sonuçları"),
          ["Test", "Yöntem", "Sonuç"],
          [
              ["Tam betiğin temiz sunucuda çalışması", "`sqlcmd -S \"(localdb)\\MSSQLLocalDB\" -E -C -f 65001 -b -i sql\\BMU1211_TakimNN_Betik.sql`", "Çıkış kodu 0; tüm bölümler sırayla tamamlandı"],
              ["Betiğin ikinci kez çalıştırılması", "Aynı komutun tekrarı (`SinemaDB` silinip yeniden oluşturulur)", "Çıkış kodu 0; tekrar çalıştırmada da hata oluşmadı"],
              ["Bağlantı ayarlarından bağımsız çalışma", "Bedava SQL Server 2025 Express (LocalDB) üzerinde çalıştırıldı", "Desteklenen tüm T-SQL sözdizimi sorunsuz çalıştı"],
              ["Nesne sayıları", "`sys.objects` ve `sys.tables` sorguları", "12 tablo, 5 görünüm, 1 skaler + 1 tablo değerli fonksiyon, 5 yordam, 3 tetikleyici, 3 indeks"],
              ["Yedekleme ve geri yükleme", "7c bölümünün çalışması", "Yedek alındı, `VERIFYONLY` başarılı, geri yükleme sonrası 104 bilet"],
              ["Otomatik kurulum", "Veritabanı silinip uygulamadan `POST /api/kurulum` çağrıldı", "`SinemaDB` oluşturuldu, kurulum betiği çalıştı, durum `veritabaniHazir: true` oldu"],
              ["Son veri durumu", "`COUNT(*)` ile tüm tablolar sayıldı", "BILET 104, BILET_HAREKET 119, FILM 12, FILM_OYUNCU 40, FILM_TUR 24, KOLTUK 204, MUSTERI 16, OYUNCU 14, SALON 5, SEANS 41, TARIFE 5, TUR 8"],
          ],
          genislikler=[3.5, 6.3, 6.2], hizalar=["sol", "sol", "sol"], punto=8.5)

    alt_baslik(doc, "11.2 Beklenen Hata Senaryoları")
    paragraf(doc,
             "Betikte bilinçli olarak yapılan hatalı denemelerin tamamı `TRY/CATCH` içinde yakalanmış ve beklenen "
             "hata numaralarıyla yazdırılmıştır. Tablo 11.2'de bu denemelerin özeti yer alır; ayrıntılı açıklamalar "
             "Bölüm 6.6 ve Bölüm 7.3'tedir.")
    tablo(doc, num.tablo("Yakalanan beklenen hatalar"),
          ["Hata no", "Kaynak", "Anlamı", "İlgili kural"],
          [
              ["51004", "`usp_SeansEkle`", "Aynı salonda çakışan seans", "IK5"],
              ["51010", "`TR_BILET_KuralKontrol`", "Koltuk seansın salonuna ait değil", "IK2"],
              ["51011", "`TR_BILET_KuralKontrol`", "Birim fiyat tarife fiyatına eşit değil", "IK3"],
              ["51012", "`TR_BILET_KuralKontrol`", "Başlamış seansa bilet yazılamaz", "IK1, IK6"],
              ["51020", "`TR_SEANS_Cakisma`", "Aynı salonda çakışan seans", "IK5"],
              ["52006", "`usp_BiletSat`", "Koltuk başka salona ait", "IK2"],
              ["52007", "`usp_BiletSat`", "Koltuk zaten satılmış", "IK4"],
              ["53001", "`usp_BiletIptal`", "Bilet bulunamadı", "–"],
              ["54001", "`usp_MusteriEkle`", "E-posta zaten kayıtlı", "–"],
              ["547", "`CHECK` kısıtları", "Denetim kısıtı ihlali (6c.1–6c.4, 6c.6, 6c.8)", "Çeşitli"],
              ["2627", "`UNIQUE` kısıtları", "Benzersizlik ihlali (6c.5, 6c.7)", "IK4"],
              ["229", "`DENY` yetkileri", "Yetkisiz işlem denemesi", "En az yetki"],
          ],
          genislikler=[1.7, 4.6, 6.2, 3.5], hizalar=["orta", "sol", "sol", "sol"], punto=8.5)

    alt_baslik(doc, "11.3 Uygulama (API + Arayüz) Testleri")
    tablo(doc, num.tablo("Uygulama API ve arayüz test sonuçları"),
          ["Test", "Beklenen davranış", "Sonuç"],
          [
              ["Film, seans, tarife ve müşteri listeleri", "Veritabanından Türkçe verilerle döner", "Başarılı; filmler, seanslar (41), tarifeler (5) ve müşteriler listelendi"],
              ["Koltuk haritası", "Salonun tüm koltukları `Satildi` bayrağıyla döner", "Başarılı; 48 koltuklu Salon 1 için 48 kayıt döndü"],
              ["Yeni müşteri ekleme", "Formdan müşteri eklenir ve satış formunda seçilir", "Başarılı; \"Zeynep Kaya\" oluşturuldu ve otomatik seçildi"],
              ["İki koltuk satışı", "Tek işlemde iki bilet oluşur", "Başarılı; Öğrenci tarifesiyle 2 × 120,00 ₺ satıldı"],
              ["Aynı koltukların tekrar satılması", "400 ve Türkçe hata mesajı; koltuklar boş kalır", "Başarılı; \"Bu koltuk bu seans için zaten satılmış.\" döndü, geri alma sonrası koltuklar boştu"],
              ["Bilet iptali", "Bilet silinir, denetim kaydına `IPTAL` yazılır", "Başarılı; iptal onayı sonrası bilet listeden kalktı"],
              ["Raporlar", "Özet, günlük ciro, doluluk, film hasılatı, hareketler", "Başarılı; tüm grafik ve tablolar doldu"],
              ["Salonlar", "Film seçimiyle seansların salon bazlı dolu/boş sayısı ve oranı gösterilir", "Başarılı; seçilen film için yaklaşan seansların doluluk kartları ve koltuk planları görüntülendi"],
              ["Arayüz konsolu", "JavaScript hatası ve güvenlik uyarısı olmamalı", "Konsol hatasız; CSP meta etiketi sonrası uyarı görülmedi"],
              ["Portable exe", "Kendi sunucusunu başlatıp arayüzü açmalı", "Başarılı; rastgele portta sunucu açıldı, `/api/durum` hazır döndü"],
          ],
          genislikler=[4.0, 5.4, 6.6], hizalar=["sol", "sol", "sol"], punto=8.5)
    paragraf(doc,
             "API testleri LocalDB üzerinde geçici bir test betiğiyle, arayüz testleri ise gömülü tarayıcıda "
             "gerçek tıklamalarla gerçekleştirilmiştir. Testlerden sonra veritabanı, betiğin tamamı yeniden "
             "çalıştırılarak başlangıç durumuna döndürülmüştür; bu nedenle raporda verilen nihai sayılar (104 bilet, "
             "41 seans, 16 müşteri vb.) test öncesi/sonrası kanonik durumla tutarlıdır.")


# ---------------------------------------------------------------------------
# 12. SONUÇ
# ---------------------------------------------------------------------------

def bolum_12(doc, num):
    num.yeni_bolum(12)
    baslik(doc, "12. SONUÇ VE DEĞERLENDİRME")
    paragraf(doc,
             "Bu projede bir sinemanın bilet satış sürecini uçtan uca yöneten ilişkisel bir veritabanı ve bu "
             "veritabanını kullanan çalışır bir masaüstü uygulaması geliştirilmiştir. Veritabanı tasarımı, iş "
             "kurallarını yalnızca uygulama koduna bırakmak yerine kısıtlar, tetikleyiciler, saklı yordamlar ve "
             "yetkilerle veritabanı düzeyinde güvence altına almıştır.")
    paragraf(doc, "Projenin öne çıkan kazanımları şunlardır:")
    madde(doc, "**Tutarlı veri modeli:** 12 tablo, iki M:N ara tablosu ve 11 yabancı anahtar ilişkisiyle 3. normal forma uygun, hesaplanmış değer saklamayan bir şema oluşturuldu.")
    madde(doc, "**Güçlü iş kuralları:** Aynı koltuğun iki kez satılması `UNIQUE (SeansNo, KoltukNo)` kısıtıyla, fiyat/salon/zaman kuralları tetikleyicilerle, çakışan seanslar hem yordam hem tetikleyiciyle engellendi; her bilet hareketi denetim tablosuna yazıldı.")
    madde(doc, "**Zengin T-SQL kullanımı:** 13 sorguda `INNER JOIN`, `LEFT JOIN`, `GROUP BY`/`HAVING`, `NOT EXISTS`, skaler ve ilişkili alt sorgular, `STRING_AGG` ve metin/tarih fonksiyonları kullanıldı; 5 görünüm, 3 indeks, 2 fonksiyon, 5 yordam ve 3 tetikleyici yazıldı.")
    madde(doc, "**Güvenlik ve denetlenebilirlik:** Rol tabanlı yetkilendirme ile gişe görevlisi doğrudan bilet yazamaz; raporlama rolü hassas tablolara erişemez; denetim tablosu sayesinde silinen biletlerin geçmişi korunur.")
    madde(doc, "**İşlem bütünlüğü ve kurtarma:** Çoklu koltuk satışı tek işlemde yapılır; hata durumunda tüm işlem geri alınır. Tam yedek alma, doğrulama ve geri yükleme adımları betiğe dâhil edilerek çalışır durumda gösterildi.")
    madde(doc, "**Kullanıcı dostu uygulama:** Türkçe, çevrimdışı çalışan, koltuk haritası üzerinden bilet satan web arayüzü ve terminal gerektirmeyen portable exe ile sistem son kullanıcı için erişilebilir hâle getirildi.")
    paragraf(doc,
             "Projenin sınırlamaları ve geliştirilebilecek yönleri de vardır. Uygulamada kullanıcı kimlik doğrulaması "
             "ve rol tabanlı oturum açma eklenmemiştir; masaüstü uygulaması varsayılan olarak Windows kimlik "
             "doğrulamasıyla bağlanır. Gelecekte arayüze giriş ekranı eklenip bağlantıların gişe veya yönetici "
             "hesaplarıyla yapılması sağlanabilir. Ödeme ve bilet yazdırma entegrasyonu, koltukların seans "
             "başlangıcına kadar geçici olarak rezerve edilmesi (kilit süresi), e-posta/SMS bildirimi ve raporların "
             "dışa aktarılması (Excel/PDF) diğer olası geliştirmelerdir. Veritabanı tarafında ise büyük veri "
             "hacminde parçalama (partitioning) ve yedeklerin otomatik zamanlanması düşünülebilir.")
    paragraf(doc,
             "Sonuç olarak proje, veritabanı tasarımından T-SQL programlamaya, güvenlikten işlem yönetimine ve "
             "gerçek bir son kullanıcı arayüzüne kadar tüm katmanlarıyla çalışır durumdadır ve dönem projesi "
             "gereksinimlerini eksiksiz karşılamaktadır.")


# ---------------------------------------------------------------------------
# 13. GÖREV DAĞILIMI
# ---------------------------------------------------------------------------

def bolum_13(doc, num):
    num.yeni_bolum(13)
    baslik(doc, "13. GÖREV DAĞILIMI")
    paragraf(doc,
             "Proje iki kişilik bir takım tarafından yürütülmüştür. Aşağıdaki tablo, teslimden önce öğrenci "
             "adları ve katkı oranlarıyla doldurulmalıdır. Çalışma biçimi gereği her iki üye de tüm çıktıları "
             "gözden geçirmiş ve birlikte test etmiştir.")
    tablo(doc, num.tablo("Görev dağılımı ve katkı oranları"),
          ["Görev", "Sorumlu", "Katkı"],
          [
              ["Gereksinim analizi, iş kuralları ve ER diyagramı", "[Öğrenci 1]", "%50"],
              ["Tablo tasarımı, kısıtlar ve örnek veri", "[Öğrenci 1]", "%50"],
              ["Sorgular, görünümler, indeksler, fonksiyonlar", "[Öğrenci 1] / [Öğrenci 2]", "%50 / %50"],
              ["Saklı yordamlar ve tetikleyiciler", "[Öğrenci 1]", "%50"],
              ["Güvenlik, işlem yönetimi ve yedekleme", "[Öğrenci 2]", "%50"],
              ["Express API ve MSSQL bağlantı katmanı", "[Öğrenci 2]", "%50"],
              ["Türkçe arayüz (HTML/CSS/JS) ve koltuk haritası", "[Öğrenci 2]", "%50"],
              ["Electron kabuğu, portable exe ve testler", "[Öğrenci 1] / [Öğrenci 2]", "%50 / %50"],
              ["Rapor, sunum ve GitHub deposu", "[Öğrenci 1] / [Öğrenci 2]", "%50 / %50"],
              ["**Toplam**", "", "**%100**"],
          ],
          genislikler=[8.2, 4.6, 3.2], hizalar=["sol", "sol", "orta"], punto=9)
    paragraf(doc,
             "Beyan: Bu projede yukarıda belirtilen görevler tarafımızca hazırlanmıştır. Rapor ve sunumdaki tüm "
             "veriler hayalidir; başka bir kaynaktan izinsiz alıntı yapılmamıştır.")
    p = doc.add_paragraph()
    _paragraf_ayari(p, once=24, sonra=0, satir=1.15)
    t = doc.add_table(rows=2, cols=2)
    for i, etiket in enumerate(("[Öğrenci 1]", "[Öğrenci 2]")):
        c = t.cell(0, i)
        cp = c.paragraphs[0]
        _paragraf_ayari(cp, once=0, sonra=24, satir=1.0, hiza=1)
        r = cp.add_run(etiket + "\nAd Soyad")
        _font(r, boy=11, kalin=True)
        c2 = t.cell(1, i)
        cp2 = c2.paragraphs[0]
        _paragraf_ayari(cp2, once=0, sonra=2, satir=1.0, hiza=1)
        r2 = cp2.add_run("İmza: .................................")
        _font(r2, boy=10.5)


# ---------------------------------------------------------------------------
# KAYNAKÇA
# ---------------------------------------------------------------------------

def kaynakca(doc):
    baslik(doc, "KAYNAKÇA", 1, yeni_sayfa=True)
    kaynaklar = [
        "Elmasri, R. ve Navathe, S. B. (2016). *Fundamentals of Database Systems* (7. baskı). Pearson.",
        "Silberschatz, A., Korth, H. F. ve Sudarshan, S. (2020). *Database System Concepts* (7. baskı). McGraw-Hill.",
        "Date, C. J. (2019). *Database Design and Relational Theory: Normal Forms and All That Jazz* (2. baskı). Apress.",
        "Microsoft. *Transact-SQL Reference (Database Engine)*. https://learn.microsoft.com/sql/t-sql/language-reference (Erişim: Aralık 2026).",
        "Microsoft. *SQL Server Backup and Restore (BACKUP / RESTORE)*. https://learn.microsoft.com/sql/relational-databases/backup-restore/ (Erişim: Aralık 2026).",
        "Microsoft. *Row-Level Security / Permissions (GRANT, DENY, REVOKE)*. https://learn.microsoft.com/sql/t-sql/statements/permissions-transact-sql (Erişim: Aralık 2026).",
        "OpenJS Foundation. *Express – Node.js web application framework*. https://expressjs.com/ (Erişim: Aralık 2026).",
        "Microsoft. *ODBC Driver for SQL Server* ve *msnodesqlv8*. https://learn.microsoft.com/sql/connect/odbc/ (Erişim: Aralık 2026).",
        "OpenJS Foundation. *Electron Documentation*. https://www.electronjs.org/docs/latest (Erişim: Aralık 2026).",
        "electron-builder. *Portable configuration*. https://www.electron.build/ (Erişim: Aralık 2026).",
    ]
    for i, k in enumerate(kaynaklar, 1):
        p = doc.add_paragraph()
        _paragraf_ayari(p, once=0, sonra=6, satir=1.15, hiza=1, girinti=0.9, sarkma=0.9)
        r = p.add_run(f"[{i}]  ")
        _font(r, boy=11.5, kalin=True, renk=None)
        # *italik* destegi icin basit ayristirma
        parcalar = k.split("*")
        for j, parca in enumerate(parcalar):
            run = p.add_run(parca)
            _font(run, boy=11.5, italik=(j % 2 == 1))
