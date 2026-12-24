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

