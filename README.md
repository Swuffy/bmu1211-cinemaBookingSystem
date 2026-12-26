# Sinema Bilgi, Seans ve Bilet Yönetim Sistemi (SinemaDB)

**BMU1211 – Veritabanı ve Yönetimi Dönem Projesi**

SQL Server üzerinde çalışan, sinema salonlarının film, seans, koltuk ve bilet satış süreçlerini yöneten tam bir proje: veritabanı betiği, örnek veri, sorgular, görünümler, fonksiyonlar, saklı yordamlar, tetikleyiciler, güvenlik, işlem yönetimi, yedekleme, web arayüzü ve terminal gerektirmeyen masaüstü (Electron) uygulaması.

> Projedeki tüm kişi, film, salon ve iletişim bilgileri **tamamen hayalidir** (KVKK).

![Filmler ekranı](docs/ekran-goruntuleri/01-filmler.jpg)

## İçindekiler


- [Özellikler](#özellikler)
- [Klasör yapısı](#klasör-yapısı)
- [Veritabanı tasarımı](#veritabanı-tasarımı)
- [SQL betiğini çalıştırma](#sql-betiğini-çalıştırma)
- [Uygulamayı çalıştırma](#uygulamayı-çalıştırma)
- [Masaüstü exe oluşturma](#masaüstü-exe-oluşturma)
- [Bağlantı ayarları](#bağlantı-ayarları)
- [REST API](#rest-api)
- [Test ve doğrulama](#test-ve-doğrulama)
- [Rapor ve sunum](#rapor-ve-sunum)

## Özellikler


### Veritabanı (MSSQL / T-SQL)

- **12 tablo** (11'i FK ile bağlı + 1 denetim tablosu), en az 5–10 örnek satır (arama/kod tabloları dâhil).
- **Çok'a çok (M:N) ilişkiler:** `FILM_TUR` ve `FILM_OYUNCU` ara tabloları; `FILM_OYUNCU.RolAdi` ilişkiye ait niteliktir.
- **İş kuralları kısıtlarla korunur:**
  - `UQ_BILET_Seans_Koltuk UNIQUE (SeansNo, KoltukNo)` → aynı seansta aynı koltuk iki kez satılamaz.
  - `UQ_KOLTUK_Konum (SalonNo, SiraNo, SutunNo)`, `UQ_SEANS_Salon_Baslangic (SalonNo, BaslangicZamani)`, `UQ_MUSTERI_Eposta`, `UQ_FILM_FilmAdi`, `UQ_SALON_SalonAdi`, `UQ_TARIFE_TarifeAdi`, `UQ_TUR_TurAdi`.
  - `CHECK` kısıtları: süre, yaş sınırı, vizyon tarihi, fiyat, birim fiyat, telefon biçimi (11 hane, `0` ile başlar), koltuk konumu, koltuk/salon tipleri, hareket türü gibi.
- **Hesaplanmış değer saklanmaz:** salon kapasitesi `KOLTUK` tablosundan `COUNT` ile; seans bitiş zamanı `BaslangicZamani + FILM.SureDk` ile hesaplanır. Bilet fiyatları `TARIFE` tablosunda tutulur; `BILET.BirimFiyat` satış anındaki fiyattır.
- **13 sorgu (S1–S13):** çok tablolu `INNER JOIN`, `LEFT JOIN` (+ `IS NULL`), `GROUP BY` / `HAVING`, `NOT EXISTS`, skaler ve ilişkili alt sorgular, `STRING_AGG`, `FORMAT` (tr-TR), `YEAR`, `MONTH`, `LEN`, `SUBSTRING`, `CONCAT`, `DATEADD`, `CAST`, `COUNT`, `SUM`, `AVG`, `COALESCE`.
- **5 görünüm:** `vw_SeansProgrami`, `vw_FilmKadrosu`, `vw_FilmOzet`, `vw_SalonDoluluk`, `vw_GunlukCiro`.
- **3 indeks:** `IX_SEANS_BaslangicZamani`, `IX_BILET_MusteriNo`, `IX_BILET_TarifeNo` (`INCLUDE` sütunlarıyla).
- **2 fonksiyon:** skaler `fn_SeansBitisZamani`, satır kümeli (inline TVF) `fn_SeansBosKoltuklar`.
- **5 saklı yordam:** `usp_SeansEkle` (`OUTPUT` parametreli), `usp_BiletSat`, `usp_BiletIptal`, `usp_MusteriEkle`, `usp_MusteriBiletleri`.
- **3 tetikleyici:** `TR_BILET_KuralKontrol` (salon/fiyat/başlamış seans denetimi), `TR_BILET_HareketKaydi` (denetim tablosuna `SATIS` / `GUNCELLE` / `IPTAL` yazar), `TR_SEANS_Cakisma` (çakışan seansı engeller).
- **Güvenlik:** `rol_Yonetici`, `rol_GiseGorevlisi`, `rol_Raporlama` rolleri; `yonetici_kullanici`, `gise_kullanici`, `rapor_kullanici` SQL oturumları; `GRANT` ve `DENY` ile en az yetki ilkesi. G işe görevlisi `BILET` tablosuna doğrudan yazamaz/alamaz, yalnızca yordamları çalıştırır. Parolalar düz metin olarak tabloda tutulmaz.
- **İşlem yönetimi:** `BEGIN TRANSACTION` + `COMMIT` (iki biletin tek işlemde satılması) ve `ROLLBACK` (ikinci koltuk doluysa ilk biletin de geri alınması).
- **Yedekleme:** `BACKUP DATABASE ... WITH INIT, FORMAT`, `RESTORE VERIFYONLY`, `RESTORE DATABASE ... WITH REPLACE` ve `SINGLE_USER` / `MULTI_USER` geçişleri.
- **Tek betik, baştan sona hatasız:** Betik ilk çalıştırmada veritabanını silip yeniden oluşturur, tüm nesneleri kurar, bilerek yapılan hatalı denemeleri `TRY/CATCH` içinde yakalayıp hata numaralarıyla yazdırır ve tekrar çalıştırıldığında da hatasız tamamlanır.

### Uygulama (Node.js + Express + Electron)

- **6 ekranlık Türkçe arayüz:** Filmler, Seanslar, Bilet Satışı, Biletler, Raporlar, Salonlar. Tamamen çevrimdışı çalışır (CDN yoktur).
- **Sade koyu arayüz:** nötr yüzeyler, belirgin odak durumları ve sınırlı vurgu rengiyle; erişilebilir bileşen varsayımları için [shadcn/ui](https://github.com/shadcn-ui/ui) yaklaşımından esinlenir, harici UI bağımlılığı kullanmaz. Sekmeli gezinme, film arama/tür filtresi, oyuncu kadrosu ve seans filtreleri bulunur.
- **Koltuk haritası:** perdeye göre yerleşim, normal / VIP / engelli koltuk renkleri, satılmış koltuklar, en fazla 10 koltuk seçimi. Her koltuğa ayrı tarife atanır ve toplam anlık hesaplanır.
- **Bilet satışı tek işlemdedir:** Çoklu koltuk seçimi `POST /api/biletler` içinde tek bir SQL işlemi (`BEGIN TRAN ... COMMIT`) ile satılır; koltuklardan biri doluysa tüm işlem geri alınır.
- **Müşteri işlemleri:** arama ve kayıtlı müşteri seçimi, formdan hızlı yeni müşteri ekleme (`usp_MusteriEkle`, benzersiz e-posta denetimi).
- **Biletler:** arama, başlamamış seansların biletini onaylı iptal (`usp_BiletIptal`). Başlamış seansların biletleri iptal edilemez.
- **Raporlar:** anlık özet kartları, `vw_GunlukCiro`, tarife dağılımı, film bazında hasılat çubukları, `vw_SalonDoluluk` tablosu ve son denetim hareketleri (`BILET_HAREKET`).
- **Salonlar:** film seçildiğinde yaklaşan seanslar için salon bazında dolu/boş koltuk sayıları ve doluluk oranı gösterilir; kapasite `KOLTUK` tablosundan hesaplanır ve koltuk planı çizilir.
- **Bağlantı ayarları:** Sunucu (`(localdb)\MSSQLLocalDB`, `localhost`, `.\\SQLEXPRESS`, sınıf sunucusu IP'si...), veritabanı adı, ODBC sürücüsü, Windows veya SQL Server kimlik doğrulaması, şifreli bağlantı seçeneği. Ayarlar arayüzden değiştirilebilir ve kalıcı olarak saklanır.
- **Otomatik kurulum:** Veritabanı yoksa arayüzdeki **Veritabanını Kur** düğmesi `SinemaDB`'yi oluşturup `app/sql/kurulum.sql` betiğini (tablolar + örnek veri + görünümler + indeksler + fonksiyonlar + yordamlar + tetikleyiciler) çalıştırır.
- **Hata mesajları Türkçedir:** Yordamların `THROW` mesajları ve uygulama doğrulamaları kullanıcıya doğrudan iletilir.

### Elektron (exe)

- `electron/main.js` uygulama açılırken Express sunucusunu rastgele boş bir yerel portta başlatır, ardından pencereyi `http://127.0.0.1:<port>` adresine yönlendirir. Kullanıcı terminal veya komut satırı çalıştırmaz.
- `npm run exe` ile `dist/SinemaBiletSistemi-1.0.0-x64.exe` (portable, tek dosya) üretilir. Bu exe çift tıklandığında sunucu ve arayüz otomatik başlar.
- `msnodesqlv8` yerel modülü `asarUnpack` ile paket dışına çıkarılır; `npmRebuild: false` sayesinde Electron için derleme gerekmez.

## Klasör yapısı

```text
.
├── sql/
│   ├── BMU1211_TakimNN_Betik.sql   # Teslim edilecek tam betik (üretilmiş, tek parça)
│   └── parcalar/                   # Betiğin bakımı kolay kaynak parçaları (00 ... 07c)
├── tools/
│   ├── sql_birlestir.py            # Parçaları birleştirir: tam betik + app/sql/kurulum.sql
│   ├── gorseller_uret.py           # ER ve mimari şemalarını üretir
│   ├── rapor_uret.py               # Rapor (.docx) ve sunum (.pptx) üreticisi
│   └── pdf_donustur.py             # Word/PowerPoint ile PDF çıktısı alır
├── app/
│   ├── electron/main.js            # Electron ana süreci (sunucuyu başlatır, pencereyi açar)
│   ├── server.js                   # Express REST API + statik dosya sunumu
│   ├── db.js                       # MSSQL bağlantısı (mssql/msnodesqlv8), ayarlar, kurulum
│   ├── sql/kurulum.sql             # Uygulamanın otomatik kurulum betiği (üretilmiş)
│   ├── public/                     # index.html, style.css, app.js (çevrimdışı arayüz)
│   ├── package.json / package-lock.json
│   ├── data/                       # Çalışma anında oluşan ayarlar (git'e girmez)
│   └── dist/                       # Portable exe çıktısı (git'e girmez)
├── docs/
│   ├── ekran-goruntuleri/          # Uygulama ekran görüntüleri
│   └── sekiller/                   # er-diyagrami.png, mimari.png
├── rapor/                          # BMU1211_TakimNN_Rapor.docx / .pdf
├── sunum/                          # BMU1211_TakimNN_Sunum.pptx / .pdf
└── README.md
```

## Veritabanı tasarımı

![ER diyagramı](docs/sekiller/er-diyagrami.png)

![Mimari](docs/sekiller/mimari.png)

### Tablolar ve ilişkiler

| Tablo | Açıklama | Önemli kısıtlar |
|---|---|---|
| `TUR` | Film türleri (8 satır) | PK `TurNo`, UQ `TurAdi` |
| `OYUNCU` | Oyuncular (14 satır) | PK `OyuncuNo`, CHECK doğum tarihi |
| `FILM` | Filmler (12 satır) | PK `FilmNo`, UQ `FilmAdi`, CHECK süre/yaş/vizyon |
| `FILM_TUR` | Film–tür M:N (24 satır) | PK `(FilmNo, TurNo)`, FK → `FILM` (CASCADE), `TUR` |
| `FILM_OYUNCU` | Film–oyuncu M:N + `RolAdi` (40 satır) | PK `(FilmNo, OyuncuNo)`, FK → `FILM` (CASCADE), `OYUNCU` |
| `SALON` | Salonlar (5 satır; kapasite sütunu yok) | PK `SalonNo`, UQ `SalonAdi`, CHECK `SalonTipi` |
| `KOLTUK` | Koltuklar (204 satır; kapasitenin tek kaynağı) | PK `KoltukNo`, UQ `(SalonNo, SiraNo, SutunNo)`, FK → `SALON` |
| `SEANS` | Seanslar (40 + 1 satır; bitiş zamanı saklanmaz) | PK `SeansNo`, UQ `(SalonNo, BaslangicZamani)`, FK → `FILM`, `SALON` |
| `TARIFE` | Tarifeler (Tam, Öğrenci, Çocuk, 65 Yaş Üstü, Engelli) | PK `TarifeNo`, UQ `TarifeAdi`, CHECK fiyat |
| `MUSTERI` | Müşteriler (15 + 1 satır) | PK `MusteriNo`, UQ `Eposta`, CHECK telefon biçimi |
| `BILET` | Satılan biletler (104 satır) | PK `BiletNo`, **UQ `(SeansNo, KoltukNo)`**, FK → `SEANS`, `KOLTUK`, `MUSTERI`, `TARIFE` |
| `BILET_HAREKET` | Denetim kayıtları (hareket geçmişi) | PK `HareketNo`, CHECK `IslemTuru` (`SATIS`, `GUNCELLE`, `IPTAL`), FK yok |

`schema.sql` betiğinin bölümleri: `1` veritabanı ve tablolar, `2` örnek veri, `3` veri işleme (UPDATE/DELETE), `4` sorgular (S1–S13), `5` görünümler ve indeksler, `6` fonksiyonlar/yordamlar/tetikleyiciler ve örnek çalıştırmalar + kısıt ihlali denemeleri, `7` güvenlik (roller, kullanıcılar, GRANT/DENY), işlem yönetimi (COMMIT/ROLLBACK) ve yedekleme/geri yükleme.

### Örnek veri özeti

- 8 tür, 14 oyuncu, 12 film, 24 film–tür, 40 film–oyuncu eşleşmesi.
- 5 salon: Salon 1 (6×8=48), Salon 2 (5×8=40), Salon 3 (VIP, 4×6=24), Salon 4 (3D, 6×7=42), Salon 5 (IMAX, 5×10=50) → **204 koltuk**.
- Seanslar `yarın` gününden itibaren 3 güne yayılır (uygulama her açıldığında yaklaşan seanslar görünsün diye `DATEADD` ile göreli üretilir); 40. seans 4. gün 19:00'dadır. Film 11'in ("Ege'de Bir Yaz") hiç seansı yoktur; böylece `LEFT JOIN` ve `NOT EXISTS` sorguları anlamlı sonuç verir.
- 5 tarife: Tam 180,00 ₺, Öğrenci 120,00 ₺, Çocuk 100,00 ₺, 65 Yaş Üstü 120,00 ₺, Engelli 100,00 ₺.
- 15 müşteri (15. müşterinin hiç bileti yoktur → `LEFT JOIN ... IS NULL`), 104 bilet ve bunlara ait denetim kayıtları, ayrıca silinmiş eski biletlere ait `IPTAL` hareketleri.

## SQL betiğini çalıştırma

Gereksinim: SQL Server 2016+ (LocalDB, Express veya tam sürüm) ve SSMS ya da `sqlcmd`.

**SSMS ile:**

1. `sql/BMU1211_TakimNN_Betik.sql` dosyasını açın.
2. Yeni bir sorgu penceresine yapıştırın (veya **Dosya → Aç → Dosya** seçin) ve **F5**'e basın.
3. Betik `SinemaDB` veritabanını silip yeniden oluşturur, tüm bölümleri sırayla çalıştırır. Mesajlar sekmesinde her bölümün çıktısı ve bilerek yapılan hatalı denemelerin beklenen hata numaraları görünür.

**sqlcmd ile:**

```powershell
sqlcmd -S "(localdb)\MSSQLLocalDB" -E -C -f 65001 -b -i "sql\BMU1211_TakimNN_Betik.sql"
```

- `-S`: sunucu adı (`(localdb)\MSSQLLocalDB`, `localhost`, `.\SQLEXPRESS`, IP...)
- `-E`: Windows kimlik doğrulaması (SQL kimlik doğrulaması için `-U kullanici -P parola`)
- `-C`: sunucu sertifikasına güven (şifreli bağlantı)
- `-f 65001`: UTF-8 kod sayfası (Türkçe karakterler için)
- `-b`: hata durumunda sıfırdan farklı çıkış kodu

> Betik çalışırken `SinemaDB` varsa kapatılır ve **silinir**; bu yüzden çalışan uygulamayı önce kapatınız. Betiğin sonundaki yedekleme bölümü `SinemaDB_Yedek.bak` dosyasını sunucunun varsayılan yedek klasörüne (yoksa veritabanı dosyalarının klasörüne) yazar; ardından `RESTORE DATABASE ... WITH REPLACE` ile geri yükler.

**Örnek kullanıcılar (yalnızca test amaçlı):**

| Kullanıcı | Parola | Rol |
|---|---|---|
| `yonetici_kullanici` | `Yonet.2026!Guclu` | `rol_Yonetici` |
| `gise_kullanici` | `Gise.2026!Guclu` | `rol_GiseGorevlisi` |
| `rapor_kullanici` | `Rapor.2026!Guclu` | `rol_Raporlama` |

## Uygulamayı çalıştırma

Gereksinim: Node.js 18+ ve **Microsoft ODBC Driver 17 (veya 18) for SQL Server** kurulu olmalıdır (Windows'ta SQL Server ile birlikte gelir). LocalDB veya SQL Server çalışıyor olmalıdır.

```powershell
cd app
npm install
npm run baslat        # yalnızca web sunucusu: http://localhost:3177
npm run electron      # masaüstü penceresi (sunucuyu kendisi başlatır)
npm run exe           # portable exe üretir: dist\SinemaBiletSistemi-1.0.0-x64.exe
```

- `npm install` sonrasında Electron çalıştırılabilir dosyası indirilmemişse bir kez `node node_modules/electron/install.js` çalıştırın.
- Web sunucusu yalnızca `127.0.0.1` adresini dinler; farklı port için `PORT` ortam değişkenini kullanabilirsiniz (`$env:PORT=4000; npm run baslat`).
- Uygulama açıldığında varsayılan olarak `(localdb)\MSSQLLocalDB` üzerindeki `SinemaDB`'ye Windows kimlik doğrulamasıyla bağlanır.
- Veritabanı yoksa üstte sarı bir uyarı bandı çıkar: **Veritabanını Kur** düğmesi `SinemaDB`'yi oluşturur ve `app/sql/kurulum.sql` betiğini çalıştırır. Hazır veritabanını kullanmak için önce yukarıdaki tam SQL betiğini bir kez çalıştırmanız yeterlidir.
- Sınıf sunucusu farklıysa **⚙ Ayarlar** penceresinden sunucu adını, kimlik doğrulamayı ve sürücüyü değiştirip **Kaydet ve Bağlan**'a basın.

### Ekran görüntüleri

| | |
|---|---|
| ![](docs/ekran-goruntuleri/02-seanslar.jpg) Seans programı | ![](docs/ekran-goruntuleri/03-bilet-satisi.jpg) Koltuk başına tarife ile bilet satışı |
| ![](docs/ekran-goruntuleri/04-biletler.jpg) Bilet listesi ve iptal | ![](docs/ekran-goruntuleri/05-raporlar.jpg) Raporlar |
| ![](docs/ekran-goruntuleri/06-salonlar.jpg) Film bazında seans dolulukları ve salon planları | ![](docs/ekran-goruntuleri/07-ayarlar.jpg) Bağlantı ayarları |

## Masaüstü exe oluşturma

```powershell
cd app
npm run exe
```

Çıktı: `app/dist/SinemaBiletSistemi-1.0.0-x64.exe` (portable, yaklaşık 110 MB). Çift tıklamayla çalışır; kurulum gerektirmez. `electron-builder` ilk çalıştırmada NSIS/7-Zip araçlarını indirir, bu yüzden ilk derleme için internet gerekir. Derleme çıktısı (`dist/`) ve `node_modules/` bilinçli olarak git'e eklenmemiştir; kaynak koddan `npm install && npm run exe` ile yeniden üretilir.

Yapılandırma `app/package.json` içindeki `build` bölümündedir:

- `win.target = portable`, `arch = x64`
- `npmRebuild: false` (yerel modül yeniden derlenmez)
- `asarUnpack: ["node_modules/msnodesqlv8/**"]` (ODBC yerel eklentisi paket dışında kalır)
- `files`: `electron`, `public`, `sql`, `db.js`, `server.js`, `node_modules`, `package.json`

## Bağlantı ayarları

Ayarlar JSON olarak saklanır:

- Masaüstü (Electron): `%APPDATA%\sinema-bilet-sistemi\ayarlar.json`
- Web sunucusu (`npm run baslat`): `app/data/ayarlar.json`

```json
{
  "server": "(localdb)\\MSSQLLocalDB",
  "database": "SinemaDB",
  "driver": "ODBC Driver 17 for SQL Server",
  "trustedConnection": true,
  "user": "",
  "password": "",
  "encrypt": false
}
```

- **Windows kimlik doğrulaması:** `trustedConnection: true`. LocalDB için `(localdb)\MSSQLLocalDB`, sınıf sunucusu için ör. `192.168.1.10` veya `.\SQLEXPRESS`.
- **SQL Server kimlik doğrulaması:** `trustedConnection: false`, `user` ve `password` doldurulur.
- Arayüz ayarları kaydederken boş bırakılan parola mevcut parolayı korur; `GET /api/durum` ve `POST /api/ayarlar` yanıtlarında parola geri döndürülmez.
- Bağlantı sırasında önce seçili ODBC sürücüsü, ardından 18 → 17 → 13 → "SQL Server" sırasıyla yedek sürücüler denenir; şifreli bağlantı gerekirse otomatik olarak `Encrypt=Yes;TrustServerCertificate=Yes` denenir.
- Not: Saf JavaScript sürücüsü (`tedious`) LocalDB'ye bağlanamadığı için projede `mssql/msnodesqlv8` (ODBC) kullanılmıştır.

## REST API

| Yöntem | Yol | Açıklama |
|---|---|---|
| GET | `/api/durum` | Sunucu/veritabanı durumu ve (parolasız) ayarlar |
| POST | `/api/ayarlar` | Bağlantı ayarlarını kaydet ve yeniden bağlan |
| POST | `/api/kurulum` | `SinemaDB` yoksa oluştur ve `kurulum.sql` çalıştır |
| GET | `/api/ozet` | Sayısal özet (film, salon, koltuk, seans, bilet, ciro) |
| GET | `/api/filmler` | Filmler + türler + oyuncu kadrosu (`vw_FilmOzet`, `vw_FilmKadrosu`) |
| GET | `/api/seanslar` | Yaklaşan seanslar (`vw_SeansProgrami`); `filmNo`, `tarih` filtreleri |
| GET | `/api/seanslar/:id/koltuklar` | Seans bilgisi + koltuk haritası (`Satildi` bayrağı) |
| GET | `/api/tarifeler` | Tarifeler ve fiyatları |
| GET | `/api/musteriler?q=` | Müşteri arama |
| POST | `/api/musteriler` | Yeni müşteri (`usp_MusteriEkle`) |
| GET | `/api/biletler?q=&limit=` | Bilet listesi (film, salon, koltuk, müşteri, tarife) |
| POST | `/api/biletler` | `{seansNo, koltuklar:[{koltukNo, tarifeNo}, ...], musteriNo}` — koltuk başına tarife; eski `{koltuklar:[koltukNo, ...], tarifeNo}` biçimi de desteklenir |
| POST | `/api/biletler/:id/iptal` | Bilet iptali (`usp_BiletIptal`) |
| GET | `/api/salonlar` | Salon bilgileri, kapasite (`COUNT(KOLTUK)`) ve koltuk planı |
| GET | `/api/raporlar` | Özet, `vw_GunlukCiro`, `vw_SalonDoluluk`, film hasılatı, tarife dağılımı, son hareketler |

Hatalar `{ "hata": "Türkçe mesaj" }` biçiminde ve uygun HTTP koduyla döner (400 doğrulama/iş kuralı, 404 kayıt yok, 503 veritabanı hazır değil).

## Test ve doğrulama

- `sqlcmd -S "(localdb)\MSSQLLocalDB" -E -C -f 65001 -b -i sql\BMU1211_TakimNN_Betik.sql` → çıkış kodu `0`; betik ikinci kez çalıştırıldığında da hatasız tamamlanır.
- Son durum: 12 tablo; `BILET` 104, `BILET_HAREKET` 119, `FILM` 12, `FILM_OYUNCU` 40, `FILM_TUR` 24, `KOLTUK` 204, `MUSTERI` 16, `OYUNCU` 14, `SALON` 5, `SEANS` 41, `TARIFE` 5, `TUR` 8 satır. Nesneler: 5 görünüm, 1 skaler + 1 tablo değerli fonksiyon, 5 yordam, 3 tetikleyici, 3 indeks.
- Bilerek yapılan hatalı denemeler beklenen hata numaralarıyla yakalanır: `51004` (çakışan seans), `52006` (başka salonun koltuğu), `52007` (aynı koltuk ikinci kez), `53001` (olmayan bilet), `54001` (aynı e-posta), `51010`–`51012` (tetikleyici kuralları), `51020` (tetikleyici seans çakışması), `547` / `2627` (CHECK / UNIQUE ihlalleri) ve `229` (DENY yetkisi).
- Uygulama API'si LocalDB üzerinde uçtan uca denendi: satış → ikinci satışta çakışma hatası → geri alma (rollback) sonrası koltukların boş kalması → iptal → yeni müşteri → raporlar.
- Electron uygulaması ve `electron-builder` ile üretilen portable exe çalıştırıldı; exe kendi gömülü sunucusunu rastgele bir portta başlatıp `SinemaDB`'ye bağlandı (`/api/durum` → `veritabaniHazir: true`).

## Rapor ve sunum

- Rapor: `rapor/BMU1211_TakimNN_Rapor.docx` ve `rapor/BMU1211_TakimNN_Rapor.pdf` (Times New Roman 12 punto, numaralı başlıklar, SQL kodları Consolas 9 punto, şekil altyazıları altta, tablo başlıkları üstte).
- Sunum: `sunum/BMU1211_TakimNN_Sunum.pptx` ve `sunum/BMU1211_TakimNN_Sunum.pdf`.
- Teslimden önce dosya adlarındaki `TakimNN` yerine takım numaranızı yazın; kapak ve görev dağılımı sayfasındaki öğrenci bilgilerini doldurun.

---

**Not:** Bu depodaki tüm veriler hayalidir. Proje yalnızca eğitim amaçlıdır.
