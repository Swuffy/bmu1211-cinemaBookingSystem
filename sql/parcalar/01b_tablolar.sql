-- ----------------------------------------------------------------------------
-- 1.1 Tanim tablolari
-- ----------------------------------------------------------------------------

CREATE TABLE dbo.TUR (
    TurNo       smallint     NOT NULL IDENTITY(1, 1),
    TurAdi      nvarchar(30) NOT NULL,
    CONSTRAINT PK_TUR PRIMARY KEY (TurNo),
    CONSTRAINT UQ_TUR_TurAdi UNIQUE (TurAdi)
);
GO

CREATE TABLE dbo.OYUNCU (
    OyuncuNo     int          NOT NULL IDENTITY(1, 1),
    Ad           nvarchar(40) NOT NULL,
    Soyad        nvarchar(40) NOT NULL,
    DogumTarihi  date         NULL,
    Uyruk        nvarchar(30) NULL,
    CONSTRAINT PK_OYUNCU PRIMARY KEY (OyuncuNo),
    CONSTRAINT CK_OYUNCU_DogumTarihi
        CHECK (DogumTarihi IS NULL OR DogumTarihi BETWEEN '1900-01-01' AND '2026-12-31')
);
GO

CREATE TABLE dbo.FILM (
    FilmNo         int           NOT NULL IDENTITY(1, 1),
    FilmAdi        nvarchar(120) NOT NULL,
    SureDk         smallint      NOT NULL,
    VizyonTarihi   date          NOT NULL,
    YasSiniri      tinyint       NOT NULL,
    Dil            nvarchar(20)  NOT NULL CONSTRAINT DF_FILM_Dil DEFAULT N'Türkçe',
    Yonetmen       nvarchar(80)  NOT NULL,
    Ozet           nvarchar(500) NULL,
    CONSTRAINT PK_FILM PRIMARY KEY (FilmNo),
    CONSTRAINT UQ_FILM_FilmAdi UNIQUE (FilmAdi),
    CONSTRAINT CK_FILM_Sure CHECK (SureDk BETWEEN 1 AND 300),
    CONSTRAINT CK_FILM_YasSiniri CHECK (YasSiniri IN (0, 6, 12, 15, 18)),
    CONSTRAINT CK_FILM_Vizyon CHECK (VizyonTarihi >= '1950-01-01')
);
GO

-- FILM - OYUNCU iliskisi: coka-cok (M:N) ara tablosu.
-- RolAdi, iliskiye ait bir niteliktir.
CREATE TABLE dbo.FILM_OYUNCU (
    FilmNo    int          NOT NULL,
    OyuncuNo  int          NOT NULL,
    RolAdi    nvarchar(60) NOT NULL,
    CONSTRAINT PK_FILM_OYUNCU PRIMARY KEY (FilmNo, OyuncuNo),
    CONSTRAINT FK_FILM_OYUNCU_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo) ON DELETE CASCADE,
    CONSTRAINT FK_FILM_OYUNCU_OYUNCU FOREIGN KEY (OyuncuNo)
        REFERENCES dbo.OYUNCU (OyuncuNo)
);
GO

-- FILM - TUR iliskisi: coka-cok (M:N) ara tablosu.
CREATE TABLE dbo.FILM_TUR (
    FilmNo  int      NOT NULL,
    TurNo   smallint NOT NULL,
    CONSTRAINT PK_FILM_TUR PRIMARY KEY (FilmNo, TurNo),
    CONSTRAINT FK_FILM_TUR_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo) ON DELETE CASCADE,
    CONSTRAINT FK_FILM_TUR_TUR FOREIGN KEY (TurNo)
        REFERENCES dbo.TUR (TurNo)
);
GO

CREATE TABLE dbo.SALON (
    SalonNo   smallint     NOT NULL IDENTITY(1, 1),
    SalonAdi  nvarchar(40) NOT NULL,
    SalonTipi nvarchar(20) NOT NULL CONSTRAINT DF_SALON_SalonTipi DEFAULT N'Standart',
    CONSTRAINT PK_SALON PRIMARY KEY (SalonNo),
    CONSTRAINT UQ_SALON_SalonAdi UNIQUE (SalonAdi),
    CONSTRAINT CK_SALON_SalonTipi CHECK (SalonTipi IN (N'Standart', N'3D', N'IMAX', N'VIP'))
);
GO

-- Salon kapasitesi burada tutulmaz; kapasite KOLTUK tablosundaki koltuk
-- sayisindan (COUNT) hesaplanir.
CREATE TABLE dbo.KOLTUK (
    KoltukNo   int          NOT NULL IDENTITY(1, 1),
    SalonNo    smallint     NOT NULL,
    SiraNo     tinyint      NOT NULL,
    SutunNo    tinyint      NOT NULL,
    KoltukTipi nvarchar(10) NOT NULL CONSTRAINT DF_KOLTUK_KoltukTipi DEFAULT N'Normal',
    CONSTRAINT PK_KOLTUK PRIMARY KEY (KoltukNo),
    CONSTRAINT UQ_KOLTUK_Konum UNIQUE (SalonNo, SiraNo, SutunNo),
    CONSTRAINT FK_KOLTUK_SALON FOREIGN KEY (SalonNo)
        REFERENCES dbo.SALON (SalonNo) ON DELETE CASCADE,
    CONSTRAINT CK_KOLTUK_Konum CHECK (SiraNo >= 1 AND SutunNo >= 1),
    CONSTRAINT CK_KOLTUK_KoltukTipi CHECK (KoltukTipi IN (N'Normal', N'VIP', N'Engelli'))
);
GO

-- ----------------------------------------------------------------------------
-- 1.2 Islem tablolari
-- ----------------------------------------------------------------------------

-- Bitis zamani saklanmaz; BaslangicZamani + FILM.SureDk ile hesaplanir.
CREATE TABLE dbo.SEANS (
    SeansNo           int          NOT NULL IDENTITY(1, 1),
    FilmNo            int          NOT NULL,
    SalonNo           smallint     NOT NULL,
    BaslangicZamani   datetime2(0) NOT NULL,
    CONSTRAINT PK_SEANS PRIMARY KEY (SeansNo),
    CONSTRAINT UQ_SEANS_Salon_Baslangic UNIQUE (SalonNo, BaslangicZamani),
    CONSTRAINT FK_SEANS_FILM FOREIGN KEY (FilmNo)
        REFERENCES dbo.FILM (FilmNo),
    CONSTRAINT FK_SEANS_SALON FOREIGN KEY (SalonNo)
        REFERENCES dbo.SALON (SalonNo)
);
GO

-- Bilet fiyatlari ayri TARIFE tablosunda tutulur (tam / ogrenci / ...).
CREATE TABLE dbo.TARIFE (
    TarifeNo   smallint      NOT NULL IDENTITY(1, 1),
    TarifeAdi  nvarchar(30)  NOT NULL,
    Fiyat      decimal(10, 2) NOT NULL,
    CONSTRAINT PK_TARIFE PRIMARY KEY (TarifeNo),
    CONSTRAINT UQ_TARIFE_TarifeAdi UNIQUE (TarifeAdi),
    CONSTRAINT CK_TARIFE_Fiyat CHECK (Fiyat > 0 AND Fiyat <= 1000)
);
GO

CREATE TABLE dbo.MUSTERI (
    MusteriNo    int           NOT NULL IDENTITY(1, 1),
    Ad           nvarchar(40)  NOT NULL,
    Soyad        nvarchar(40)  NOT NULL,
    Eposta       nvarchar(120) NOT NULL,
    Telefon      char(11)      NOT NULL,
    KayitTarihi  datetime2(0)  NOT NULL CONSTRAINT DF_MUSTERI_KayitTarihi DEFAULT SYSDATETIME(),
    CONSTRAINT PK_MUSTERI PRIMARY KEY (MusteriNo),
    CONSTRAINT UQ_MUSTERI_Eposta UNIQUE (Eposta),
    CONSTRAINT CK_MUSTERI_Telefon CHECK (Telefon LIKE '0[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]')
);
GO

-- BirimFiyat, satis anindaki tarife fiyatidir; tarife sonradan degisse bile
-- eski biletin fiyati degismez.
-- Ayni seansta ayni koltuğun iki kez satilmasi UNIQUE (SeansNo, KoltukNo) ile
-- engellenir.
CREATE TABLE dbo.BILET (
    BiletNo       int           NOT NULL IDENTITY(1, 1),
    SeansNo       int           NOT NULL,
    KoltukNo      int           NOT NULL,
    MusteriNo     int           NOT NULL,
    TarifeNo      smallint      NOT NULL,
    BirimFiyat    decimal(10,2) NOT NULL,
    SatisZamani   datetime2(0)  NOT NULL CONSTRAINT DF_BILET_SatisZamani DEFAULT SYSDATETIME(),
    CONSTRAINT PK_BILET PRIMARY KEY (BiletNo),
    CONSTRAINT UQ_BILET_Seans_Koltuk UNIQUE (SeansNo, KoltukNo),
    CONSTRAINT FK_BILET_SEANS FOREIGN KEY (SeansNo)
        REFERENCES dbo.SEANS (SeansNo),
    CONSTRAINT FK_BILET_KOLTUK FOREIGN KEY (KoltukNo)
        REFERENCES dbo.KOLTUK (KoltukNo),
    CONSTRAINT FK_BILET_MUSTERI FOREIGN KEY (MusteriNo)
        REFERENCES dbo.MUSTERI (MusteriNo),
    CONSTRAINT FK_BILET_TARIFE FOREIGN KEY (TarifeNo)
        REFERENCES dbo.TARIFE (TarifeNo),
    CONSTRAINT CK_BILET_BirimFiyat CHECK (BirimFiyat > 0)
);
GO

-- Denetim (audit) tablosu: bilet satisi, guncellemesi ve iptali tetikleyici
-- ile buraya yazilir. Silinen biletin bilgisi kaybolmasin diye BILET'e yabanci
-- anahtar baglanmaz.
CREATE TABLE dbo.BILET_HAREKET (
    HareketNo    int           NOT NULL IDENTITY(1, 1),
    BiletNo      int           NOT NULL,
    SeansNo      int           NOT NULL,
    KoltukNo     int           NOT NULL,
    MusteriNo    int           NOT NULL,
    TarifeNo     smallint      NOT NULL,
    BirimFiyat   decimal(10,2) NOT NULL,
    IslemTuru    nvarchar(10)  NOT NULL,
    IslemZamani  datetime2(0)  NOT NULL CONSTRAINT DF_BILET_HAREKET_Zaman DEFAULT SYSDATETIME(),
    CONSTRAINT PK_BILET_HAREKET PRIMARY KEY (HareketNo),
    CONSTRAINT CK_BILET_HAREKET_Tur CHECK (IslemTuru IN (N'SATIS', N'GUNCELLE', N'IPTAL'))
);
GO

