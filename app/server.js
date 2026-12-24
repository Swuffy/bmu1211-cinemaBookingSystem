'use strict';

const express = require('express');
const path = require('path');
const db = require('./db');
const { sql } = db;

function tamSayi(deger) {
  const n = Number(deger);
  return Number.isInteger(n) && n > 0 ? n : null;
}

function hataGonder(res, hata) {
  const kod = hata && hata.status ? hata.status : 400;
  const mesaj = db.hataMetni(hata);
  res.status(kod).json({ hata: mesaj });
}

function appOlustur() {
  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: '200kb' }));
  app.use(express.static(path.join(__dirname, 'public')));

  // -------------------------------------------------------------------------
  // Baglanti / ayarlar / kurulum
  // -------------------------------------------------------------------------
  app.get('/api/durum', (req, res) => {
    res.json(db.durumBilgisi());
  });

  app.post('/api/ayarlar', async (req, res) => {
    try {
      const govde = req.body || {};
      if (!govde.server || !String(govde.server).trim()) {
        return res.status(400).json({ hata: 'Sunucu adi zorunludur.' });
      }
      const yeni = {
        server: String(govde.server).trim(),
        database: String(govde.database || 'SinemaDB').trim(),
        driver: String(govde.driver || 'ODBC Driver 17 for SQL Server').trim(),
        trustedConnection: !!govde.trustedConnection,
        user: govde.trustedConnection ? '' : String(govde.user || '').trim(),
        encrypt: !!govde.encrypt
      };
      if (typeof govde.password === 'string' && govde.password.length > 0) {
        yeni.password = govde.password;
      }
      if (!yeni.trustedConnection && !yeni.user) {
        return res.status(400).json({ hata: 'SQL kimlik dogrulamasi icin kullanici adi zorunludur.' });
      }
      const durum = await db.yeniAyarlarlaBaglan(yeni);
      res.json(durum);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.post('/api/kurulum', async (req, res) => {
    try {
      const durum = await db.kurulumYap();
      res.json(durum);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Ozet
  // -------------------------------------------------------------------------
  app.get('/api/ozet', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const sonuc = await pool.request().query(`
        SELECT
          (SELECT COUNT(*) FROM dbo.FILM) AS FilmSayisi,
          (SELECT COUNT(*) FROM dbo.SALON) AS SalonSayisi,
          (SELECT COUNT(*) FROM dbo.KOLTUK) AS KoltukSayisi,
          (SELECT COUNT(*) FROM dbo.SEANS WHERE BaslangicZamani >= SYSDATETIME()) AS YaklasanSeans,
          (SELECT COUNT(*) FROM dbo.MUSTERI) AS MusteriSayisi,
          (SELECT COUNT(*) FROM dbo.BILET) AS BiletSayisi,
          (SELECT COALESCE(SUM(BirimFiyat), 0) FROM dbo.BILET) AS ToplamCiro
      `);
      res.json(sonuc.recordset[0]);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Filmler (turler ve kadro dahil)
  // -------------------------------------------------------------------------
  app.get('/api/filmler', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const filmler = await pool.request().query(`
        SELECT FilmNo, FilmAdi, SureDk, CONVERT(char(10), VizyonTarihi, 23) AS VizyonTarihi,
               YasSiniri, Dil, Yonetmen, Ozet, Turler, OyuncuSayisi, SeansSayisi
        FROM dbo.vw_FilmOzet
        ORDER BY VizyonTarihi DESC, FilmAdi
      `);
      const kadro = await pool.request().query(`
        SELECT FilmNo, OyuncuAdSoyad, RolAdi
        FROM dbo.vw_FilmKadrosu
        ORDER BY FilmNo, RolAdi
      `);
      const kadroMap = new Map();
      for (const satir of kadro.recordset) {
        if (!kadroMap.has(satir.FilmNo)) kadroMap.set(satir.FilmNo, []);
        kadroMap.get(satir.FilmNo).push({ oyuncu: satir.OyuncuAdSoyad, rol: satir.RolAdi });
      }
      const liste = filmler.recordset.map((f) => ({
        filmNo: f.FilmNo,
        filmAdi: f.FilmAdi,
        sureDk: f.SureDk,
        vizyonTarihi: f.VizyonTarihi,
        yasSiniri: f.YasSiniri,
        dil: f.Dil,
        yonetmen: f.Yonetmen,
        ozet: f.Ozet,
        turler: f.Turler ? f.Turler.split(', ') : [],
        oyuncuSayisi: f.OyuncuSayisi,
        seansSayisi: f.SeansSayisi,
        oyuncular: kadroMap.get(f.FilmNo) || []
      }));
      res.json(liste);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Seanslar ve koltuk haritasi
  // -------------------------------------------------------------------------
  app.get('/api/seanslar', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const rq = pool.request();
      let kosul = 'WHERE BaslangicZamani >= SYSDATETIME()';
      const filmNo = tamSayi(req.query.filmNo);
      if (filmNo) {
        rq.input('FilmNo', sql.Int, filmNo);
        kosul += ' AND FilmNo = @FilmNo';
      }
      if (req.query.tarih && /^\d{4}-\d{2}-\d{2}$/.test(String(req.query.tarih))) {
        rq.input('Tarih', sql.Date, String(req.query.tarih));
        kosul += ' AND BaslangicZamani >= @Tarih AND BaslangicZamani < DATEADD(DAY, 1, @Tarih)';
      }
      const sonuc = await rq.query(`
        SELECT SeansNo, FilmNo, FilmAdi, SureDk, YasSiniri, SalonNo, SalonAdi, SalonTipi,
               CONVERT(varchar(19), BaslangicZamani, 126) AS BaslangicZamani,
               CONVERT(varchar(19), BitisZamani, 126) AS BitisZamani,
               Kapasite, SatilanKoltuk, BosKoltuk
        FROM dbo.vw_SeansProgrami
        ${kosul}
        ORDER BY BaslangicZamani
      `);
      res.json(sonuc.recordset);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.get('/api/seanslar/:id/koltuklar', async (req, res) => {
    try {
      const seansNo = tamSayi(req.params.id);
      if (!seansNo) return res.status(400).json({ hata: 'Gecersiz seans numarasi.' });
      const pool = await db.havuzAl();

      const seansSonuc = await pool.request()
        .input('SeansNo', sql.Int, seansNo)
        .query(`
          SELECT SeansNo, FilmNo, FilmAdi, SureDk, YasSiniri, SalonNo, SalonAdi, SalonTipi,
                 CONVERT(varchar(19), BaslangicZamani, 126) AS BaslangicZamani,
                 CONVERT(varchar(19), BitisZamani, 126) AS BitisZamani,
                 Kapasite, SatilanKoltuk, BosKoltuk,
                 CASE WHEN BaslangicZamani <= SYSDATETIME() THEN 1 ELSE 0 END AS Basladi
          FROM dbo.vw_SeansProgrami
          WHERE SeansNo = @SeansNo
        `);
      if (seansSonuc.recordset.length === 0) {
        return res.status(404).json({ hata: 'Seans bulunamadi.' });
      }
      const koltukSonuc = await pool.request()
        .input('SeansNo', sql.Int, seansNo)
        .query(`
          SELECT k.KoltukNo, k.SiraNo, k.SutunNo, k.KoltukTipi,
                 CAST(ROW_NUMBER() OVER (ORDER BY k.SiraNo, k.SutunNo) AS int) AS KoltukSira,
                 CASE WHEN b.BiletNo IS NULL THEN 0 ELSE 1 END AS Satildi
          FROM dbo.SEANS s
          INNER JOIN dbo.KOLTUK k ON k.SalonNo = s.SalonNo
          LEFT JOIN dbo.BILET b ON b.SeansNo = s.SeansNo AND b.KoltukNo = k.KoltukNo
          WHERE s.SeansNo = @SeansNo
          ORDER BY k.SiraNo, k.SutunNo
        `);
      res.json({ seans: seansSonuc.recordset[0], koltuklar: koltukSonuc.recordset });
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.get('/api/tarifeler', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const sonuc = await pool.request().query(`
        SELECT TarifeNo, TarifeAdi, Fiyat FROM dbo.TARIFE ORDER BY TarifeNo
      `);
      res.json(sonuc.recordset);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Musteriler
  // -------------------------------------------------------------------------
  app.get('/api/musteriler', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const q = String(req.query.q || '').trim();
      const sonuc = await pool.request()
        .input('q', sql.NVarChar(120), q)
        .query(`
          SELECT TOP (80) MusteriNo, Ad, Soyad, Eposta, Telefon
          FROM dbo.MUSTERI
          WHERE @q = N''
             OR (Ad + N' ' + Soyad) LIKE N'%' + @q + N'%'
             OR Eposta LIKE N'%' + @q + N'%'
             OR Telefon LIKE N'%' + @q + N'%'
          ORDER BY Ad, Soyad
        `);
      res.json(sonuc.recordset);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.post('/api/musteriler', async (req, res) => {
    try {
      const govde = req.body || {};
      const ad = String(govde.ad || '').trim();
      const soyad = String(govde.soyad || '').trim();
      const eposta = String(govde.eposta || '').trim();
      const telefon = String(govde.telefon || '').trim();
      if (ad.length < 2 || soyad.length < 2) {
        return res.status(400).json({ hata: 'Ad ve soyad en az 2 karakter olmalidir.' });
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(eposta)) {
        return res.status(400).json({ hata: 'Gecerli bir e-posta adresi giriniz.' });
      }
      if (!/^0\d{10}$/.test(telefon)) {
        return res.status(400).json({ hata: 'Telefon 0 ile baslayan 11 haneli olmalidir.' });
      }
      const pool = await db.havuzAl();
      const sonuc = await pool.request()
        .input('Ad', sql.NVarChar(40), ad)
        .input('Soyad', sql.NVarChar(40), soyad)
        .input('Eposta', sql.NVarChar(120), eposta)
        .input('Telefon', sql.Char(11), telefon)
        .execute('dbo.usp_MusteriEkle');
      const musteriNo = sonuc.recordset && sonuc.recordset[0] ? sonuc.recordset[0].MusteriNo : null;
      res.status(201).json({ musteriNo, ad, soyad, eposta, telefon });
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Biletler: listeleme, satis (tek islemde coklu koltuk, koltuk basina tarife), iptal
  // -------------------------------------------------------------------------
  app.get('/api/biletler', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const q = String(req.query.q || '').trim();
      let limit = tamSayi(req.query.limit) || 100;
      if (limit > 200) limit = 200;
      const sonuc = await pool.request()
        .input('q', sql.NVarChar(120), q)
        .input('Limit', sql.Int, limit)
        .query(`
          SELECT TOP (@Limit)
                 b.BiletNo, se.SeansNo, f.FilmAdi, sa.SalonAdi,
                 CONVERT(varchar(19), se.BaslangicZamani, 126) AS BaslangicZamani,
                 k.SiraNo, k.SutunNo, k.KoltukTipi, k.KoltukSira,
                 m.MusteriNo, m.Ad + N' ' + m.Soyad AS Musteri, m.Eposta,
                 t.TarifeAdi, b.BirimFiyat,
                 CONVERT(varchar(19), b.SatisZamani, 126) AS SatisZamani,
                 CASE WHEN se.BaslangicZamani <= SYSDATETIME() THEN 1 ELSE 0 END AS Basladi
          FROM dbo.BILET b
          INNER JOIN dbo.SEANS se ON se.SeansNo = b.SeansNo
          INNER JOIN dbo.FILM f ON f.FilmNo = se.FilmNo
          INNER JOIN dbo.SALON sa ON sa.SalonNo = se.SalonNo
          INNER JOIN (
            SELECT KoltukNo, SiraNo, SutunNo, KoltukTipi,
                   CAST(ROW_NUMBER() OVER (PARTITION BY SalonNo ORDER BY SiraNo, SutunNo) AS int) AS KoltukSira
            FROM dbo.KOLTUK
          ) k ON k.KoltukNo = b.KoltukNo
          INNER JOIN dbo.MUSTERI m ON m.MusteriNo = b.MusteriNo
          INNER JOIN dbo.TARIFE t ON t.TarifeNo = b.TarifeNo
          WHERE @q = N''
             OR (m.Ad + N' ' + m.Soyad) LIKE N'%' + @q + N'%'
             OR m.Eposta LIKE N'%' + @q + N'%'
             OR f.FilmAdi LIKE N'%' + @q + N'%'
             OR CAST(b.BiletNo AS nvarchar(20)) = @q
          ORDER BY b.SatisZamani DESC, b.BiletNo DESC
        `);
      res.json(sonuc.recordset);
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.post('/api/biletler', async (req, res) => {
    try {
      const govde = req.body || {};
      const seansNo = tamSayi(govde.seansNo);
      const musteriNo = tamSayi(govde.musteriNo);
      const ortakTarifeNo = tamSayi(govde.tarifeNo);
      const hamListe = Array.isArray(govde.koltuklar) ? govde.koltuklar : [];
      if (!seansNo || !musteriNo) {
        return res.status(400).json({ hata: 'Seans ve musteri secimi zorunludur.' });
      }

      // Iki bicim desteklenir:
      //   [{ koltukNo, tarifeNo }, ...]  (koltuk basina tarife)
      //   [koltukNo, ...] + govde.tarifeNo (tum koltuklara tek tarife)
      const gorulen = new Set();
      const koltuklar = [];
      for (const oge of hamListe) {
        const nesne = oge !== null && typeof oge === 'object' ? oge : { koltukNo: oge, tarifeNo: ortakTarifeNo };
        const koltukNo = tamSayi(nesne.koltukNo);
        const tarifeNo = tamSayi(nesne.tarifeNo);
        if (!koltukNo) continue;
        if (!tarifeNo) {
          return res.status(400).json({ hata: 'Her koltuk icin tarife secimi zorunludur.' });
        }
        if (gorulen.has(koltukNo)) continue;
        gorulen.add(koltukNo);
        koltuklar.push({ koltukNo, tarifeNo });
      }
      if (koltuklar.length === 0) {
        return res.status(400).json({ hata: 'En az bir koltuk secmelisiniz.' });
      }
      if (koltuklar.length > 10) {
        return res.status(400).json({ hata: 'Tek islemde en fazla 10 koltuk satilabilir.' });
      }

      const pool = await db.havuzAl();
      const islem = new sql.Transaction(pool);
      await islem.begin();

      const biletler = [];
      try {
        for (const koltuk of koltuklar) {
          const rq = new sql.Request(islem);
          rq.input('SeansNo', sql.Int, seansNo);
          rq.input('KoltukNo', sql.Int, koltuk.koltukNo);
          rq.input('MusteriNo', sql.Int, musteriNo);
          rq.input('TarifeNo', sql.SmallInt, koltuk.tarifeNo);
          const sonuc = await rq.execute('dbo.usp_BiletSat');
          if (sonuc.recordset && sonuc.recordset[0]) {
            biletler.push({ ...sonuc.recordset[0], TarifeNo: koltuk.tarifeNo });
          }
        }
        await islem.commit();
      } catch (hata) {
        try { await islem.rollback(); } catch (_) { /* islem zaten geri alinmis olabilir */ }
        throw hata;
      }
      res.status(201).json({ basarili: true, biletler });
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.post('/api/biletler/:id/iptal', async (req, res) => {
    try {
      const biletNo = tamSayi(req.params.id);
      if (!biletNo) return res.status(400).json({ hata: 'Gecersiz bilet numarasi.' });
      const pool = await db.havuzAl();
      const sonuc = await pool.request()
        .input('BiletNo', sql.Int, biletNo)
        .execute('dbo.usp_BiletIptal');
      res.json(sonuc.recordset && sonuc.recordset[0] ? sonuc.recordset[0] : { mesaj: 'Bilet iptal edildi.' });
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Salonlar (kapasite KOLTUK tablosundan hesaplanir)
  // -------------------------------------------------------------------------
  app.get('/api/salonlar', async (req, res) => {
    try {
      const pool = await db.havuzAl();
      const salonlar = await pool.request().query(`
        SELECT sa.SalonNo, sa.SalonAdi, sa.SalonTipi,
               COUNT(k.KoltukNo) AS Kapasite,
               SUM(CASE WHEN k.KoltukTipi = N'VIP' THEN 1 ELSE 0 END) AS VipKoltuk,
               SUM(CASE WHEN k.KoltukTipi = N'Engelli' THEN 1 ELSE 0 END) AS EngelliKoltuk,
               MAX(k.SiraNo) AS SiraSayisi,
               MAX(k.SutunNo) AS SutunSayisi
        FROM dbo.SALON sa
        INNER JOIN dbo.KOLTUK k ON k.SalonNo = sa.SalonNo
        GROUP BY sa.SalonNo, sa.SalonAdi, sa.SalonTipi
        ORDER BY sa.SalonNo
      `);
      const koltuklar = await pool.request().query(`
        SELECT SalonNo, KoltukNo, SiraNo, SutunNo, KoltukTipi,
               CAST(ROW_NUMBER() OVER (PARTITION BY SalonNo ORDER BY SiraNo, SutunNo) AS int) AS KoltukSira
        FROM dbo.KOLTUK
        ORDER BY SalonNo, SiraNo, SutunNo
      `);
      const koltukMap = new Map();
      for (const k of koltuklar.recordset) {
        if (!koltukMap.has(k.SalonNo)) koltukMap.set(k.SalonNo, []);
        koltukMap.get(k.SalonNo).push(k);
      }
      res.json(salonlar.recordset.map((s) => ({ ...s, koltuklar: koltukMap.get(s.SalonNo) || [] })));
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  // -------------------------------------------------------------------------
  // Raporlar (gorunumler + ozet sorgular)
  // -------------------------------------------------------------------------
  app.get('/api/raporlar', async (req, res) => {
    try {
      const pool = await db.havuzAl();

      const ozet = (await pool.request().query(`
        SELECT
          (SELECT COUNT(*) FROM dbo.FILM) AS FilmSayisi,
          (SELECT COUNT(*) FROM dbo.SALON) AS SalonSayisi,
          (SELECT COUNT(*) FROM dbo.KOLTUK) AS KoltukSayisi,
          (SELECT COUNT(*) FROM dbo.SEANS WHERE BaslangicZamani >= SYSDATETIME()) AS YaklasanSeans,
          (SELECT COUNT(*) FROM dbo.MUSTERI) AS MusteriSayisi,
          (SELECT COUNT(*) FROM dbo.BILET) AS BiletSayisi,
          (SELECT COALESCE(SUM(BirimFiyat), 0) FROM dbo.BILET) AS ToplamCiro
      `)).recordset[0];

      const gunlukCiro = (await pool.request().query(`
        SELECT CONVERT(char(10), SatisGunu, 23) AS SatisGunu, BiletSayisi, Ciro, MusteriSayisi
        FROM dbo.vw_GunlukCiro
        ORDER BY SatisGunu
      `)).recordset;

      const doluluk = (await pool.request().query(`
        SELECT TOP (12) SeansNo, FilmAdi, SalonAdi,
               CONVERT(varchar(19), BaslangicZamani, 126) AS BaslangicZamani,
               Kapasite, Satilan, Bos, DolulukYuzde
        FROM dbo.vw_SalonDoluluk
        WHERE BaslangicZamani >= SYSDATETIME()
        ORDER BY DolulukYuzde DESC, BaslangicZamani
      `)).recordset;

      const filmHasilat = (await pool.request().query(`
        SELECT f.FilmAdi,
               COUNT(b.BiletNo) AS SatilanBilet,
               COALESCE(SUM(b.BirimFiyat), 0) AS Hasilat
        FROM dbo.FILM f
        LEFT JOIN dbo.SEANS s ON s.FilmNo = f.FilmNo
        LEFT JOIN dbo.BILET b ON b.SeansNo = s.SeansNo
        GROUP BY f.FilmNo, f.FilmAdi
        ORDER BY Hasilat DESC, f.FilmAdi
      `)).recordset;

      const tarifeDagilim = (await pool.request().query(`
        SELECT t.TarifeAdi,
               COUNT(b.BiletNo) AS BiletSayisi,
               COALESCE(SUM(b.BirimFiyat), 0) AS ToplamTutar
        FROM dbo.TARIFE t
        LEFT JOIN dbo.BILET b ON b.TarifeNo = t.TarifeNo
        GROUP BY t.TarifeNo, t.TarifeAdi
        ORDER BY BiletSayisi DESC, t.TarifeAdi
      `)).recordset;

      const sonHareketler = (await pool.request().query(`
        SELECT TOP (12) HareketNo, BiletNo, SeansNo, IslemTuru, BirimFiyat,
               CONVERT(varchar(19), IslemZamani, 126) AS IslemZamani
        FROM dbo.BILET_HAREKET
        ORDER BY HareketNo DESC
      `)).recordset;

      res.json({ ozet, gunlukCiro, doluluk, filmHasilat, tarifeDagilim, sonHareketler });
    } catch (hata) {
      hataGonder(res, hata);
    }
  });

  app.use('/api', (req, res) => {
    res.status(404).json({ hata: 'API yolu bulunamadi.' });
  });

  return app;
}

async function startServer(secenekler = {}) {
  if (secenekler.configDir) db.ayarKlasoruAyarla(secenekler.configDir);
  db.ayarlariYukle();
  await db.baglan();
  const app = appOlustur();
  const port = secenekler.port === undefined ? Number(process.env.PORT || 3177) : secenekler.port;
  return new Promise((resolve, reject) => {
    const server = app.listen(port, '127.0.0.1', () => {
      resolve({ app, server, port: server.address().port });
    });
    server.on('error', reject);
  });
}

if (require.main === module) {
  startServer().then(({ port }) => {
    console.log('Sinema Bilet Sistemi calisiyor: http://localhost:' + port);
  }).catch((hata) => {
    console.error('Sunucu baslatilamadi:', hata);
    process.exit(1);
  });
}

module.exports = { startServer, appOlustur };
