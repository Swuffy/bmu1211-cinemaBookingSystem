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

