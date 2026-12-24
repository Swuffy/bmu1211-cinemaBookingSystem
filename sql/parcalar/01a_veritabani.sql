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

