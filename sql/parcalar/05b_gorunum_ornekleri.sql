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

