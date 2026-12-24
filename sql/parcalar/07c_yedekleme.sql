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

