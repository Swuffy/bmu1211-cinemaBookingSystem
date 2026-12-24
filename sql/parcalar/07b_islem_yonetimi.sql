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

