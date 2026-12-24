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

