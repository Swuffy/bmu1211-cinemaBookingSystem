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

