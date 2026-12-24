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

