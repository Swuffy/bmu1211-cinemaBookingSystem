/* ============================================================================
   BMU1211 - VERITABANI VE YONETIMI DONEM PROJESI
   Proje : Sinema Bilgi, Seans ve Bilet Yonetim Sistemi (SinemaDB)

   Bu betik bos bir SQL Server sunucusunda bastan sona hatasiz calisir.
   Bolum sirasi:
     1) Veritabani ve tablolar
     2) Ornek veri girisi
     3) Veri isleme (UPDATE / DELETE)
     4) Sorgular (S1 - S13)
     5) Gorunumler ve indeksler
     6) Fonksiyonlar, sakli yordamlar ve tetikleyiciler (+ ornek calistirmalar)
     7) Guvenlik, islem yonetimi ve yedekleme

   Not: Betikteki tum kisi, film ve iletisim bilgileri hayalidir (KVKK).
   Calistirma: SSMS'te yeni bir sorgu penceresine yapistirip F5 veya
               sqlcmd -S "(localdb)\MSSQLLocalDB" -E -C -f 65001 -i BMU1211_TakimNN_Betik.sql
   ============================================================================ */

-- ============================================================================
-- 1. VERITABANI VE TABLOLAR
-- ============================================================================

USE master;
GO

-- Betik tekrar calistirilabilsin diye ayni addaki eski veritabani kaldirilir.
IF DB_ID(N'SinemaDB') IS NOT NULL
BEGIN
    ALTER DATABASE SinemaDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE SinemaDB;
END;
GO

CREATE DATABASE SinemaDB;
GO

USE SinemaDB;
GO

-- ----------------------------------------------------------------------------
-- 1.1 Tanim tablolari
-- ----------------------------------------------------------------------------

CREATE TABLE dbo.TUR (
    TurNo       smallint     NOT NULL IDENTITY(1, 1),
    TurAdi      nvarchar(30) NOT NULL,
    CONSTRAINT PK_TUR PRIMARY KEY (TurNo),
    CONSTRAINT UQ_TUR_TurAdi UNIQUE (TurAdi)
);
GO

CREATE TABLE dbo.OYUNCU (
    OyuncuNo     int          NOT NULL IDENTITY(1, 1),
    Ad           nvarchar(40) NOT NULL,
    Soyad        nvarchar(40) NOT NULL,
    DogumTarihi  date         NULL,
    Uyruk        nvarchar(30) NULL,
    CONSTRAINT PK_OYUNCU PRIMARY KEY (OyuncuNo),
    CONSTRAINT CK_OYUNCU_DogumTarihi
        CHECK (DogumTarihi IS NULL OR DogumTarihi BETWEEN '1900-01-01' AND '2026-12-31')
);
GO

CREATE TABLE dbo.FILM (
    FilmNo         int           NOT NULL IDENTITY(1, 1),
    FilmAdi        nvarchar(120) NOT NULL,
    SureDk         smallint      NOT NULL,
    VizyonTarihi   date          NOT NULL,
    YasSiniri      tinyint       NOT NULL,
    Dil            nvarchar(20)  NOT NULL CONSTRAINT DF_FILM_Dil DEFAULT N'Türkçe',
    Yonetmen       nvarchar(80)  NOT NULL,
    Ozet           nvarchar(500) NULL,
    CONSTRAINT PK_FILM PRIMARY KEY (FilmNo),
    CONSTRAINT UQ_FILM_FilmAdi UNIQUE (FilmAdi),
    CONSTRAINT CK_FILM_Sure CHECK (SureDk BETWEEN 1 AND 300),
    CONSTRAINT CK_FILM_YasSiniri CHECK (YasSiniri IN (0, 6, 12, 15, 18)),
    CONSTRAINT CK_FILM_Vizyon CHECK (VizyonTarihi >= '1950-01-01')
);
GO

-- FILM - OYUNCU iliskisi: coka-cok (M:N) ara tablosu.
-- RolAdi, iliskiye ait bir niteliktir.
CREATE TABLE dbo.FILM_OYUNCU (
    FilmNo    int          NOT NULL,
    OyuncuNo  int          NOT NULL,
    RolAdi    nvarchar(60) NOT NULL,
    CONSTRAINT PK_FILM_OYUNCU PRIMARY KEY (FilmNo, OyuncuNo),
    CONSTRAINT FK_FILM_OYUNCU_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo) ON DELETE CASCADE,
    CONSTRAINT FK_FILM_OYUNCU_OYUNCU FOREIGN KEY (OyuncuNo)
        REFERENCES dbo.OYUNCU (OyuncuNo)
);
GO

-- FILM - TUR iliskisi: coka-cok (M:N) ara tablosu.
CREATE TABLE dbo.FILM_TUR (
    FilmNo  int      NOT NULL,
    TurNo   smallint NOT NULL,
    CONSTRAINT PK_FILM_TUR PRIMARY KEY (FilmNo, TurNo),
    CONSTRAINT FK_FILM_TUR_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo) ON DELETE CASCADE,
    CONSTRAINT FK_FILM_TUR_TUR FOREIGN KEY (TurNo)
        REFERENCES dbo.TUR (TurNo)
);
GO

CREATE TABLE dbo.SALON (
    SalonNo   smallint     NOT NULL IDENTITY(1, 1),
    SalonAdi  nvarchar(40) NOT NULL,
    SalonTipi nvarchar(20) NOT NULL CONSTRAINT DF_SALON_SalonTipi DEFAULT N'Standart',
    CONSTRAINT PK_SALON PRIMARY KEY (SalonNo),
    CONSTRAINT UQ_SALON_SalonAdi UNIQUE (SalonAdi),
    CONSTRAINT CK_SALON_SalonTipi CHECK (SalonTipi IN (N'Standart', N'3D', N'IMAX', N'VIP'))
);
GO

-- Salon kapasitesi burada tutulmaz; kapasite KOLTUK tablosundaki koltuk
-- sayisindan (COUNT) hesaplanir.
CREATE TABLE dbo.KOLTUK (
    KoltukNo   int          NOT NULL IDENTITY(1, 1),
    SalonNo    smallint     NOT NULL,
    SiraNo     tinyint      NOT NULL,
    SutunNo    tinyint      NOT NULL,
    KoltukTipi nvarchar(10) NOT NULL CONSTRAINT DF_KOLTUK_KoltukTipi DEFAULT N'Normal',
    CONSTRAINT PK_KOLTUK PRIMARY KEY (KoltukNo),
    CONSTRAINT UQ_KOLTUK_Konum UNIQUE (SalonNo, SiraNo, SutunNo),
    CONSTRAINT FK_KOLTUK_SALON FOREIGN KEY (SalonNo)
        REFERENCES dbo.SALON (SalonNo) ON DELETE CASCADE,
    CONSTRAINT CK_KOLTUK_Konum CHECK (SiraNo >= 1 AND SutunNo >= 1),
    CONSTRAINT CK_KOLTUK_KoltukTipi CHECK (KoltukTipi IN (N'Normal', N'VIP', N'Engelli'))
);
GO

-- ----------------------------------------------------------------------------
-- 1.2 Islem tablolari
-- ----------------------------------------------------------------------------

-- Bitis zamani saklanmaz; BaslangicZamani + FILM.SureDk ile hesaplanir.
CREATE TABLE dbo.SEANS (
    SeansNo           int          NOT NULL IDENTITY(1, 1),
    FilmNo            int          NOT NULL,
    SalonNo           smallint     NOT NULL,
    BaslangicZamani   datetime2(0) NOT NULL,
    CONSTRAINT PK_SEANS PRIMARY KEY (SeansNo),
    CONSTRAINT UQ_SEANS_Salon_Baslangic UNIQUE (SalonNo, BaslangicZamani),
    CONSTRAINT FK_SEANS_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo),
    CONSTRAINT FK_SEANS_SALON FOREIGN KEY (SalonNo)
        REFERENCES dbo.SALON (SalonNo)
);
GO

-- Bilet fiyatlari ayri TARIFE tablosunda tutulur (tam / ogrenci / ...).
CREATE TABLE dbo.TARIFE (
    TarifeNo   smallint      NOT NULL IDENTITY(1, 1),
    TarifeAdi  nvarchar(30)  NOT NULL,
    Fiyat      decimal(10, 2) NOT NULL,
    CONSTRAINT PK_TARIFE PRIMARY KEY (TarifeNo),
    CONSTRAINT UQ_TARIFE_TarifeAdi UNIQUE (TarifeAdi),
    CONSTRAINT CK_TARIFE_Fiyat CHECK (Fiyat > 0 AND Fiyat <= 1000)
);
GO

CREATE TABLE dbo.MUSTERI (
    MusteriNo    int           NOT NULL IDENTITY(1, 1),
    Ad           nvarchar(40)  NOT NULL,
    Soyad        nvarchar(40)  NOT NULL,
    Eposta       nvarchar(120) NOT NULL,
    Telefon      char(11)      NOT NULL,
    KayitTarihi  datetime2(0)  NOT NULL CONSTRAINT DF_MUSTERI_KayitTarihi DEFAULT SYSDATETIME(),
    CONSTRAINT PK_MUSTERI PRIMARY KEY (MusteriNo),
    CONSTRAINT UQ_MUSTERI_Eposta UNIQUE (Eposta),
    CONSTRAINT CK_MUSTERI_Telefon CHECK (Telefon LIKE '0[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]')
);
GO

-- BirimFiyat, satis anindaki tarife fiyatidir; tarife sonradan degisse bile
-- eski biletin fiyati degismez.
-- Ayni seansta ayni koltuğun iki kez satilmasi UNIQUE (SeansNo, KoltukNo) ile
-- engellenir.
CREATE TABLE dbo.BILET (
    BiletNo       int           NOT NULL IDENTITY(1, 1),
    SeansNo       int           NOT NULL,
    KoltukNo      int           NOT NULL,
    MusteriNo     int           NOT NULL,
    TarifeNo      smallint      NOT NULL,
    BirimFiyat    decimal(10,2) NOT NULL,
    SatisZamani   datetime2(0)  NOT NULL CONSTRAINT DF_BILET_SatisZamani DEFAULT SYSDATETIME(),
    CONSTRAINT PK_BILET PRIMARY KEY (BiletNo),
    CONSTRAINT UQ_BILET_Seans_Koltuk UNIQUE (SeansNo, KoltukNo),
    CONSTRAINT FK_BILET_SEANS FOREIGN KEY (SeansNo)
        REFERENCES dbo.SEANS (SeansNo),
    CONSTRAINT FK_BILET_KOLTUK FOREIGN KEY (KoltukNo)
        REFERENCES dbo.KOLTUK (KoltukNo),
    CONSTRAINT FK_BILET_MUSTERI FOREIGN KEY (MusteriNo)
        REFERENCES dbo.MUSTERI (MusteriNo),
    CONSTRAINT FK_BILET_TARIFE FOREIGN KEY (TarifeNo)
        REFERENCES dbo.TARIFE (TarifeNo),
    CONSTRAINT CK_BILET_BirimFiyat CHECK (BirimFiyat > 0)
);
GO

-- Denetim (audit) tablosu: bilet satisi, guncellemesi ve iptali tetikleyici
-- ile buraya yazilir. Silinen biletin bilgisi kaybolmasin diye BILET'e yabanci
-- anahtar baglanmaz.
CREATE TABLE dbo.BILET_HAREKET (
    HareketNo    int           NOT NULL IDENTITY(1, 1),
    BiletNo      int           NOT NULL,
    SeansNo      int           NOT NULL,
    KoltukNo     int           NOT NULL,
    MusteriNo    int           NOT NULL,
    TarifeNo     smallint      NOT NULL,
    BirimFiyat   decimal(10,2) NOT NULL,
    IslemTuru    nvarchar(10)  NOT NULL,
    IslemZamani  datetime2(0)  NOT NULL CONSTRAINT DF_BILET_HAREKET_Zaman DEFAULT SYSDATETIME(),
    CONSTRAINT PK_BILET_HAREKET PRIMARY KEY (HareketNo),
    CONSTRAINT CK_BILET_HAREKET_Tur CHECK (IslemTuru IN (N'SATIS', N'GUNCELLE', N'IPTAL'))
);
GO

-- ============================================================================
-- 2. ORNEK VERI GIRISI
--    Tum kisi, film ve iletisim bilgileri hayalidir.
--    Seans tarihleri betigin calistigi gune gore (yarin ve sonraki 3 gun)
--    uretilir; boylece program her zaman guncel kalir.
-- ============================================================================

SET NOCOUNT ON;
GO

-- 2.1 Turler -----------------------------------------------------------------
SET IDENTITY_INSERT dbo.TUR ON;
INSERT INTO dbo.TUR (TurNo, TurAdi) VALUES
    (1, N'Aksiyon'),
    (2, N'Dram'),
    (3, N'Komedi'),
    (4, N'Bilim Kurgu'),
    (5, N'Animasyon'),
    (6, N'Gerilim'),
    (7, N'Romantik'),
    (8, N'Belgesel');
SET IDENTITY_INSERT dbo.TUR OFF;
GO

-- 2.2 Oyuncular --------------------------------------------------------------
SET IDENTITY_INSERT dbo.OYUNCU ON;
INSERT INTO dbo.OYUNCU (OyuncuNo, Ad, Soyad, DogumTarihi, Uyruk) VALUES
    (1,  N'Kerem',  N'Aydın',   '1990-03-12', N'T.C.'),
    (2,  N'Selin',  N'Yamaç',   '1988-07-24', N'T.C.'),
    (3,  N'Baran',  N'Doğan',   '1992-11-05', N'T.C.'),
    (4,  N'Elif',   N'Korkmaz', '1995-01-30', N'T.C.'),
    (5,  N'Mert',   N'Soylu',   '1985-09-18', N'T.C.'),
    (6,  N'Zeynep', N'Aksoy',   '1993-04-22', N'T.C.'),
    (7,  N'Caner',  N'Bulut',   '1991-06-14', N'T.C.'),
    (8,  N'Derya',  N'Çelik',   '1997-12-03', N'T.C.'),
    (9,  N'Okan',   N'Erdem',   '1982-02-09', N'T.C.'),
    (10, N'Melis',  N'Arslan',  '1994-08-27', N'T.C.'),
    (11, N'Tolga',  N'Keskin',  '1989-10-11', N'T.C.'),
    (12, N'İrem',   N'Taş',     '1996-05-16', N'T.C.'),
    (13, N'Hakan',  N'Özkan',   '1979-03-02', N'T.C.'),
    (14, N'Yaren',  N'Güneş',   '1999-07-19', N'T.C.');
SET IDENTITY_INSERT dbo.OYUNCU OFF;
GO

-- 2.3 Filmler ----------------------------------------------------------------
SET IDENTITY_INSERT dbo.FILM ON;
INSERT INTO dbo.FILM (FilmNo, FilmAdi, SureDk, VizyonTarihi, YasSiniri, Dil, Yonetmen, Ozet) VALUES
    (1,  N'Kayıp Şehrin Işıkları', 118, '2026-10-16', 12, N'Türkçe', N'Deniz Aksel',  N'Haritada olmayan bir şehrin izini süren genç bir arkeolog, kaybolmamak için ışıkların peşinden gitmek zorundadır.'),
    (2,  N'Son Tren',              102, '2026-09-25', 15, N'Türkçe', N'Aylin Batu',   N'Gece yarısı kalkan son trene binen üç yabancının yolları, beklenmedik bir olayla kesişir.'),
    (3,  N'Deniz Feneri',          111, '2026-11-06',  6, N'Türkçe', N'Murat Ergin',  N'Babaevinden kalan deniz fenerini yaşatmak isteyen Zeynep, kasabanın sırlarıyla yüzleşir.'),
    (4,  N'Kırmızı Ay',             96, '2026-10-30', 18, N'Türkçe', N'Cem Arda',     N'Kırmızı ay tutulması sırasında seri olayları çözmeye çalışan bir komiser, karanlık bir örgütün izini bulur.'),
    (5,  N'Zamanın Kapıları',      134, '2026-11-20', 12, N'Türkçe', N'Deniz Aksel',  N'Laboratuvarda bulunan eski bir kapı, açanları farklı yıllara götürür; geri dönmek için her seferinde bir bedel ödenir.'),
    (6,  N'Yedi Tepeler',          125, '2026-09-12', 12, N'Türkçe', N'Aylin Batu',   N'Yedi tepeli bir kasabada geçen, üç kuşağın toprak ve ait olma mücadelesini anlatan dram.'),
    (7,  N'Gece Yarısı',            99, '2026-12-04', 15, N'Türkçe', N'Murat Ergin',  N'Radyo sunucusu, canlı yayında aldığı gizemli bir telefonla kendi geçmişinin peşine düşer.'),
    (8,  N'Camdan Ev',             108, '2026-11-13',  6, N'Türkçe', N'Seda Yalın',   N'Yeni taşındıkları camdan evde komşularının yaşamını izleyen iki kardeş, bir gün yanlış kişiyi fark eder.'),
    (9,  N'Rüzgarın İzinde',        92, '2026-12-11',  0, N'Türkçe', N'Seda Yalın',   N'Rüzgarın peşine takılan küçük bir kız ve konuşan uçurtmasının eğlenceli yolculuğu.'),
    (10, N'Kar Tanesi',            105, '2026-12-18',  0, N'Türkçe', N'Cem Arda',     N'Kar yağmayı unutan bir kasabada, tek bir kar tanesinin peşine düşen çocukların sıcak öyküsü.'),
    (11, N'Ege''de Bir Yaz',       115, '2026-08-28',  6, N'Türkçe', N'Murat Ergin',  N'Çocukluğunu geçirdiği Ege kasabasına dönen bir yazarın, bir yaz boyunca yaşadığı tatlı telaşlar.'),
    (12, N'Kayıp Mektup',          120, '2026-12-25', 12, N'Türkçe', N'Aylin Batu',   N'Sandıkta bulunan elli yıllık bir mektup, iki ailenin geçmişini değiştiren bir gerçeği ortaya çıkarır.');
SET IDENTITY_INSERT dbo.FILM OFF;
GO

-- 2.4 Film - Tur (M:N) -------------------------------------------------------
INSERT INTO dbo.FILM_TUR (FilmNo, TurNo) VALUES
    (1, 4), (1, 6),
    (2, 2), (2, 6),
    (3, 2), (3, 7),
    (4, 1), (4, 6),
    (5, 1), (5, 4),
    (6, 2), (6, 1),
    (7, 6), (7, 1),
    (8, 2), (8, 7),
    (9, 5), (9, 3),
    (10, 5), (10, 7),
    (11, 3), (11, 7),
    (12, 2), (12, 6);
GO

-- 2.5 Film - Oyuncu (M:N, RolAdi iliski niteligi) ----------------------------
INSERT INTO dbo.FILM_OYUNCU (FilmNo, OyuncuNo, RolAdi) VALUES
    (1, 1,  N'Arda'),
    (1, 2,  N'Selin'),
    (1, 5,  N'Profesör Ender'),
    (1, 8,  N'Leyla'),
    (2, 1,  N'Mert'),
    (2, 4,  N'Elif'),
    (2, 9,  N'Kondüktör Rıza'),
    (3, 3,  N'Baran'),
    (3, 6,  N'Zeynep'),
    (3, 13, N'Fenerci Hakan'),
    (4, 5,  N'Komiser Sarp'),
    (4, 10, N'Nehir'),
    (4, 7,  N'Kadir'),
    (5, 1,  N'Deniz'),
    (5, 4,  N'Aylin'),
    (5, 11, N'Profesör Tunç'),
    (5, 12, N'Zehra'),
    (6, 3,  N'Yusuf'),
    (6, 6,  N'Fatma'),
    (6, 13, N'Muhtar Hakan'),
    (7, 5,  N'Nuri'),
    (7, 8,  N'Selin'),
    (7, 9,  N'Rasim'),
    (8, 2,  N'Mine'),
    (8, 7,  N'Emre'),
    (8, 14, N'Defne'),
    (9, 12, N'Rüzgar'),
    (9, 14, N'Kıvılcım'),
    (9, 11, N'Usta Ali'),
    (10, 6, N'Karbeyaz'),
    (10, 10, N'Ayaz'),
    (10, 13, N'Bilge Dede'),
    (11, 3, N'Efe'),
    (11, 4, N'Zeynep'),
    (11, 11, N'Kaptan Tolga'),
    (11, 12, N'Deniz'),
    (12, 1, N'Kaan'),
    (12, 2, N'Elif'),
    (12, 9, N'Postacı Rasim'),
    (12, 14, N'Selin''in gençliği');
GO

-- 2.6 Salonlar (kapasite sutunu yoktur; kapasite KOLTUK'tan gelir) -----------
SET IDENTITY_INSERT dbo.SALON ON;
INSERT INTO dbo.SALON (SalonNo, SalonAdi, SalonTipi) VALUES
    (1, N'Salon 1',       N'Standart'),
    (2, N'Salon 2',       N'Standart'),
    (3, N'Salon 3 (VIP)', N'VIP'),
    (4, N'Salon 4 (3D)',  N'3D'),
    (5, N'Salon 5 (IMAX)', N'IMAX');
SET IDENTITY_INSERT dbo.SALON OFF;
GO

-- 2.7 Koltuklar: her salonun oturma plani (satir x sutun)
--     Salon 1: 6x8 = 48   Salon 2: 5x8 = 40   Salon 3 (VIP): 4x6 = 24
--     Salon 4: 6x7 = 42   Salon 5: 5x10 = 50  (toplam 204 koltuk)
;WITH KoltukPlani AS (
    SELECT * FROM (VALUES
        (1, 6,  8, N'Normal'),
        (2, 5,  8, N'Normal'),
        (3, 4,  6, N'VIP'),
        (4, 6,  7, N'Normal'),
        (5, 5, 10, N'Normal')
    ) AS p(SalonNo, SiraSayisi, SutunSayisi, KoltukTipi)
),
Sayilar AS (
    SELECT v FROM (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10)) AS n(v)
)
INSERT INTO dbo.KOLTUK (SalonNo, SiraNo, SutunNo, KoltukTipi)
SELECT p.SalonNo,
       si.v,
       su.v,
       CASE
           WHEN si.v = p.SiraSayisi AND su.v >= p.SutunSayisi - 1 THEN N'Engelli'
           WHEN p.KoltukTipi = N'VIP' THEN N'VIP'
           ELSE N'Normal'
       END
FROM KoltukPlani AS p
JOIN Sayilar AS si ON si.v <= p.SiraSayisi
JOIN Sayilar AS su ON su.v <= p.SutunSayisi
ORDER BY p.SalonNo, si.v, su.v;
GO

-- 2.8 Tarifeler --------------------------------------------------------------
SET IDENTITY_INSERT dbo.TARIFE ON;
INSERT INTO dbo.TARIFE (TarifeNo, TarifeAdi, Fiyat) VALUES
    (1, N'Tam',          180.00),
    (2, N'Öğrenci',      120.00),
    (3, N'Çocuk',        100.00),
    (4, N'65 Yaş Üstü',  120.00),
    (5, N'Engelli',      100.00);
SET IDENTITY_INSERT dbo.TARIFE OFF;
GO

-- 2.9 Musteriler -------------------------------------------------------------
SET IDENTITY_INSERT dbo.MUSTERI ON;
INSERT INTO dbo.MUSTERI (MusteriNo, Ad, Soyad, Eposta, Telefon, KayitTarihi) VALUES
    (1,  N'Ahmet',  N'Yılmaz', N'ahmet.yilmaz@example.com',  '05001112201', DATEADD(DAY, -45, SYSDATETIME())),
    (2,  N'Ayşe',   N'Demir',  N'ayse.demir@example.com',    '05001112202', DATEADD(DAY, -42, SYSDATETIME())),
    (3,  N'Mehmet', N'Kaya',   N'mehmet.kaya@example.com',   '05001112203', DATEADD(DAY, -38, SYSDATETIME())),
    (4,  N'Fatma',  N'Şahin',  N'fatma.sahin@example.com',   '05001112204', DATEADD(DAY, -35, SYSDATETIME())),
    (5,  N'Emre',   N'Çetin',  N'emre.cetin@example.com',    '05001112205', DATEADD(DAY, -31, SYSDATETIME())),
    (6,  N'Zeynep', N'Koç',    N'zeynep.koc@example.com',    '05001112206', DATEADD(DAY, -28, SYSDATETIME())),
    (7,  N'Burak',  N'Yıldız', N'burak.yildiz@example.com',  '05001112207', DATEADD(DAY, -24, SYSDATETIME())),
    (8,  N'Merve',  N'Aydın',  N'merve.aydin@example.com',   '05001112208', DATEADD(DAY, -21, SYSDATETIME())),
    (9,  N'Onur',   N'Öztürk', N'onur.ozturk@example.com',   '05001112209', DATEADD(DAY, -17, SYSDATETIME())),
    (10, N'Kübra',  N'Arslan', N'kubra.arslan@example.com',  '05001112210', DATEADD(DAY, -14, SYSDATETIME())),
    (11, N'Serkan', N'Polat',  N'serkan.polat@example.com',  '05001112211', DATEADD(DAY, -10, SYSDATETIME())),
    (12, N'Gamze',  N'Kurt',   N'gamze.kurt@example.com',    '05001112212', DATEADD(DAY, -7,  SYSDATETIME())),
    (13, N'Deniz',  N'Acar',   N'deniz.acar@example.com',    '05001112213', DATEADD(DAY, -4,  SYSDATETIME())),
    (14, N'Cemile', N'Bulut',  N'cemile.bulut@example.com',  '05001112214', DATEADD(DAY, -2,  SYSDATETIME())),
    (15, N'Hakan',  N'Aksu',   N'hakan.aksu@example.com',    '05001112215', DATEADD(DAY, -1,  SYSDATETIME()));
SET IDENTITY_INSERT dbo.MUSTERI OFF;
GO

-- 2.10 Seanslar: yarin + 3 gun, 5 salonda 40 seans --------------------------
DECLARE @g0 datetime2(0) = DATEADD(DAY, 1, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0)));

SET IDENTITY_INSERT dbo.SEANS ON;
INSERT INTO dbo.SEANS (SeansNo, FilmNo, SalonNo, BaslangicZamani) VALUES
    -- 1. gun
    (1,  1,  1, DATEADD(MINUTE, 660,  @g0)),  -- 11:00
    (2,  3,  1, DATEADD(MINUTE, 840,  @g0)),  -- 14:00
    (3,  5,  1, DATEADD(MINUTE, 1020, @g0)),  -- 17:00
    (4,  2,  1, DATEADD(MINUTE, 1230, @g0)),  -- 20:30
    (5,  9,  2, DATEADD(MINUTE, 690,  @g0)),  -- 11:30
    (6,  7,  2, DATEADD(MINUTE, 840,  @g0)),  -- 14:00
    (7,  10, 2, DATEADD(MINUTE, 990,  @g0)),  -- 16:30
    (8,  4,  2, DATEADD(MINUTE, 1140, @g0)),  -- 19:00
    (9,  6,  3, DATEADD(MINUTE, 780,  @g0)),  -- 13:00
    (10, 12, 3, DATEADD(MINUTE, 960,  @g0)),  -- 16:00
    (11, 3,  3, DATEADD(MINUTE, 1140, @g0)),  -- 19:00
    (12, 10, 4, DATEADD(MINUTE, 660,  @g0)),  -- 11:00
    (13, 9,  4, DATEADD(MINUTE, 810,  @g0)),  -- 13:30
    (14, 1,  4, DATEADD(MINUTE, 960,  @g0)),  -- 16:00
    (15, 8,  4, DATEADD(MINUTE, 1140, @g0)),  -- 19:00
    (16, 5,  5, DATEADD(MINUTE, 720,  @g0)),  -- 12:00
    (17, 4,  5, DATEADD(MINUTE, 900,  @g0)),  -- 15:00
    (18, 6,  5, DATEADD(MINUTE, 1050, @g0)),  -- 17:30
    (19, 12, 5, DATEADD(MINUTE, 1230, @g0)),  -- 20:30
    -- 2. gun
    (20, 5,  1, DATEADD(MINUTE, 2100, @g0)),  -- 11:00
    (21, 1,  1, DATEADD(MINUTE, 2310, @g0)),  -- 14:30
    (22, 2,  1, DATEADD(MINUTE, 2460, @g0)),  -- 17:00
    (23, 4,  1, DATEADD(MINUTE, 2640, @g0)),  -- 20:00
    (24, 8,  2, DATEADD(MINUTE, 2100, @g0)),  -- 11:00
    (25, 10, 2, DATEADD(MINUTE, 2280, @g0)),  -- 14:00
    (26, 7,  2, DATEADD(MINUTE, 2460, @g0)),  -- 17:00
    (27, 3,  2, DATEADD(MINUTE, 2610, @g0)),  -- 19:30
    (28, 12, 3, DATEADD(MINUTE, 2250, @g0)),  -- 13:30
    (29, 6,  3, DATEADD(MINUTE, 2430, @g0)),  -- 16:30
    (30, 9,  3, DATEADD(MINUTE, 2640, @g0)),  -- 20:00
    -- 3. gun
    (31, 12, 4, DATEADD(MINUTE, 3540, @g0)),  -- 11:00
    (32, 5,  4, DATEADD(MINUTE, 3720, @g0)),  -- 14:00
    (33, 1,  5, DATEADD(MINUTE, 3570, @g0)),  -- 11:30
    (34, 3,  5, DATEADD(MINUTE, 3780, @g0)),  -- 15:00
    (35, 2,  5, DATEADD(MINUTE, 4020, @g0)),  -- 19:00
    -- 4. gun
    (36, 10, 1, DATEADD(MINUTE, 5040, @g0)),  -- 12:00
    (37, 6,  1, DATEADD(MINUTE, 5220, @g0)),  -- 15:00
    (38, 9,  2, DATEADD(MINUTE, 5100, @g0)),  -- 13:00
    (39, 8,  2, DATEADD(MINUTE, 5280, @g0)),  -- 16:00
    (40, 4,  4, DATEADD(MINUTE, 5460, @g0));  -- 19:00
SET IDENTITY_INSERT dbo.SEANS OFF;
GO

-- 2.11 Biletler (104 adet) ---------------------------------------------------
-- (SeansNo, SiraNo, SutunNo, MusteriNo, TarifeNo, SatisGunOnce)
;WITH BiletGiris (SeansNo, SiraNo, SutunNo, MusteriNo, TarifeNo, SatisGunOnce) AS (
    SELECT * FROM (VALUES
        (1, 3, 4, 1, 1, 3), (1, 3, 5, 2, 1, 3), (1, 4, 4, 3, 2, 2), (1, 2, 6, 4, 3, 2),
        (2, 5, 5, 5, 1, 3), (2, 5, 6, 6, 1, 3), (2, 6, 5, 7, 4, 2),
        (3, 2, 3, 8, 2, 2), (3, 2, 4, 9, 2, 2), (3, 3, 3, 10, 1, 1), (3, 3, 4, 11, 5, 1),
        (4, 4, 2, 12, 1, 2), (4, 4, 3, 13, 1, 2), (4, 5, 2, 14, 2, 1), (4, 5, 3, 1, 4, 1),
        (5, 2, 2, 2, 3, 3), (5, 2, 3, 3, 3, 3), (5, 3, 2, 4, 1, 2),
        (6, 1, 4, 5, 2, 3), (6, 1, 5, 6, 2, 3), (6, 2, 4, 7, 1, 2), (6, 2, 5, 8, 1, 2),
        (7, 4, 3, 9, 1, 3), (7, 4, 4, 10, 1, 3), (7, 4, 5, 11, 3, 1),
        (8, 3, 6, 12, 1, 2), (8, 3, 7, 13, 1, 2), (8, 5, 4, 14, 2, 1),
        (9, 2, 2, 1, 1, 3), (9, 2, 3, 2, 2, 3), (9, 3, 2, 3, 1, 2),
        (10, 1, 3, 4, 1, 2), (10, 1, 4, 5, 1, 2), (10, 2, 3, 6, 5, 1),
        (11, 3, 3, 7, 2, 2), (11, 3, 4, 8, 2, 2),
        (12, 2, 2, 9, 3, 3), (12, 2, 3, 10, 3, 3), (12, 3, 2, 11, 1, 2),
        (13, 4, 3, 12, 1, 3), (13, 4, 4, 13, 1, 3), (13, 5, 3, 14, 2, 2), (13, 5, 4, 1, 2, 2),
        (14, 1, 5, 2, 1, 2), (14, 1, 6, 3, 1, 2), (14, 2, 5, 4, 4, 1),
        (15, 3, 4, 5, 2, 2), (15, 3, 5, 6, 2, 2), (15, 4, 4, 7, 1, 1),
        (16, 2, 4, 8, 1, 3), (16, 2, 5, 9, 1, 3), (16, 2, 6, 10, 2, 3), (16, 3, 4, 11, 1, 2), (16, 3, 5, 12, 4, 2),
        (17, 4, 3, 13, 1, 2), (17, 4, 4, 14, 1, 2), (17, 5, 3, 1, 2, 1),
        (18, 1, 5, 2, 1, 2), (18, 1, 6, 3, 1, 2), (18, 2, 5, 4, 3, 1),
        (19, 3, 7, 5, 1, 2), (19, 3, 8, 6, 1, 2), (19, 4, 7, 7, 2, 1),
        (20, 2, 2, 8, 1, 2), (20, 2, 3, 9, 1, 2), (20, 3, 2, 10, 2, 1),
        (21, 4, 4, 11, 1, 2), (21, 4, 5, 12, 4, 1), (21, 5, 4, 13, 1, 1),
        (22, 3, 6, 14, 2, 1), (22, 3, 7, 1, 2, 1),
        (23, 2, 4, 2, 1, 1), (23, 2, 5, 3, 5, 1),
        (24, 3, 3, 4, 1, 2), (24, 3, 4, 5, 3, 1),
        (25, 1, 2, 6, 1, 2), (25, 1, 3, 7, 4, 1), (25, 2, 2, 8, 2, 1),
        (26, 4, 5, 9, 1, 1), (26, 4, 6, 10, 1, 1),
        (27, 2, 7, 11, 2, 1), (27, 2, 8, 12, 2, 1),
        (28, 2, 4, 13, 1, 1), (28, 2, 5, 14, 1, 1), (28, 3, 4, 1, 5, 1),
        (29, 1, 2, 2, 1, 1), (29, 1, 3, 3, 2, 1),
        (30, 4, 3, 4, 3, 1), (30, 4, 4, 5, 3, 1),
        (31, 2, 3, 6, 1, 1), (31, 2, 4, 7, 1, 1),
        (32, 3, 5, 8, 2, 1), (32, 3, 6, 9, 2, 1), (32, 4, 5, 10, 1, 1),
        (33, 2, 2, 11, 1, 1), (33, 2, 3, 12, 4, 1),
        (34, 4, 6, 13, 1, 1), (34, 4, 7, 14, 1, 1),
        (35, 1, 8, 1, 2, 1), (35, 1, 9, 2, 2, 1),
        (40, 2, 5, 3, 1, 1), (40, 2, 6, 4, 1, 1)
    ) AS v(SeansNo, SiraNo, SutunNo, MusteriNo, TarifeNo, SatisGunOnce)
)
INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, SatisZamani)
SELECT b.SeansNo,
       k.KoltukNo,
       b.MusteriNo,
       b.TarifeNo,
       t.Fiyat,
       DATEADD(HOUR, 10, CAST(DATEADD(DAY, -b.SatisGunOnce, CAST(SYSDATETIME() AS date)) AS datetime2(0)))
FROM BiletGiris AS b
JOIN dbo.SEANS  AS s ON s.SeansNo = b.SeansNo
JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = b.SiraNo AND k.SutunNo = b.SutunNo
JOIN dbo.TARIFE AS t ON t.TarifeNo = b.TarifeNo;
GO

-- 2.12 Bilet hareket gecmisi (denetim tablosu icin baslangic kayitlari) -------
-- Satilmis her biletin SATIS hareketi
INSERT INTO dbo.BILET_HAREKET (BiletNo, SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, IslemTuru, IslemZamani)
SELECT BiletNo, SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, N'SATIS', SatisZamani
FROM dbo.BILET;

-- Gecmiste satilip iptal edilmis 6 biletin SATIS + IPTAL hareketleri
INSERT INTO dbo.BILET_HAREKET (BiletNo, SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, IslemTuru, IslemZamani) VALUES
    (9001, 5,  50, 5,  1, 180.00, N'SATIS', DATEADD(DAY, -4, SYSDATETIME())),
    (9001, 5,  50, 5,  1, 180.00, N'IPTAL', DATEADD(DAY, -3, SYSDATETIME())),
    (9002, 6,  62, 8,  2, 120.00, N'SATIS', DATEADD(DAY, -4, SYSDATETIME())),
    (9002, 6,  62, 8,  2, 120.00, N'IPTAL', DATEADD(DAY, -2, SYSDATETIME())),
    (9003, 12, 115, 11, 3, 100.00, N'SATIS', DATEADD(DAY, -5, SYSDATETIME())),
    (9003, 12, 115, 11, 3, 100.00, N'IPTAL', DATEADD(DAY, -3, SYSDATETIME())),
    (9004, 16, 158, 2,  1, 180.00, N'SATIS', DATEADD(DAY, -5, SYSDATETIME())),
    (9004, 16, 158, 2,  1, 180.00, N'IPTAL', DATEADD(DAY, -4, SYSDATETIME())),
    (9005, 24, 63, 13, 2, 120.00, N'SATIS', DATEADD(DAY, -3, SYSDATETIME())),
    (9005, 24, 63, 13, 2, 120.00, N'IPTAL', DATEADD(DAY, -1, SYSDATETIME())),
    (9006, 31, 123, 9, 1, 180.00, N'SATIS', DATEADD(DAY, -2, SYSDATETIME())),
    (9006, 31, 123, 9, 1, 180.00, N'IPTAL', DATEADD(DAY, -1, SYSDATETIME()));
GO

-- ============================================================================
-- 3. VERI ISLEME (UPDATE ve DELETE)
-- ============================================================================

SET NOCOUNT ON;
GO

-- ----------------------------------------------------------------------------
-- 3.1 UPDATE ornegi 1: Musteri iletisim bilgisini guncelleme
-- ----------------------------------------------------------------------------
PRINT N'--- 3.1 UPDATE oncesi MUSTERI (MusteriNo = 3) ---';
SELECT MusteriNo, Ad, Soyad, Eposta, Telefon
FROM dbo.MUSTERI
WHERE MusteriNo = 3;

UPDATE dbo.MUSTERI
SET Telefon = '05001119999'
WHERE MusteriNo = 3;

PRINT N'--- 3.1 UPDATE sonrasi MUSTERI (MusteriNo = 3) ---';
SELECT MusteriNo, Ad, Soyad, Eposta, Telefon
FROM dbo.MUSTERI
WHERE MusteriNo = 3;
GO

-- ----------------------------------------------------------------------------
-- 3.2 UPDATE ornegi 2: Seans 40'in baslangic saatini 30 dakika erteleme
--     (Salon 4'te o gun baska seans yoktur; cakisma olusmaz.)
-- ----------------------------------------------------------------------------
PRINT N'--- 3.2 UPDATE oncesi SEANS (SeansNo = 40) ---';
SELECT SeansNo, FilmNo, SalonNo, BaslangicZamani
FROM dbo.SEANS
WHERE SeansNo = 40;

UPDATE dbo.SEANS
SET BaslangicZamani = DATEADD(MINUTE, 30, BaslangicZamani)
WHERE SeansNo = 40;

PRINT N'--- 3.2 UPDATE sonrasi SEANS (SeansNo = 40) ---';
SELECT SeansNo, FilmNo, SalonNo, BaslangicZamani
FROM dbo.SEANS
WHERE SeansNo = 40;
GO

-- ----------------------------------------------------------------------------
-- 3.3 DELETE ornegi: Seans 25'teki bir bileti iptal etme (koltuk bosalir)
-- ----------------------------------------------------------------------------
PRINT N'--- 3.3 DELETE oncesi Seans 25 biletleri ---';
SELECT b.BiletNo, k.SiraNo, k.SutunNo, m.Ad + N' ' + m.Soyad AS Musteri, b.BirimFiyat
FROM dbo.BILET AS b
JOIN dbo.KOLTUK AS k  ON k.KoltukNo = b.KoltukNo
JOIN dbo.MUSTERI AS m ON m.MusteriNo = b.MusteriNo
WHERE b.SeansNo = 25
ORDER BY k.SiraNo, k.SutunNo;

DELETE FROM dbo.BILET
WHERE SeansNo = 25
  AND KoltukNo = (
      SELECT k.KoltukNo
      FROM dbo.SEANS AS s
      JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
      WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 2
  );

PRINT N'--- 3.3 DELETE sonrasi Seans 25 biletleri ---';
SELECT b.BiletNo, k.SiraNo, k.SutunNo, m.Ad + N' ' + m.Soyad AS Musteri, b.BirimFiyat
FROM dbo.BILET AS b
JOIN dbo.KOLTUK AS k  ON k.KoltukNo = b.KoltukNo
JOIN dbo.MUSTERI AS m ON m.MusteriNo = b.MusteriNo
WHERE b.SeansNo = 25
ORDER BY k.SiraNo, k.SutunNo;
GO

-- ============================================================================
-- 4. SORGULAR (S1 - S13)
-- ============================================================================

SET NOCOUNT ON;
GO

-- ----------------------------------------------------------------------------
-- S1: Yaklasan seans programi (film adi, salon, baslangic ve bitis zamani)
--     Kullanilan yapilar: INNER JOIN (3 tablo), DATEADD, WHERE, ORDER BY
-- ----------------------------------------------------------------------------
PRINT N'--- S1: Yaklasan seans programi ---';
SELECT s.SeansNo,
       f.FilmAdi,
       sa.SalonAdi,
       s.BaslangicZamani,
       DATEADD(MINUTE, f.SureDk, s.BaslangicZamani) AS BitisZamani,
       f.YasSiniri
FROM dbo.SEANS AS s
INNER JOIN dbo.FILM  AS f  ON f.FilmNo = s.FilmNo
INNER JOIN dbo.SALON AS sa ON sa.SalonNo = s.SalonNo
WHERE s.BaslangicZamani >= SYSDATETIME()
ORDER BY s.BaslangicZamani;
GO

-- ----------------------------------------------------------------------------
-- S2: Filmler ve turleri (FILM - FILM_TUR - TUR coka-cok iliskisi)
--     Kullanilan yapilar: INNER JOIN, GROUP BY, STRING_AGG
-- ----------------------------------------------------------------------------
PRINT N'--- S2: Filmler ve turleri ---';
SELECT f.FilmNo,
       f.FilmAdi,
       STRING_AGG(t.TurAdi, N', ') WITHIN GROUP (ORDER BY t.TurAdi) AS Turler
FROM dbo.FILM AS f
INNER JOIN dbo.FILM_TUR AS ft ON ft.FilmNo = f.FilmNo
INNER JOIN dbo.TUR      AS t  ON t.TurNo = ft.TurNo
GROUP BY f.FilmNo, f.FilmAdi
ORDER BY f.FilmAdi;
GO

-- ----------------------------------------------------------------------------
-- S3: Film kadrosu (FILM - FILM_OYUNCU - OYUNCU coka-cok iliskisi)
--     Kullanilan yapilar: INNER JOIN (3 tablo), metin birlestirme (+)
-- ----------------------------------------------------------------------------
PRINT N'--- S3: Film kadrosu ---';
SELECT f.FilmAdi,
       o.Ad + N' ' + o.Soyad AS Oyuncu,
       fo.RolAdi
FROM dbo.FILM AS f
INNER JOIN dbo.FILM_OYUNCU AS fo ON fo.FilmNo = f.FilmNo
INNER JOIN dbo.OYUNCU      AS o  ON o.OyuncuNo = fo.OyuncuNo
ORDER BY f.FilmAdi, fo.RolAdi;
GO

-- ----------------------------------------------------------------------------
-- S4: Film bazinda satilan bilet sayisi ve hasilar
--     LEFT JOIN sayesinde hic seansi/satisi olmayan film de 0 ile listelenir.
--     Kullanilan yapilar: LEFT JOIN, GROUP BY, COUNT, SUM, COALESCE
-- ----------------------------------------------------------------------------
PRINT N'--- S4: Film bazinda bilet sayisi ve hasilat ---';
SELECT f.FilmAdi,
       COUNT(b.BiletNo) AS SatilanBilet,
       COALESCE(SUM(b.BirimFiyat), 0) AS Hasilat
FROM dbo.FILM AS f
LEFT JOIN dbo.SEANS AS s ON s.FilmNo = f.FilmNo
LEFT JOIN dbo.BILET AS b ON b.SeansNo = s.SeansNo
GROUP BY f.FilmNo, f.FilmAdi
ORDER BY Hasilat DESC, f.FilmAdi;
GO

-- ----------------------------------------------------------------------------
-- S5: Salon kapasiteleri (KOLTUK tablosundan) ve koltuk tipi dagilimi
--     Kullanilan yapilar: INNER JOIN, GROUP BY, COUNT, SUM(CASE ...)
-- ----------------------------------------------------------------------------
PRINT N'--- S5: Salon kapasiteleri ve koltuk tipleri ---';
SELECT sa.SalonAdi,
       sa.SalonTipi,
       COUNT(k.KoltukNo) AS Kapasite,
       SUM(CASE WHEN k.KoltukTipi = N'VIP'     THEN 1 ELSE 0 END) AS VipKoltuk,
       SUM(CASE WHEN k.KoltukTipi = N'Engelli' THEN 1 ELSE 0 END) AS EngelliKoltuk
FROM dbo.SALON AS sa
INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = sa.SalonNo
GROUP BY sa.SalonNo, sa.SalonAdi, sa.SalonTipi
ORDER BY sa.SalonNo;
GO

-- ----------------------------------------------------------------------------
-- S6: Yaklasan seanslarin doluluk orani (en dolu olanlar)
--     Kullanilan yapilar: INNER JOIN, LEFT JOIN, GROUP BY, HAVING, COUNT,
--                         CAST / ondalik bolme
-- ----------------------------------------------------------------------------
PRINT N'--- S6: Seans doluluk oranlari (satis olanlar) ---';
SELECT s.SeansNo,
       f.FilmAdi,
       sa.SalonAdi,
       s.BaslangicZamani,
       COUNT(k.KoltukNo) AS Kapasite,
       COUNT(b.BiletNo) AS Satilan,
       COUNT(k.KoltukNo) - COUNT(b.BiletNo) AS Bos,
       CAST(COUNT(b.BiletNo) * 100.0 / COUNT(k.KoltukNo) AS decimal(5, 2)) AS DolulukYuzde
FROM dbo.SEANS AS s
INNER JOIN dbo.FILM  AS f  ON f.FilmNo = s.FilmNo
INNER JOIN dbo.SALON AS sa ON sa.SalonNo = s.SalonNo
INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
LEFT JOIN dbo.BILET AS b ON b.SeansNo = s.SeansNo AND b.KoltukNo = k.KoltukNo
WHERE s.BaslangicZamani >= SYSDATETIME()
GROUP BY s.SeansNo, f.FilmAdi, sa.SalonAdi, s.BaslangicZamani
HAVING COUNT(b.BiletNo) > 0
ORDER BY DolulukYuzde DESC, s.BaslangicZamani;
GO

-- ----------------------------------------------------------------------------
-- S7: Gunluk bilet adedi ve ciro
--     Kullanilan yapilar: CAST (tarih fonksiyonu), GROUP BY, COUNT, SUM
-- ----------------------------------------------------------------------------
PRINT N'--- S7: Gunluk bilet adedi ve ciro ---';
SELECT CAST(b.SatisZamani AS date) AS SatisGunu,
       COUNT(*) AS BiletSayisi,
       SUM(b.BirimFiyat) AS GunlukCiro
FROM dbo.BILET AS b
GROUP BY CAST(b.SatisZamani AS date)
ORDER BY SatisGunu;
GO

-- ----------------------------------------------------------------------------
-- S8: Tarife bazinda satis dagilimi
--     Kullanilan yapilar: LEFT JOIN, GROUP BY, COUNT, SUM, AVG
-- ----------------------------------------------------------------------------
PRINT N'--- S8: Tarife bazinda satis dagilimi ---';
SELECT t.TarifeAdi,
       COUNT(b.BiletNo) AS BiletSayisi,
       COALESCE(SUM(b.BirimFiyat), 0) AS ToplamTutar,
       COALESCE(AVG(b.BirimFiyat), 0) AS OrtalamaFiyat
FROM dbo.TARIFE AS t
LEFT JOIN dbo.BILET AS b ON b.TarifeNo = t.TarifeNo
GROUP BY t.TarifeNo, t.TarifeAdi
ORDER BY BiletSayisi DESC, t.TarifeAdi;
GO

-- ----------------------------------------------------------------------------
-- S9: Hic seansi olmayan filmler (alt sorgu: NOT EXISTS)
-- ----------------------------------------------------------------------------
PRINT N'--- S9: Hic seansi olmayan filmler ---';
SELECT f.FilmNo, f.FilmAdi, f.VizyonTarihi
FROM dbo.FILM AS f
WHERE NOT EXISTS (
    SELECT 1 FROM dbo.SEANS AS s WHERE s.FilmNo = f.FilmNo
)
ORDER BY f.FilmAdi;
GO

-- ----------------------------------------------------------------------------
-- S10: Toplam harcamasi ortalama bilet fiyatinin uzerinde olan musteriler
--      Kullanilan yapilar: INNER JOIN, GROUP BY, HAVING, skaler alt sorgu
-- ----------------------------------------------------------------------------
PRINT N'--- S10: Ortalama bilet fiyatinin uzerinde harcama yapan musteriler ---';
SELECT m.MusteriNo,
       m.Ad + N' ' + m.Soyad AS Musteri,
       COUNT(*) AS BiletSayisi,
       SUM(b.BirimFiyat) AS ToplamHarcama
FROM dbo.MUSTERI AS m
INNER JOIN dbo.BILET AS b ON b.MusteriNo = m.MusteriNo
GROUP BY m.MusteriNo, m.Ad, m.Soyad
HAVING SUM(b.BirimFiyat) > (SELECT AVG(BirimFiyat) FROM dbo.BILET)
ORDER BY ToplamHarcama DESC, Musteri;
GO

-- ----------------------------------------------------------------------------
-- S11: Filmlerin vizyon tarihi ve suresi uzerinde metin/tarih fonksiyonlari
--      Kullanilan yapilar: FORMAT, YEAR, MONTH, LEN, SUBSTRING, CONCAT
-- ----------------------------------------------------------------------------
PRINT N'--- S11: Vizyon tarihi ve sure bicimlendirme ---';
SELECT f.FilmAdi,
       FORMAT(f.VizyonTarihi, N'dd MMMM yyyy, dddd', N'tr-TR') AS VizyonTarihiUzun,
       YEAR(f.VizyonTarihi) AS VizyonYili,
       MONTH(f.VizyonTarihi) AS VizyonAyi,
       LEN(f.FilmAdi) AS AdUzunlugu,
       CONCAT(f.SureDk / 60, N' sa ', f.SureDk % 60, N' dk') AS Sure
FROM dbo.FILM AS f
ORDER BY f.VizyonTarihi;
GO

-- ----------------------------------------------------------------------------
-- S12: Hic bilet almamis musteriler (LEFT JOIN ... IS NULL)
-- ----------------------------------------------------------------------------
PRINT N'--- S12: Hic bilet almamis musteriler ---';
SELECT m.MusteriNo,
       m.Ad + N' ' + m.Soyad AS Musteri,
       m.Eposta,
       FORMAT(m.KayitTarihi, N'dd.MM.yyyy') AS KayitTarihi
FROM dbo.MUSTERI AS m
LEFT JOIN dbo.BILET AS b ON b.MusteriNo = m.MusteriNo
WHERE b.BiletNo IS NULL
ORDER BY m.MusteriNo;
GO

-- ----------------------------------------------------------------------------
-- S13: Filmlerin oyuncu ve tur sayilari (iliskili alt sorgular)
-- ----------------------------------------------------------------------------
PRINT N'--- S13: Filmlerin oyuncu ve tur sayilari ---';
SELECT f.FilmAdi,
       (SELECT COUNT(*) FROM dbo.FILM_OYUNCU AS fo WHERE fo.FilmNo = f.FilmNo) AS OyuncuSayisi,
       (SELECT COUNT(*) FROM dbo.FILM_TUR    AS ft WHERE ft.FilmNo = f.FilmNo) AS TurSayisi
FROM dbo.FILM AS f
ORDER BY OyuncuSayisi DESC, f.FilmAdi;
GO

-- ============================================================================
-- 5. GORUNUMLER VE INDEKSLER
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 5.1 vw_SeansProgrami: seans programi + kapasite + satilan/bos koltuk
--     Gise gorevlisi ve uygulama seans listesini bu gorunumden okur.
-- ----------------------------------------------------------------------------
CREATE VIEW dbo.vw_SeansProgrami
AS
SELECT s.SeansNo,
       f.FilmNo,
       f.FilmAdi,
       f.SureDk,
       f.YasSiniri,
       sa.SalonNo,
       sa.SalonAdi,
       sa.SalonTipi,
       s.BaslangicZamani,
       DATEADD(MINUTE, f.SureDk, s.BaslangicZamani) AS BitisZamani,
       (SELECT COUNT(*) FROM dbo.KOLTUK AS k WHERE k.SalonNo = s.SalonNo) AS Kapasite,
       (SELECT COUNT(*) FROM dbo.BILET  AS b WHERE b.SeansNo = s.SeansNo) AS SatilanKoltuk,
       (SELECT COUNT(*) FROM dbo.KOLTUK AS k WHERE k.SalonNo = s.SalonNo)
         - (SELECT COUNT(*) FROM dbo.BILET AS b WHERE b.SeansNo = s.SeansNo) AS BosKoltuk
FROM dbo.SEANS AS s
INNER JOIN dbo.FILM  AS f  ON f.FilmNo = s.FilmNo
INNER JOIN dbo.SALON AS sa ON sa.SalonNo = s.SalonNo;
GO

-- ----------------------------------------------------------------------------
-- 5.2 vw_FilmKadrosu: film - oyuncu - rol listesi
-- ----------------------------------------------------------------------------
CREATE VIEW dbo.vw_FilmKadrosu
AS
SELECT f.FilmNo,
       f.FilmAdi,
       o.OyuncuNo,
       o.Ad + N' ' + o.Soyad AS OyuncuAdSoyad,
       fo.RolAdi
FROM dbo.FILM AS f
INNER JOIN dbo.FILM_OYUNCU AS fo ON fo.FilmNo = f.FilmNo
INNER JOIN dbo.OYUNCU      AS o  ON o.OyuncuNo = fo.OyuncuNo;
GO

-- ----------------------------------------------------------------------------
-- 5.3 vw_FilmOzet: film bilgileri + tur listesi + oyuncu/seans sayilari
-- ----------------------------------------------------------------------------
CREATE VIEW dbo.vw_FilmOzet
AS
SELECT f.FilmNo,
       f.FilmAdi,
       f.SureDk,
       f.VizyonTarihi,
       f.YasSiniri,
       f.Dil,
       f.Yonetmen,
       f.Ozet,
       (SELECT STRING_AGG(t.TurAdi, N', ') WITHIN GROUP (ORDER BY t.TurAdi)
        FROM dbo.FILM_TUR AS ft
        INNER JOIN dbo.TUR AS t ON t.TurNo = ft.TurNo
        WHERE ft.FilmNo = f.FilmNo) AS Turler,
       (SELECT COUNT(*) FROM dbo.FILM_OYUNCU AS fo WHERE fo.FilmNo = f.FilmNo) AS OyuncuSayisi,
       (SELECT COUNT(*) FROM dbo.SEANS AS s WHERE s.FilmNo = f.FilmNo) AS SeansSayisi
FROM dbo.FILM AS f;
GO

-- ----------------------------------------------------------------------------
-- 5.4 vw_SalonDoluluk: seans bazinda kapasite, satilan, bos ve doluluk yuzdesi
-- ----------------------------------------------------------------------------
CREATE VIEW dbo.vw_SalonDoluluk
AS
SELECT s.SeansNo,
       f.FilmAdi,
       sa.SalonAdi,
       s.BaslangicZamani,
       COUNT(k.KoltukNo) AS Kapasite,
       COUNT(b.BiletNo) AS Satilan,
       COUNT(k.KoltukNo) - COUNT(b.BiletNo) AS Bos,
       CAST(COUNT(b.BiletNo) * 100.0 / NULLIF(COUNT(k.KoltukNo), 0) AS decimal(5, 2)) AS DolulukYuzde
FROM dbo.SEANS AS s
INNER JOIN dbo.FILM  AS f  ON f.FilmNo = s.FilmNo
INNER JOIN dbo.SALON AS sa ON sa.SalonNo = s.SalonNo
INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
LEFT JOIN dbo.BILET AS b ON b.SeansNo = s.SeansNo AND b.KoltukNo = k.KoltukNo
GROUP BY s.SeansNo, f.FilmAdi, sa.SalonAdi, s.BaslangicZamani;
GO

-- ----------------------------------------------------------------------------
-- 5.5 vw_GunlukCiro: gunluk bilet sayisi, ciro ve farkli musteri sayisi
-- ----------------------------------------------------------------------------
CREATE VIEW dbo.vw_GunlukCiro
AS
SELECT CAST(b.SatisZamani AS date) AS SatisGunu,
       COUNT(*) AS BiletSayisi,
       SUM(b.BirimFiyat) AS Ciro,
       COUNT(DISTINCT b.MusteriNo) AS MusteriSayisi
FROM dbo.BILET AS b
GROUP BY CAST(b.SatisZamani AS date);
GO

-- ----------------------------------------------------------------------------
-- 5.6 Indeksler
-- ----------------------------------------------------------------------------

-- S1 / uygulamadaki "yaklasan seanslar" sorgusu tarih araligina gore filtreler.
CREATE INDEX IX_SEANS_BaslangicZamani
    ON dbo.SEANS (BaslangicZamani)
    INCLUDE (FilmNo, SalonNo);
GO

-- Musteri bilet gecmisi (usp_MusteriBiletleri) ve musteri bazli raporlar.
CREATE INDEX IX_BILET_MusteriNo
    ON dbo.BILET (MusteriNo)
    INCLUDE (SeansNo, TarifeNo, BirimFiyat);
GO

-- Tarife bazinda satis/ciro raporlari (S8).
CREATE INDEX IX_BILET_TarifeNo
    ON dbo.BILET (TarifeNo)
    INCLUDE (BirimFiyat);
GO

-- ============================================================================
-- 5b. GORUNUM ORNEKLERI
-- ============================================================================

SET NOCOUNT ON;
GO

PRINT N'--- 5b.1 vw_SeansProgrami (yaklasan 5 seans) ---';
SELECT TOP (5) SeansNo, FilmAdi, SalonAdi, BaslangicZamani, BitisZamani, Kapasite, SatilanKoltuk, BosKoltuk
FROM dbo.vw_SeansProgrami
WHERE BaslangicZamani >= SYSDATETIME()
ORDER BY BaslangicZamani;
GO

PRINT N'--- 5b.2 vw_FilmOzet ---';
SELECT FilmNo, FilmAdi, Turler, SureDk, YasSiniri, OyuncuSayisi, SeansSayisi
FROM dbo.vw_FilmOzet
ORDER BY FilmAdi;
GO

PRINT N'--- 5b.3 vw_FilmKadrosu (ilk 8 satir) ---';
SELECT TOP (8) FilmAdi, OyuncuAdSoyad, RolAdi
FROM dbo.vw_FilmKadrosu
ORDER BY FilmAdi, RolAdi;
GO

PRINT N'--- 5b.4 vw_SalonDoluluk (en dolu 5 seans) ---';
SELECT TOP (5) SeansNo, FilmAdi, SalonAdi, BaslangicZamani, Kapasite, Satilan, Bos, DolulukYuzde
FROM dbo.vw_SalonDoluluk
WHERE BaslangicZamani >= SYSDATETIME()
ORDER BY DolulukYuzde DESC, BaslangicZamani;
GO

PRINT N'--- 5b.5 vw_GunlukCiro ---';
SELECT SatisGunu, BiletSayisi, Ciro, MusteriSayisi
FROM dbo.vw_GunlukCiro
ORDER BY SatisGunu;
GO

-- ============================================================================
-- 6a. FONKSIYONLAR, SAKLI YORDAMLAR VE TETIKLEYICILER (nesne tanimlari)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 6a.1 Skaler fonksiyon: seansin bitis zamanini hesaplar
-- ----------------------------------------------------------------------------
CREATE FUNCTION dbo.fn_SeansBitisZamani (@SeansNo int)
RETURNS datetime2(0)
AS
BEGIN
    DECLARE @Bitis datetime2(0);

    SELECT @Bitis = DATEADD(MINUTE, f.SureDk, s.BaslangicZamani)
    FROM dbo.SEANS AS s
    INNER JOIN dbo.FILM AS f ON f.FilmNo = s.FilmNo
    WHERE s.SeansNo = @SeansNo;

    RETURN @Bitis;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.2 Tablo degerli (inline) fonksiyon: seansin bos koltuklari
-- ----------------------------------------------------------------------------
CREATE FUNCTION dbo.fn_SeansBosKoltuklar (@SeansNo int)
RETURNS TABLE
AS
RETURN
(
    SELECT k.KoltukNo,
           k.SalonNo,
           k.SiraNo,
           k.SutunNo,
           k.KoltukTipi
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
    WHERE s.SeansNo = @SeansNo
      AND NOT EXISTS (
          SELECT 1
          FROM dbo.BILET AS b
          WHERE b.SeansNo = s.SeansNo AND b.KoltukNo = k.KoltukNo
      )
);
GO

-- ----------------------------------------------------------------------------
-- 6a.3 Sakli yordam: usp_SeansEkle
--      Ayni salonda zamanlari cakisan iki seans eklenmesini engeller.
--      Is kurali: IK5
-- ----------------------------------------------------------------------------
CREATE PROCEDURE dbo.usp_SeansEkle
    @FilmNo          int,
    @SalonNo         smallint,
    @BaslangicZamani datetime2(0),
    @YeniSeansNo     int OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @SureDk smallint, @Bitis datetime2(0);

    IF NOT EXISTS (SELECT 1 FROM dbo.FILM WHERE FilmNo = @FilmNo)
        THROW 51001, N'Film bulunamadı.', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.SALON WHERE SalonNo = @SalonNo)
        THROW 51002, N'Salon bulunamadı.', 1;

    IF @BaslangicZamani <= SYSDATETIME()
        THROW 51003, N'Seans başlangıç zamanı gelecekte olmalıdır.', 1;

    SELECT @SureDk = SureDk FROM dbo.FILM WHERE FilmNo = @FilmNo;
    SET @Bitis = DATEADD(MINUTE, @SureDk, @BaslangicZamani);

    BEGIN TRY
        BEGIN TRANSACTION;

        IF EXISTS (
            SELECT 1
            FROM dbo.SEANS AS s
            INNER JOIN dbo.FILM AS f ON f.FilmNo = s.FilmNo
            WHERE s.SalonNo = @SalonNo
              AND @BaslangicZamani < DATEADD(MINUTE, f.SureDk, s.BaslangicZamani)
              AND s.BaslangicZamani < @Bitis
        )
            THROW 51004, N'Bu salonda seçilen zaman aralığında başka bir seans bulunmaktadır.', 1;

        INSERT INTO dbo.SEANS (FilmNo, SalonNo, BaslangicZamani)
        VALUES (@FilmNo, @SalonNo, @BaslangicZamani);

        SET @YeniSeansNo = CAST(SCOPE_IDENTITY() AS int);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.4 Sakli yordam: usp_BiletSat
--      Bilet fiyatini TARIFE tablosundan alir; koltuk-seans uyumunu, seansin
--      baslamamis olmasini ve ayni koltuğun ikinci kez satilmamasini denetler.
--      Is kurallari: IK1, IK2, IK3, IK6
-- ----------------------------------------------------------------------------
CREATE PROCEDURE dbo.usp_BiletSat
    @SeansNo   int,
    @KoltukNo  int,
    @MusteriNo int,
    @TarifeNo  smallint
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @Baslangic   datetime2(0),
            @SalonNo     smallint,
            @KoltukSalon smallint,
            @Fiyat       decimal(10, 2),
            @BiletNo     int;

    IF NOT EXISTS (SELECT 1 FROM dbo.SEANS WHERE SeansNo = @SeansNo)
        THROW 52001, N'Seans bulunamadı.', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.MUSTERI WHERE MusteriNo = @MusteriNo)
        THROW 52002, N'Müşteri bulunamadı.', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.TARIFE WHERE TarifeNo = @TarifeNo)
        THROW 52003, N'Tarife bulunamadı.', 1;

    IF NOT EXISTS (SELECT 1 FROM dbo.KOLTUK WHERE KoltukNo = @KoltukNo)
        THROW 52004, N'Koltuk bulunamadı.', 1;

    SELECT @Baslangic = BaslangicZamani, @SalonNo = SalonNo
    FROM dbo.SEANS
    WHERE SeansNo = @SeansNo;

    SELECT @KoltukSalon = SalonNo
    FROM dbo.KOLTUK
    WHERE KoltukNo = @KoltukNo;

    IF @Baslangic <= SYSDATETIME()
        THROW 52005, N'Başlamış veya geçmiş bir seansa bilet satılamaz.', 1;

    IF @KoltukSalon <> @SalonNo
        THROW 52006, N'Seçilen koltuk bu seansın salonuna ait değil.', 1;

    SELECT @Fiyat = Fiyat
    FROM dbo.TARIFE
    WHERE TarifeNo = @TarifeNo;

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
        VALUES (@SeansNo, @KoltukNo, @MusteriNo, @TarifeNo, @Fiyat);

        SET @BiletNo = CAST(SCOPE_IDENTITY() AS int);

        COMMIT TRANSACTION;

        SELECT @BiletNo     AS BiletNo,
               @SeansNo     AS SeansNo,
               @KoltukNo    AS KoltukNo,
               @Fiyat       AS BirimFiyat,
               N'Satış tamamlandı.' AS Mesaj;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

        IF ERROR_NUMBER() IN (2601, 2627)
            THROW 52007, N'Bu koltuk bu seans için zaten satılmış.', 1;

        THROW;
    END CATCH;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.5 Sakli yordam: usp_BiletIptal
--      Baslamis seansin biletini iptal etmez; iptal edilen bilet denetim
--      tablosuna tetikleyici ile IPTAL olarak yazilir.
--      Is kurallari: IK6, IK8
-- ----------------------------------------------------------------------------
CREATE PROCEDURE dbo.usp_BiletIptal
    @BiletNo int
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @SeansNo int, @Baslangic datetime2(0);

    IF NOT EXISTS (SELECT 1 FROM dbo.BILET WHERE BiletNo = @BiletNo)
        THROW 53001, N'Bilet bulunamadı.', 1;

    SELECT @SeansNo = b.SeansNo, @Baslangic = s.BaslangicZamani
    FROM dbo.BILET AS b
    INNER JOIN dbo.SEANS AS s ON s.SeansNo = b.SeansNo
    WHERE b.BiletNo = @BiletNo;

    IF @Baslangic <= SYSDATETIME()
        THROW 53002, N'Başlamış veya geçmiş bir seansın bileti iptal edilemez.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        DELETE FROM dbo.BILET WHERE BiletNo = @BiletNo;

        COMMIT TRANSACTION;

        SELECT @BiletNo AS IptalEdilenBiletNo,
               @SeansNo AS SeansNo,
               N'Bilet iptal edildi.' AS Mesaj;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.6 Sakli yordam: usp_MusteriEkle
--      Ayni e-posta ile ikinci musteri kaydini engeller.
-- ----------------------------------------------------------------------------
CREATE PROCEDURE dbo.usp_MusteriEkle
    @Ad      nvarchar(40),
    @Soyad   nvarchar(40),
    @Eposta  nvarchar(120),
    @Telefon char(11)
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM dbo.MUSTERI WHERE Eposta = @Eposta)
        THROW 54001, N'Bu e-posta adresiyle kayıtlı bir müşteri zaten var.', 1;

    INSERT INTO dbo.MUSTERI (Ad, Soyad, Eposta, Telefon)
    VALUES (@Ad, @Soyad, @Eposta, @Telefon);

    SELECT CAST(SCOPE_IDENTITY() AS int) AS MusteriNo;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.7 Sakli yordam: usp_MusteriBiletleri (raporlama)
-- ----------------------------------------------------------------------------
CREATE PROCEDURE dbo.usp_MusteriBiletleri
    @MusteriNo int
AS
BEGIN
    SET NOCOUNT ON;

    SELECT b.BiletNo,
           f.FilmAdi,
           sa.SalonAdi,
           se.BaslangicZamani,
           k.SiraNo,
           k.SutunNo,
           t.TarifeAdi,
           b.BirimFiyat,
           b.SatisZamani
    FROM dbo.BILET AS b
    INNER JOIN dbo.SEANS   AS se ON se.SeansNo = b.SeansNo
    INNER JOIN dbo.FILM    AS f  ON f.FilmNo = se.FilmNo
    INNER JOIN dbo.SALON   AS sa ON sa.SalonNo = se.SalonNo
    INNER JOIN dbo.KOLTUK  AS k  ON k.KoltukNo = b.KoltukNo
    INNER JOIN dbo.TARIFE  AS t  ON t.TarifeNo = b.TarifeNo
    WHERE b.MusteriNo = @MusteriNo
    ORDER BY se.BaslangicZamani DESC;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.8 Tetikleyici: TR_BILET_KuralKontrol
--      Dogrudan INSERT/UPDATE ile de olsa sunlari denetler:
--        - Koltuk, seansin salonuna ait olmali                        (IK2)
--        - Birim fiyat, tarifenin guncel fiyatina esit olmali         (IK3)
--        - Baslamis/gecmis seansa bilet yazilamaz                     (IK6)
-- ----------------------------------------------------------------------------
CREATE TRIGGER dbo.TR_BILET_KuralKontrol
ON dbo.BILET
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        INNER JOIN dbo.SEANS  AS s ON s.SeansNo = i.SeansNo
        INNER JOIN dbo.KOLTUK AS k ON k.KoltukNo = i.KoltukNo
        WHERE k.SalonNo <> s.SalonNo
    )
        THROW 51010, N'Seçilen koltuk, seansın yapıldığı salona ait değildir.', 1;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        INNER JOIN dbo.TARIFE AS t ON t.TarifeNo = i.TarifeNo
        WHERE i.BirimFiyat <> t.Fiyat
    )
        THROW 51011, N'Bilet birim fiyatı, seçilen tarifenin güncel fiyatından farklı olamaz.', 1;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        INNER JOIN dbo.SEANS AS s ON s.SeansNo = i.SeansNo
        WHERE s.BaslangicZamani <= SYSDATETIME()
    )
        THROW 51012, N'Başlamış veya geçmiş bir seansa bilet satılamaz.', 1;
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.9 Tetikleyici: TR_BILET_HareketKaydi (denetim / audit)
--      BILET tablosundaki her ekleme, guncelleme ve silmeyi BILET_HAREKET'e yazar.
--      Is kurali: IK8
-- ----------------------------------------------------------------------------
CREATE TRIGGER dbo.TR_BILET_HareketKaydi
ON dbo.BILET
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    -- Ekleme (SATIS) ve guncelleme (GUNCELLE)
    INSERT INTO dbo.BILET_HAREKET
        (BiletNo, SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, IslemTuru, IslemZamani)
    SELECT i.BiletNo, i.SeansNo, i.KoltukNo, i.MusteriNo, i.TarifeNo, i.BirimFiyat,
           CASE WHEN d.BiletNo IS NULL THEN N'SATIS' ELSE N'GUNCELLE' END,
           SYSDATETIME()
    FROM inserted AS i
    LEFT JOIN deleted AS d ON d.BiletNo = i.BiletNo;

    -- Silme (IPTAL)
    INSERT INTO dbo.BILET_HAREKET
        (BiletNo, SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat, IslemTuru, IslemZamani)
    SELECT d.BiletNo, d.SeansNo, d.KoltukNo, d.MusteriNo, d.TarifeNo, d.BirimFiyat,
           N'IPTAL',
           SYSDATETIME()
    FROM deleted AS d
    WHERE NOT EXISTS (SELECT 1 FROM inserted AS i WHERE i.BiletNo = d.BiletNo);
END;
GO

-- ----------------------------------------------------------------------------
-- 6a.10 Tetikleyici: TR_SEANS_Cakisma
--       Ayni salonda zaman araliklari cakisan seanslari dogrudan INSERT/UPDATE
--       denemelerinde de engeller.
--       Is kurali: IK5
-- ----------------------------------------------------------------------------
CREATE TRIGGER dbo.TR_SEANS_Cakisma
ON dbo.SEANS
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (
        SELECT 1
        FROM inserted AS i
        INNER JOIN dbo.FILM  AS fi ON fi.FilmNo = i.FilmNo
        INNER JOIN dbo.SEANS AS s  ON s.SalonNo = i.SalonNo AND s.SeansNo <> i.SeansNo
        INNER JOIN dbo.FILM  AS fs ON fs.FilmNo = s.FilmNo
        WHERE i.BaslangicZamani < DATEADD(MINUTE, fs.SureDk, s.BaslangicZamani)
          AND s.BaslangicZamani < DATEADD(MINUTE, fi.SureDk, i.BaslangicZamani)
    )
        THROW 51020, N'Aynı salonda zamanları çakışan iki seans olamaz.', 1;
END;
GO

-- ============================================================================
-- 6b. ORNEK CALISTIRMALAR (fonksiyon, yordam ve tetikleyiciler + kural ihlalleri)
--     Bilerek yapilan hatali denemeler TRY/CATCH icinde yakalanir; betik
--     kesilmeden devam eder ve SQL Server'in dondurdugu hata mesaji yazdirilir.
-- ============================================================================

SET NOCOUNT ON;
GO

-- 6b.1 Skaler fonksiyon: seans bitis zamani ---------------------------------
PRINT N'--- 6b.1 fn_SeansBitisZamani(1) ---';
SELECT dbo.fn_SeansBitisZamani(1) AS Seans1BitisZamani;
GO

-- 6b.2 Tablo degerli fonksiyon: bos koltuklar --------------------------------
PRINT N'--- 6b.2 fn_SeansBosKoltuklar(25): bos koltuk sayisi ve ilk 5 koltuk ---';
SELECT COUNT(*) AS BosKoltukSayisi FROM dbo.fn_SeansBosKoltuklar(25);
SELECT TOP (5) KoltukNo, SiraNo, SutunNo, KoltukTipi
FROM dbo.fn_SeansBosKoltuklar(25)
ORDER BY SiraNo, SutunNo;
GO

-- 6b.3 usp_SeansEkle: gecerli seans ekleme (Film 11 ilk kez programa girer) ---
PRINT N'--- 6b.3 usp_SeansEkle: basarili ekleme ---';
DECLARE @YeniSeans int;
DECLARE @YeniTarih datetime2(0) = DATEADD(MINUTE, 1140,
    DATEADD(DAY, 5, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0))));  -- 5 gun sonra 19:00

EXEC dbo.usp_SeansEkle
    @FilmNo = 11, @SalonNo = 2, @BaslangicZamani = @YeniTarih, @YeniSeansNo = @YeniSeans OUTPUT;

SELECT @YeniSeans AS EklenenSeansNo;
SELECT SeansNo, FilmAdi, SalonAdi, BaslangicZamani, BitisZamani
FROM dbo.vw_SeansProgrami
WHERE SeansNo = @YeniSeans;
GO

-- 6b.4 usp_SeansEkle: cakisan seans denemesi (beklenen hata 51004) -----------
PRINT N'--- 6b.4 usp_SeansEkle: cakisan seans (beklenen hata) ---';
BEGIN TRY
    DECLARE @YeniSeans2 int;
    DECLARE @CakisanTarih datetime2(0) = DATEADD(MINUTE, 1155,
        DATEADD(DAY, 5, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0))));  -- 19:15, onceki seansla cakisir

    EXEC dbo.usp_SeansEkle
        @FilmNo = 1, @SalonNo = 2, @BaslangicZamani = @CakisanTarih, @YeniSeansNo = @YeniSeans2 OUTPUT;

    PRINT N'BEKLENMEYEN: cakisan seans eklendi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.5 usp_BiletSat: gecerli bilet satisi (Seans 25, koltuk 1-1, Musteri 15) --
PRINT N'--- 6b.5 usp_BiletSat: basarili satis ---';
DECLARE @Koltuk int = (
    SELECT k.KoltukNo
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
    WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1
);

EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @Koltuk, @MusteriNo = 15, @TarifeNo = 2;

SELECT b.BiletNo, b.SeansNo, b.KoltukNo, b.MusteriNo, t.TarifeAdi, b.BirimFiyat, b.SatisZamani
FROM dbo.BILET AS b
INNER JOIN dbo.TARIFE AS t ON t.TarifeNo = b.TarifeNo
WHERE b.SeansNo = 25 AND b.KoltukNo = @Koltuk;

SELECT TOP (1) HareketNo, BiletNo, IslemTuru, BirimFiyat, IslemZamani
FROM dbo.BILET_HAREKET
ORDER BY HareketNo DESC;
GO

-- 6b.6 usp_BiletSat: ayni koltugu ikinci kez satma denemesi (beklenen hata 52007)
PRINT N'--- 6b.6 usp_BiletSat: ayni koltuk ikinci kez (beklenen hata) ---';
BEGIN TRY
    DECLARE @Koltuk2 int = (
        SELECT k.KoltukNo
        FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1
    );
    EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @Koltuk2, @MusteriNo = 3, @TarifeNo = 1;
    PRINT N'BEKLENMEYEN: ayni koltuk ikinci kez satildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.7 usp_BiletSat: yanlis salondan koltuk denemesi (beklenen hata 52006) ---
PRINT N'--- 6b.7 usp_BiletSat: baska salonun koltugu (beklenen hata) ---';
BEGIN TRY
    DECLARE @YanlisKoltuk int = (
        SELECT TOP (1) k.KoltukNo FROM dbo.KOLTUK AS k WHERE k.SalonNo = 1 ORDER BY k.KoltukNo
    );
    EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @YanlisKoltuk, @MusteriNo = 3, @TarifeNo = 1;
    PRINT N'BEKLENMEYEN: baska salonun koltugu satildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.8 usp_BiletIptal: 6b.5'te satilan bileti iptal etme --------------------
PRINT N'--- 6b.8 usp_BiletIptal: basarili iptal ---';
DECLARE @IptalBilet int = (
    SELECT b.BiletNo
    FROM dbo.BILET AS b
    INNER JOIN dbo.KOLTUK AS k ON k.KoltukNo = b.KoltukNo
    INNER JOIN dbo.SEANS  AS s ON s.SeansNo = b.SeansNo
    WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1 AND b.MusteriNo = 15
);

EXEC dbo.usp_BiletIptal @BiletNo = @IptalBilet;

SELECT HareketNo, BiletNo, IslemTuru, BirimFiyat, IslemZamani
FROM dbo.BILET_HAREKET
WHERE BiletNo = @IptalBilet
ORDER BY HareketNo;
GO

-- 6b.9 usp_BiletIptal: olmayan bilet (beklenen hata 53001) -------------------
PRINT N'--- 6b.9 usp_BiletIptal: olmayan bilet (beklenen hata) ---';
BEGIN TRY
    EXEC dbo.usp_BiletIptal @BiletNo = -1;
    PRINT N'BEKLENMEYEN: olmayan bilet iptal edildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.10 usp_MusteriEkle: yeni musteri + ayni e-posta denemesi ---------------
PRINT N'--- 6b.10 usp_MusteriEkle: basarili kayit ---';
EXEC dbo.usp_MusteriEkle
    @Ad = N'Ece', @Soyad = N'Yalçın', @Eposta = N'ece.yalcin@example.com', @Telefon = '05001112216';
GO

PRINT N'--- 6b.10b usp_MusteriEkle: ayni e-posta (beklenen hata) ---';
BEGIN TRY
    EXEC dbo.usp_MusteriEkle
        @Ad = N'Ece', @Soyad = N'Yalçın', @Eposta = N'ece.yalcin@example.com', @Telefon = '05001112216';
    PRINT N'BEKLENMEYEN: ayni e-posta ile ikinci kayit acildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.11 usp_MusteriBiletleri: Musteri 1'in biletleri ------------------------
PRINT N'--- 6b.11 usp_MusteriBiletleri(1) ---';
EXEC dbo.usp_MusteriBiletleri @MusteriNo = 1;
GO

-- ============================================================================
-- 6c. KISIT SINAMALARI (her CHECK / UNIQUE / tetikleyici icin hatali deneme)
-- ============================================================================

-- 6c.1 CK_FILM_Sure: sure 0 olamaz
BEGIN TRY
    INSERT INTO dbo.FILM (FilmAdi, SureDk, VizyonTarihi, YasSiniri, Yonetmen)
    VALUES (N'Deneme Filmi 1', 0, '2026-12-01', 12, N'Deneme Yönetmen');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.1 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.2 CK_FILM_YasSiniri: yas siniri (0,6,12,15,18) disinda olamaz
BEGIN TRY
    INSERT INTO dbo.FILM (FilmAdi, SureDk, VizyonTarihi, YasSiniri, Yonetmen)
    VALUES (N'Deneme Filmi 2', 100, '2026-12-01', 7, N'Deneme Yönetmen');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.2 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.3 CK_TARIFE_Fiyat: fiyat negatif olamaz
BEGIN TRY
    INSERT INTO dbo.TARIFE (TarifeAdi, Fiyat) VALUES (N'Deneme Tarife', -10.00);
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.3 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.4 CK_MUSTERI_Telefon: telefon 11 hane ve 0 ile baslamali
BEGIN TRY
    INSERT INTO dbo.MUSTERI (Ad, Soyad, Eposta, Telefon)
    VALUES (N'Deneme', N'Müşteri', N'deneme.musteri@example.com', '12345');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.4 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.5 UQ_MUSTERI_Eposta: e-posta benzersiz olmali
BEGIN TRY
    INSERT INTO dbo.MUSTERI (Ad, Soyad, Eposta, Telefon)
    VALUES (N'Ahmet', N'Yılmaz', N'ahmet.yilmaz@example.com', '05001112299');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.5 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.6 CK_KOLTUK_Konum: sira numarasi 1'den kucuk olamaz
BEGIN TRY
    INSERT INTO dbo.KOLTUK (SalonNo, SiraNo, SutunNo) VALUES (1, 0, 1);
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.6 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.7 UQ_BILET_Seans_Koltuk: ayni seansta ayni koltuk ikinci kez satilamaz
--      (Seans 1'de sira 3 sutun 4 seed veride zaten satilmistir.)
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 1, k.KoltukNo, 15, 1, t.Fiyat
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 3 AND k.SutunNo = 4
    CROSS JOIN dbo.TARIFE AS t
    WHERE s.SeansNo = 1 AND t.TarifeNo = 1;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.7 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.8 CK_BILET_BirimFiyat: birim fiyat 0 veya negatif olamaz
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, -5.00
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 1 AND k.SutunNo = 4
    WHERE s.SeansNo = 25;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.8 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.9 TR_BILET_KuralKontrol: seansin baska salonundan koltukla direkt INSERT
--      (Seans 25 Salon 2'dedir; Salon 1'den bir koltuk denenir.)
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, t.Fiyat
    FROM dbo.KOLTUK AS k
    CROSS JOIN dbo.TARIFE AS t
    WHERE k.SalonNo = 1 AND k.SiraNo = 6 AND k.SutunNo = 8 AND t.TarifeNo = 1;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.9 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.10 TR_BILET_KuralKontrol: tarife fiyatindan farkli birim fiyatla direkt INSERT
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, 999.00
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 1 AND k.SutunNo = 4
    WHERE s.SeansNo = 25;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.10 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.11 TR_SEANS_Cakisma: ayni salonda cakisan seans direkt INSERT
--       (1. gun Salon 1'de 11:00'de baslayan Film 1 seansi vardir; 11:30'a denenir.)
BEGIN TRY
    INSERT INTO dbo.SEANS (FilmNo, SalonNo, BaslangicZamani)
    VALUES (2, 1, DATEADD(MINUTE, 690, DATEADD(DAY, 1, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0)))));
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.11 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.12 Son durum: bilet ve denetim kayit sayilari ---------------------------
SELECT (SELECT COUNT(*) FROM dbo.BILET) AS BiletSayisi,
       (SELECT COUNT(*) FROM dbo.BILET_HAREKET) AS HareketSayisi;
GO

-- ============================================================================
-- 7a. GUVENLIK: ROLLER, KULLANICILAR, GRANT / DENY
--     Rol -> Kullanici -> Yetki iliskisi 1.3'teki kullanici rollerini
--     gerceklestirir. Parolalar SQL Server tarafindan ozetlenerek saklanir.
-- ============================================================================

USE master;
GO

-- Onceki calistirmadan kalan sunucu oturumlari varsa kaldirilir.
IF SUSER_ID(N'yonetici_kullanici') IS NOT NULL DROP LOGIN yonetici_kullanici;
IF SUSER_ID(N'gise_kullanici')     IS NOT NULL DROP LOGIN gise_kullanici;
IF SUSER_ID(N'rapor_kullanici')    IS NOT NULL DROP LOGIN rapor_kullanici;
GO

CREATE LOGIN yonetici_kullanici WITH PASSWORD = N'Yonet.2026!Guclu', CHECK_POLICY = OFF;
CREATE LOGIN gise_kullanici     WITH PASSWORD = N'Gise.2026!Guclu',  CHECK_POLICY = OFF;
CREATE LOGIN rapor_kullanici    WITH PASSWORD = N'Rapor.2026!Guclu', CHECK_POLICY = OFF;
GO

USE SinemaDB;
GO

CREATE ROLE rol_Yonetici;
CREATE ROLE rol_GiseGorevlisi;
CREATE ROLE rol_Raporlama;
GO

CREATE USER yonetici_kullanici FOR LOGIN yonetici_kullanici;
CREATE USER gise_kullanici     FOR LOGIN gise_kullanici;
CREATE USER rapor_kullanici    FOR LOGIN rapor_kullanici;
GO

ALTER ROLE rol_Yonetici     ADD MEMBER yonetici_kullanici;
ALTER ROLE rol_GiseGorevlisi ADD MEMBER gise_kullanici;
ALTER ROLE rol_Raporlama    ADD MEMBER rapor_kullanici;
GO

-- 7.1 Yonetici rolu: tum tablolarda DML ve tum yordamlarda EXECUTE ----------
GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::dbo TO rol_Yonetici;
GRANT EXECUTE ON SCHEMA::dbo TO rol_Yonetici;
GO

-- 7.2 Gise gorevlisi rolu: goruntuleri okur, bilet islemlerini yordamla yapar.
--     BILET uzerinde dogrudan INSERT/UPDATE/DELETE YETKISI VERILMEZ; DENY ile
--     acikca engellenir. Denetim tablosunu okuyamaz.
GRANT SELECT ON dbo.vw_SeansProgrami TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.vw_FilmOzet      TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.vw_FilmKadrosu   TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.vw_SalonDoluluk  TO rol_GiseGorevlisi;

GRANT SELECT ON dbo.FILM       TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.TUR        TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.OYUNCU     TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.FILM_TUR   TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.FILM_OYUNCU TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.SALON      TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.KOLTUK     TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.SEANS      TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.TARIFE     TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.MUSTERI    TO rol_GiseGorevlisi;
GRANT SELECT ON dbo.BILET      TO rol_GiseGorevlisi;

GRANT EXECUTE ON dbo.usp_BiletSat         TO rol_GiseGorevlisi;
GRANT EXECUTE ON dbo.usp_BiletIptal       TO rol_GiseGorevlisi;
GRANT EXECUTE ON dbo.usp_MusteriEkle      TO rol_GiseGorevlisi;
GRANT EXECUTE ON dbo.usp_MusteriBiletleri TO rol_GiseGorevlisi;
GRANT SELECT  ON dbo.fn_SeansBosKoltuklar TO rol_GiseGorevlisi;

DENY INSERT, UPDATE, DELETE ON dbo.BILET         TO rol_GiseGorevlisi;
DENY SELECT                   ON dbo.BILET_HAREKET TO rol_GiseGorevlisi;
DENY UPDATE, DELETE           ON dbo.TARIFE        TO rol_GiseGorevlisi;
DENY INSERT, UPDATE, DELETE   ON dbo.SEANS         TO rol_GiseGorevlisi;
GO

-- 7.3 Raporlama rolu: yalnizca gorunumleri okur; hassas tablolara erisemez ----
GRANT SELECT ON dbo.vw_SeansProgrami TO rol_Raporlama;
GRANT SELECT ON dbo.vw_FilmKadrosu   TO rol_Raporlama;
GRANT SELECT ON dbo.vw_FilmOzet      TO rol_Raporlama;
GRANT SELECT ON dbo.vw_SalonDoluluk  TO rol_Raporlama;
GRANT SELECT ON dbo.vw_GunlukCiro    TO rol_Raporlama;

DENY SELECT ON dbo.MUSTERI      TO rol_Raporlama;
DENY SELECT ON dbo.BILET        TO rol_Raporlama;
DENY SELECT ON dbo.BILET_HAREKET TO rol_Raporlama;
GO

-- 7.4 Yetki sinamasi: rapor_kullanici ---------------------------------------
PRINT N'--- 7.4 rapor_kullanici: gorunum okuma (basarili) ---';
EXECUTE AS USER = N'rapor_kullanici';
SELECT TOP (3) SatisGunu, BiletSayisi, Ciro
FROM dbo.vw_GunlukCiro
ORDER BY SatisGunu;

BEGIN TRY
    SELECT COUNT(*) FROM dbo.MUSTERI;   -- DENY SELECT -> hata 229
    PRINT N'BEKLENMEYEN: rapor_kullanici MUSTERI tablosunu okuyabildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
REVERT;
GO

-- 7.5 Yetki sinamasi: gise_kullanici ----------------------------------------
PRINT N'--- 7.5 gise_kullanici: yordamla satis (basarili) ---';
EXECUTE AS USER = N'gise_kullanici';

-- BILET tablosuna dogrudan DELETE denenir -> DENY DELETE (hata 229)
BEGIN TRY
    DELETE FROM dbo.BILET WHERE BiletNo = 1;
    PRINT N'BEKLENMEYEN: gise_kullanici dogrudan bilet silebildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;

-- Denetim tablosu okunamaz -> DENY SELECT (hata 229)
BEGIN TRY
    SELECT TOP (1) * FROM dbo.BILET_HAREKET;
    PRINT N'BEKLENMEYEN: gise_kullanici denetim tablosunu okuyabildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;

-- Yordam uzerinden satis yetkisi vardir (Seans 26, sira 1 sutun 1 bos koltuk)
DECLARE @GiseKoltuk int = (
    SELECT k.KoltukNo
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
    WHERE s.SeansNo = 26 AND k.SiraNo = 1 AND k.SutunNo = 1
);
EXEC dbo.usp_BiletSat @SeansNo = 26, @KoltukNo = @GiseKoltuk, @MusteriNo = 15, @TarifeNo = 1;

REVERT;
GO

-- 7.6 Yetki sinamasi: yonetici_kullanici ------------------------------------
PRINT N'--- 7.6 yonetici_kullanici: tablo guncelleme (basarili) ---';
EXECUTE AS USER = N'yonetici_kullanici';
UPDATE dbo.MUSTERI SET Telefon = '05001112203' WHERE MusteriNo = 3;  -- 3.1'deki degisiklik geri alinir
SELECT MusteriNo, Ad, Soyad, Telefon FROM dbo.MUSTERI WHERE MusteriNo = 3;
REVERT;
GO

-- ============================================================================
-- 7b. ISLEM YONETIMI (BEGIN TRAN - COMMIT / ROLLBACK)
-- ============================================================================

SET NOCOUNT ON;
GO

-- ----------------------------------------------------------------------------
-- 7b.1 COMMIT: ayni musterinin iki koltugu tek islemde satin almasi
--      Seans 24 (Salon 2, 2. gun 11:00) icinde sira 1'deki iki bos koltuk.
-- ----------------------------------------------------------------------------
PRINT N'--- 7b.1 COMMIT: iki bilet tek islemde satiliyor ---';
BEGIN TRY
    BEGIN TRANSACTION;

    DECLARE @K1 int = (
        SELECT k.KoltukNo FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 24 AND k.SiraNo = 1 AND k.SutunNo = 1
    );
    DECLARE @K2 int = (
        SELECT k.KoltukNo FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 24 AND k.SiraNo = 1 AND k.SutunNo = 2
    );

    EXEC dbo.usp_BiletSat @SeansNo = 24, @KoltukNo = @K1, @MusteriNo = 15, @TarifeNo = 1;
    EXEC dbo.usp_BiletSat @SeansNo = 24, @KoltukNo = @K2, @MusteriNo = 15, @TarifeNo = 1;

    COMMIT TRANSACTION;
    PRINT N'Iki bilet tek islemde satildi (COMMIT).';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT CONCAT(N'Hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;

SELECT k.SiraNo, k.SutunNo, b.BiletNo, b.BirimFiyat
FROM dbo.BILET AS b
INNER JOIN dbo.KOLTUK AS k ON k.KoltukNo = b.KoltukNo
WHERE b.SeansNo = 24 AND k.SiraNo = 1 AND k.SutunNo IN (1, 2)
ORDER BY k.SutunNo;
GO

-- ----------------------------------------------------------------------------
-- 7b.2 ROLLBACK: ikinci koltuk zaten satilmis; ilk koltuk da geri alinir
--      Seans 24'te sira 1 sutun 3 bostur, sira 3 sutun 3 ise seed veride satilmistir.
-- ----------------------------------------------------------------------------
PRINT N'--- 7b.2 ROLLBACK: ikinci bilet hata verince ilk bilet de iptal edilir ---';
BEGIN TRY
    BEGIN TRANSACTION;

    DECLARE @K3 int = (
        SELECT k.KoltukNo FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 24 AND k.SiraNo = 1 AND k.SutunNo = 3
    );
    DECLARE @K4 int = (
        SELECT k.KoltukNo FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 24 AND k.SiraNo = 3 AND k.SutunNo = 3
    );

    EXEC dbo.usp_BiletSat @SeansNo = 24, @KoltukNo = @K3, @MusteriNo = 15, @TarifeNo = 1;  -- basarili
    EXEC dbo.usp_BiletSat @SeansNo = 24, @KoltukNo = @K4, @MusteriNo = 15, @TarifeNo = 1;  -- hata: koltuk dolu

    COMMIT TRANSACTION;
    PRINT N'BEKLENMEYEN: ikinci bilet de satildi.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
    PRINT N'Islem geri alindi (ROLLBACK).';
END CATCH;

-- Sira 1 sutun 3'te bilet KALMAMIS olmalidir (0 satir).
SELECT COUNT(*) AS KalanBiletSayisi
FROM dbo.BILET AS b
INNER JOIN dbo.SEANS  AS s ON s.SeansNo = b.SeansNo
INNER JOIN dbo.KOLTUK AS k ON k.KoltukNo = b.KoltukNo
WHERE s.SeansNo = 24 AND k.SiraNo = 1 AND k.SutunNo = 3;
GO

-- ============================================================================
-- 7c. YEDEKLEME VE GERI YUKLEME (BACKUP DATABASE / RESTORE DATABASE)
--     Yedek dosyasi sunucunun varsayilan yedek klasorune (yoksa veri
--     klasorune) SinemaDB_Yedek.bak adiyla yazilir.
-- ============================================================================

USE master;
GO

PRINT N'--- 7c.1 Tam yedek alaniyor ---';
DECLARE @veriYolu nvarchar(4000), @yedekYolu nvarchar(4000);

SELECT @veriYolu = LEFT(physical_name, LEN(physical_name) - CHARINDEX('\', REVERSE(physical_name)))
FROM sys.master_files
WHERE database_id = DB_ID(N'SinemaDB') AND type = 0;

SET @yedekYolu = COALESCE(CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS nvarchar(4000)), @veriYolu)
                 + N'\SinemaDB_Yedek.bak';

BACKUP DATABASE SinemaDB
TO DISK = @yedekYolu
WITH INIT, FORMAT, NAME = N'SinemaDB Tam Yedek',
     DESCRIPTION = N'BMU1211 SinemaDB ornek proje yedegi';

RESTORE VERIFYONLY FROM DISK = @yedekYolu;

PRINT CONCAT(N'Yedek dosyasi: ', @yedekYolu);
GO

PRINT N'--- 7c.2 Yedekten geri yukleniyor ---';
ALTER DATABASE SinemaDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
GO

DECLARE @veriYolu nvarchar(4000), @yedekYolu nvarchar(4000);

SELECT @veriYolu = LEFT(physical_name, LEN(physical_name) - CHARINDEX('\', REVERSE(physical_name)))
FROM sys.master_files
WHERE database_id = DB_ID(N'SinemaDB') AND type = 0;

SET @yedekYolu = COALESCE(CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS nvarchar(4000)), @veriYolu)
                 + N'\SinemaDB_Yedek.bak';

RESTORE DATABASE SinemaDB
FROM DISK = @yedekYolu
WITH REPLACE;

ALTER DATABASE SinemaDB SET MULTI_USER;
GO

PRINT N'--- 7c.3 Geri yukleme sonrasi kontrol ---';
USE SinemaDB;
GO
SELECT COUNT(*) AS BiletSayisi FROM dbo.BILET;
SELECT TOP (1) SatisGunu, BiletSayisi, Ciro FROM dbo.vw_GunlukCiro ORDER BY SatisGunu;
GO

