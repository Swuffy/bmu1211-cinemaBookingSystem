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

