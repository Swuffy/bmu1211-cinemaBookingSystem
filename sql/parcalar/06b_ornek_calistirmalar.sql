-- ============================================================================
-- 6b. ORNEK CALISTIRMALAR (fonksiyon, yordam ve tetikleyiciler + kural ihlalleri)
--     Bilerek yapilan hatali denemeler TRY/CATCH icinde yakalanir; betik
--     kesilmeden devam eder ve SQL Server'in dondurdugu hata mesaji yazdirilir.
-- ============================================================================

SET NOCOUNT ON;
GO

-- 6b.1 Skaler fonksiyon: seans bitis zamani ---------------------------------
PRINT N'--- 6b.1 fn_SeansBitisZamani(1) ---';
SELECT dbo.fn_SeansBitisZamani(1) AS Seans1BitisZamani;
GO

-- 6b.2 Tablo degerli fonksiyon: bos koltuklar --------------------------------
PRINT N'--- 6b.2 fn_SeansBosKoltuklar(25): bos koltuk sayisi ve ilk 5 koltuk ---';
SELECT COUNT(*) AS BosKoltukSayisi FROM dbo.fn_SeansBosKoltuklar(25);
SELECT TOP (5) KoltukNo, SiraNo, SutunNo, KoltukTipi
FROM dbo.fn_SeansBosKoltuklar(25)
ORDER BY SiraNo, SutunNo;
GO

-- 6b.3 usp_SeansEkle: gecerli seans ekleme (Film 11 ilk kez programa girer) ---
PRINT N'--- 6b.3 usp_SeansEkle: basarili ekleme ---';
DECLARE @YeniSeans int;
DECLARE @YeniTarih datetime2(0) = DATEADD(MINUTE, 1140,
    DATEADD(DAY, 5, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0))));  -- 5 gun sonra 19:00

EXEC dbo.usp_SeansEkle
    @FilmNo = 11, @SalonNo = 2, @BaslangicZamani = @YeniTarih, @YeniSeansNo = @YeniSeans OUTPUT;

SELECT @YeniSeans AS EklenenSeansNo;
SELECT SeansNo, FilmAdi, SalonAdi, BaslangicZamani, BitisZamani
FROM dbo.vw_SeansProgrami
WHERE SeansNo = @YeniSeans;
GO

-- 6b.4 usp_SeansEkle: cakisan seans denemesi (beklenen hata 51004) -----------
PRINT N'--- 6b.4 usp_SeansEkle: cakisan seans (beklenen hata) ---';
BEGIN TRY
    DECLARE @YeniSeans2 int;
    DECLARE @CakisanTarih datetime2(0) = DATEADD(MINUTE, 1155,
        DATEADD(DAY, 5, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0))));  -- 19:15, onceki seansla cakisir

    EXEC dbo.usp_SeansEkle
        @FilmNo = 1, @SalonNo = 2, @BaslangicZamani = @CakisanTarih, @YeniSeansNo = @YeniSeans2 OUTPUT;

    PRINT N'BEKLENMEYEN: cakisan seans eklendi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.5 usp_BiletSat: gecerli bilet satisi (Seans 25, koltuk 1-1, Musteri 15) --
PRINT N'--- 6b.5 usp_BiletSat: basarili satis ---';
DECLARE @Koltuk int = (
    SELECT k.KoltukNo
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
    WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1
);

EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @Koltuk, @MusteriNo = 15, @TarifeNo = 2;

SELECT b.BiletNo, b.SeansNo, b.KoltukNo, b.MusteriNo, t.TarifeAdi, b.BirimFiyat, b.SatisZamani
FROM dbo.BILET AS b
INNER JOIN dbo.TARIFE AS t ON t.TarifeNo = b.TarifeNo
WHERE b.SeansNo = 25 AND b.KoltukNo = @Koltuk;

SELECT TOP (1) HareketNo, BiletNo, IslemTuru, BirimFiyat, IslemZamani
FROM dbo.BILET_HAREKET
ORDER BY HareketNo DESC;
GO

-- 6b.6 usp_BiletSat: ayni koltugu ikinci kez satma denemesi (beklenen hata 52007)
PRINT N'--- 6b.6 usp_BiletSat: ayni koltuk ikinci kez (beklenen hata) ---';
BEGIN TRY
    DECLARE @Koltuk2 int = (
        SELECT k.KoltukNo
        FROM dbo.SEANS AS s
        INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo
        WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1
    );
    EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @Koltuk2, @MusteriNo = 3, @TarifeNo = 1;
    PRINT N'BEKLENMEYEN: ayni koltuk ikinci kez satildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.7 usp_BiletSat: yanlis salondan koltuk denemesi (beklenen hata 52006) ---
PRINT N'--- 6b.7 usp_BiletSat: baska salonun koltugu (beklenen hata) ---';
BEGIN TRY
    DECLARE @YanlisKoltuk int = (
        SELECT TOP (1) k.KoltukNo FROM dbo.KOLTUK AS k WHERE k.SalonNo = 1 ORDER BY k.KoltukNo
    );
    EXEC dbo.usp_BiletSat @SeansNo = 25, @KoltukNo = @YanlisKoltuk, @MusteriNo = 3, @TarifeNo = 1;
    PRINT N'BEKLENMEYEN: baska salonun koltugu satildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.8 usp_BiletIptal: 6b.5'te satilan bileti iptal etme --------------------
PRINT N'--- 6b.8 usp_BiletIptal: basarili iptal ---';
DECLARE @IptalBilet int = (
    SELECT b.BiletNo
    FROM dbo.BILET AS b
    INNER JOIN dbo.KOLTUK AS k ON k.KoltukNo = b.KoltukNo
    INNER JOIN dbo.SEANS  AS s ON s.SeansNo = b.SeansNo
    WHERE s.SeansNo = 25 AND k.SiraNo = 1 AND k.SutunNo = 1 AND b.MusteriNo = 15
);

EXEC dbo.usp_BiletIptal @BiletNo = @IptalBilet;

SELECT HareketNo, BiletNo, IslemTuru, BirimFiyat, IslemZamani
FROM dbo.BILET_HAREKET
WHERE BiletNo = @IptalBilet
ORDER BY HareketNo;
GO

-- 6b.9 usp_BiletIptal: olmayan bilet (beklenen hata 53001) -------------------
PRINT N'--- 6b.9 usp_BiletIptal: olmayan bilet (beklenen hata) ---';
BEGIN TRY
    EXEC dbo.usp_BiletIptal @BiletNo = -1;
    PRINT N'BEKLENMEYEN: olmayan bilet iptal edildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.10 usp_MusteriEkle: yeni musteri + ayni e-posta denemesi ---------------
PRINT N'--- 6b.10 usp_MusteriEkle: basarili kayit ---';
EXEC dbo.usp_MusteriEkle
    @Ad = N'Ece', @Soyad = N'Yalçın', @Eposta = N'ece.yalcin@example.com', @Telefon = '05001112216';
GO

PRINT N'--- 6b.10b usp_MusteriEkle: ayni e-posta (beklenen hata) ---';
BEGIN TRY
    EXEC dbo.usp_MusteriEkle
        @Ad = N'Ece', @Soyad = N'Yalçın', @Eposta = N'ece.yalcin@example.com', @Telefon = '05001112216';
    PRINT N'BEKLENMEYEN: ayni e-posta ile ikinci kayit acildi.';
END TRY
BEGIN CATCH
    PRINT CONCAT(N'Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6b.11 usp_MusteriBiletleri: Musteri 1'in biletleri ------------------------
PRINT N'--- 6b.11 usp_MusteriBiletleri(1) ---';
EXEC dbo.usp_MusteriBiletleri @MusteriNo = 1;
GO

-- ============================================================================
-- 6c. KISIT SINAMALARI (her CHECK / UNIQUE / tetikleyici icin hatali deneme)
-- ============================================================================

-- 6c.1 CK_FILM_Sure: sure 0 olamaz
BEGIN TRY
    INSERT INTO dbo.FILM (FilmAdi, SureDk, VizyonTarihi, YasSiniri, Yonetmen)
    VALUES (N'Deneme Filmi 1', 0, '2026-12-01', 12, N'Deneme Yönetmen');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.1 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.2 CK_FILM_YasSiniri: yas siniri (0,6,12,15,18) disinda olamaz
BEGIN TRY
    INSERT INTO dbo.FILM (FilmAdi, SureDk, VizyonTarihi, YasSiniri, Yonetmen)
    VALUES (N'Deneme Filmi 2', 100, '2026-12-01', 7, N'Deneme Yönetmen');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.2 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.3 CK_TARIFE_Fiyat: fiyat negatif olamaz
BEGIN TRY
    INSERT INTO dbo.TARIFE (TarifeAdi, Fiyat) VALUES (N'Deneme Tarife', -10.00);
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.3 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.4 CK_MUSTERI_Telefon: telefon 11 hane ve 0 ile baslamali
BEGIN TRY
    INSERT INTO dbo.MUSTERI (Ad, Soyad, Eposta, Telefon)
    VALUES (N'Deneme', N'Müşteri', N'deneme.musteri@example.com', '12345');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.4 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.5 UQ_MUSTERI_Eposta: e-posta benzersiz olmali
BEGIN TRY
    INSERT INTO dbo.MUSTERI (Ad, Soyad, Eposta, Telefon)
    VALUES (N'Ahmet', N'Yılmaz', N'ahmet.yilmaz@example.com', '05001112299');
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.5 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.6 CK_KOLTUK_Konum: sira numarasi 1'den kucuk olamaz
BEGIN TRY
    INSERT INTO dbo.KOLTUK (SalonNo, SiraNo, SutunNo) VALUES (1, 0, 1);
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.6 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.7 UQ_BILET_Seans_Koltuk: ayni seansta ayni koltuk ikinci kez satilamaz
--      (Seans 1'de sira 3 sutun 4 seed veride zaten satilmistir.)
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 1, k.KoltukNo, 15, 1, t.Fiyat
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 3 AND k.SutunNo = 4
    CROSS JOIN dbo.TARIFE AS t
    WHERE s.SeansNo = 1 AND t.TarifeNo = 1;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.7 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.8 CK_BILET_BirimFiyat: birim fiyat 0 veya negatif olamaz
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, -5.00
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 1 AND k.SutunNo = 4
    WHERE s.SeansNo = 25;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.8 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.9 TR_BILET_KuralKontrol: seansin baska salonundan koltukla direkt INSERT
--      (Seans 25 Salon 2'dedir; Salon 1'den bir koltuk denenir.)
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, t.Fiyat
    FROM dbo.KOLTUK AS k
    CROSS JOIN dbo.TARIFE AS t
    WHERE k.SalonNo = 1 AND k.SiraNo = 6 AND k.SutunNo = 8 AND t.TarifeNo = 1;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.9 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.10 TR_BILET_KuralKontrol: tarife fiyatindan farkli birim fiyatla direkt INSERT
BEGIN TRY
    INSERT INTO dbo.BILET (SeansNo, KoltukNo, MusteriNo, TarifeNo, BirimFiyat)
    SELECT 25, k.KoltukNo, 15, 1, 999.00
    FROM dbo.SEANS AS s
    INNER JOIN dbo.KOLTUK AS k ON k.SalonNo = s.SalonNo AND k.SiraNo = 1 AND k.SutunNo = 4
    WHERE s.SeansNo = 25;
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.10 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.11 TR_SEANS_Cakisma: ayni salonda cakisan seans direkt INSERT
--       (1. gun Salon 1'de 11:00'de baslayan Film 1 seansi vardir; 11:30'a denenir.)
BEGIN TRY
    INSERT INTO dbo.SEANS (FilmNo, SalonNo, BaslangicZamani)
    VALUES (2, 1, DATEADD(MINUTE, 690, DATEADD(DAY, 1, CAST(CAST(SYSDATETIME() AS date) AS datetime2(0)))));
END TRY
BEGIN CATCH
    PRINT CONCAT(N'6c.11 Beklenen hata ', ERROR_NUMBER(), N': ', ERROR_MESSAGE());
END CATCH;
GO

-- 6c.12 Son durum: bilet ve denetim kayit sayilari ---------------------------
SELECT (SELECT COUNT(*) FROM dbo.BILET) AS BiletSayisi,
       (SELECT COUNT(*) FROM dbo.BILET_HAREKET) AS HareketSayisi;
GO

