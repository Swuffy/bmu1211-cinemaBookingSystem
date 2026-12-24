'use strict';

/**
 * Veritabani baglanti katmani.
 * - Ayarlar kullanici klasorundeki ayarlar.json dosyasinda tutulur.
 * - SQL Server'a ODBC (msnodesqlv8) ile baglanilir; LocalDB ve SQL kimlik
 *   dogrulamasi desteklenir.
 * - Uygulama ilk acilista SinemaDB yoksa "kurulum gerekli" durumuna gecer;
 *   kullanici "Veritabanini Kur" dediginde sql/kurulum.sql calistirilir.
 */

const fs = require('fs');
const path = require('path');
const sql = require('mssql/msnodesqlv8');

const VARSAYILAN_AYARLAR = {
  server: '(localdb)\\MSSQLLocalDB',
  database: 'SinemaDB',
  driver: 'ODBC Driver 17 for SQL Server',
  trustedConnection: true,
  user: '',
  password: '',
  encrypt: false
};

const DRIVER_ADAYLARI = [
  'ODBC Driver 18 for SQL Server',
  'ODBC Driver 17 for SQL Server',
  'ODBC Driver 13 for SQL Server',
  'SQL Server'
];

let ayarKlasoru = path.join(__dirname, 'data');
let ayarlar = { ...VARSAYILAN_AYARLAR };
let havuz = null;
let durum = {
  sunucuErisilebilir: false,
  veritabaniHazir: false,
  mesaj: null,
  hata: null
};

function ayarDosyasi() {
  return path.join(ayarKlasoru, 'ayarlar.json');
}

function ayarKlasoruAyarla(klasor) {
  if (klasor) ayarKlasoru = klasor;
}

function guvenliVeritabaniAdi() {
  const ad = String(ayarlar.database || 'SinemaDB').trim();
  if (!/^[A-Za-z_][A-Za-z0-9_]{0,60}$/.test(ad)) {
    throw new Error('Veritabani adi yalnizca harf, rakam ve alt cizgi icerebilir.');
  }
  return ad;
}

function odbcDeger(deger) {
  const metin = String(deger == null ? '' : deger);
  if (/[;{}\s]/.test(metin)) {
    return '{' + metin.replace(/\}/g, '}}') + '}';
  }
  return metin;
}

function baglantiMetni(ayar, veritabaniAdi, zorlaSifreli) {
  const surucu = ayar.driver || 'ODBC Driver 17 for SQL Server';
  const parcalar = [
    'Driver={' + surucu + '}',
    'Server=' + odbcDeger(ayar.server),
    'Database=' + odbcDeger(veritabaniAdi)
  ];
  if (ayar.trustedConnection) {
    parcalar.push('Trusted_Connection=Yes');
  } else {
    parcalar.push('UID=' + odbcDeger(ayar.user));
    parcalar.push('PWD=' + odbcDeger(ayar.password));
  }
  parcalar.push('TrustServerCertificate=Yes');
  parcalar.push('Encrypt=' + (zorlaSifreli || ayar.encrypt ? 'Yes' : 'No'));
  return parcalar.join(';') + ';';
}

function hataMetni(hata) {
  if (!hata) return 'Bilinmeyen hata';
  const asil = hata.originalError && hata.originalError.info && hata.originalError.info.message;
  return String(asil || hata.message || hata);
}

async function havuzAc(veritabaniAdi) {
  const denenecekSuruculer = [ayarlar.driver, ...DRIVER_ADAYLARI].filter(
    (s, i, dizi) => s && dizi.indexOf(s) === i
  );
  let sonHata = null;

  for (const surucu of denenecekSuruculer) {
    let sifreliDenendi = false;
    for (const zorlaSifreli of [false, true]) {
      if (zorlaSifreli) {
        if (ayarlar.encrypt || sifreliDenendi) continue;
        sifreliDenendi = true;
      }
      const denemeAyari = { ...ayarlar, driver: surucu };
      try {
        const yeniHavuz = new sql.ConnectionPool({
          connectionString: baglantiMetni(denemeAyari, veritabaniAdi, zorlaSifreli)
        });
        await yeniHavuz.connect();
        await yeniHavuz.request().query('SELECT 1 AS ok');
        if (surucu !== ayarlar.driver) {
          ayarlar.driver = surucu;
          try { ayarlariKaydet(ayarlar); } catch (_) { /* ayar dosyasi yazilamazsa devam et */ }
        }
        return yeniHavuz;
      } catch (hata) {
        sonHata = hata;
        const mesaj = hataMetni(hata).toLowerCase();
        const surucuSorunu =
          mesaj.includes('im002') ||
          mesaj.includes('data source name not found') ||
          mesaj.includes('specified driver could not be loaded') ||
          mesaj.includes('driver') && mesaj.includes('not found');
        const sertifikaSorunu =
          mesaj.includes('ssl') || mesaj.includes('certificate') || mesaj.includes('encrypt');
        if (sertifikaSorunu && !zorlaSifreli) continue;
        if (surucuSorunu) break;
        // Sunucu / kimlik dogrulama hatasi: baska surucu denemek anlamsiz.
        if (!sertifikaSorunu) throw hata;
      }
    }
  }
  throw sonHata || new Error('SQL Server baglantisi kurulamadi.');
}

async function baglantiyiKapat() {
  if (havuz) {
    const eski = havuz;
    havuz = null;
    try { await eski.close(); } catch (_) { /* yoksay */ }
  }
}

function durumBilgisi() {
  return {
    sunucuErisilebilir: durum.sunucuErisilebilir,
    veritabaniHazir: durum.veritabaniHazir,
    mesaj: durum.mesaj,
    hata: durum.hata,
    ayarlar: genelAyarlar()
  };
}

function genelAyarlar() {
  return {
    server: ayarlar.server,
    database: ayarlar.database,
    driver: ayarlar.driver,
    trustedConnection: !!ayarlar.trustedConnection,
    user: ayarlar.user || '',
    encrypt: !!ayarlar.encrypt
  };
}

function ayarlariYukle() {
  try {
    const dosya = ayarDosyasi();
    if (fs.existsSync(dosya)) {
      const okunan = JSON.parse(fs.readFileSync(dosya, 'utf8'));
      ayarlar = { ...VARSAYILAN_AYARLAR, ...okunan };
    } else {
      ayarlar = { ...VARSAYILAN_AYARLAR };
    }
  } catch (hata) {
    ayarlar = { ...VARSAYILAN_AYARLAR };
  }
  return ayarlar;
}

function ayarlariKaydet(yeniAyarlar) {
  const onceki = { ...ayarlar };
  const birlesik = { ...VARSAYILAN_AYARLAR, ...yeniAyarlar };
  if (!birlesik.password && yeniAyarlar && yeniAyarlar.password === undefined && onceki.password) {
    birlesik.password = onceki.password;
  }
  ayarlar = birlesik;
  fs.mkdirSync(ayarKlasoru, { recursive: true });
  fs.writeFileSync(ayarDosyasi(), JSON.stringify(ayarlar, null, 2), 'utf8');
}

async function baglan() {
  await baglantiyiKapat();
  durum = { sunucuErisilebilir: false, veritabaniHazir: false, mesaj: null, hata: null };

  try {
    const dbAdi = guvenliVeritabaniAdi();
    const master = await havuzAc('master');
    try {
      durum.sunucuErisilebilir = true;
      const sonuc = await master.request().query(`
        SELECT CASE WHEN DB_ID(N'${dbAdi}') IS NOT NULL THEN 1 ELSE 0 END AS VarMi,
               CASE WHEN OBJECT_ID(N'${dbAdi}.dbo.BILET') IS NOT NULL THEN 1 ELSE 0 END AS TabloVarMi
      `);
      const satir = sonuc.recordset[0];
      if (satir && satir.VarMi && satir.TabloVarMi) {
        havuz = await havuzAc(dbAdi);
        durum.veritabaniHazir = true;
        durum.mesaj = 'Veritabani hazir.';
      } else if (satir && satir.VarMi) {
        durum.mesaj = dbAdi + ' veritabani var ancak tablolar eksik. Kurulumu yeniden calistirin.';
      } else {
        durum.mesaj = dbAdi + ' veritabani henuz olusturulmamis. "Veritabanini Kur" ile olusturabilirsiniz.';
      }
    } finally {
      try { await master.close(); } catch (_) { /* yoksay */ }
    }
  } catch (hata) {
    durum.hata = hataMetni(hata);
    durum.mesaj = 'SQL Server baglantisi kurulamadi.';
  }
  return durumBilgisi();
}

async function yeniAyarlarlaBaglan(yeniAyarlar) {
  if (yeniAyarlar && typeof yeniAyarlar === 'object') {
    // Sifre bos gonderildiyse ve SQL kimlik dogrulamasi kullaniliyorsa mevcut sifreyi koru.
    const kopya = { ...yeniAyarlar };
    if (!kopya.trustedConnection && !kopya.password) {
      delete kopya.password;
    }
    ayarlariKaydet(kopya);
  }
  return baglan();
}

async function havuzAl() {
  if (!havuz || !durum.veritabaniHazir) {
    const hata = new Error(durum.mesaj || durum.hata || 'Veritabani baglantisi hazir degil.');
    hata.status = 503;
    throw hata;
  }
  return havuz;
}

async function kurulumYap() {
  await baglantiyiKapat();
  const dbAdi = guvenliVeritabaniAdi();
  let master;
  try {
    master = await havuzAc('master');
    await master.request().query(`IF DB_ID(N'${dbAdi}') IS NULL CREATE DATABASE [${dbAdi}];`);
  } finally {
    if (master) { try { await master.close(); } catch (_) { /* yoksay */ } }
  }

  const betikYolu = path.join(__dirname, 'sql', 'kurulum.sql');
  const betik = fs.readFileSync(betikYolu, 'utf8').replace(/^\uFEFF/, '');
  const parcalar = betik
    .split(/^\s*GO\s*$/gim)
    .map((p) => p.trim())
    .filter((p) => p.length > 0);

  const hedef = await havuzAc(dbAdi);
  try {
    for (const parca of parcalar) {
      await hedef.request().batch(parca);
    }
  } catch (hata) {
    const yeni = new Error(
      'Kurulum betigi calistirilirken hata olustu: ' + hataMetni(hata) +
      ' (Veritabani kismen olusturulmus olabilir; SSMS uzerinden tam betigi calistirabilirsiniz.)'
    );
    yeni.status = 400;
    try { await hedef.close(); } catch (_) { /* yoksay */ }
    await baglan();
    throw yeni;
  }
  try { await hedef.close(); } catch (_) { /* yoksay */ }

  const sonuc = await baglan();
  if (!sonuc.veritabaniHazir) {
    const hata = new Error(sonuc.hata || sonuc.mesaj || 'Kurulum sonrasi veritabani hazir degil.');
    hata.status = 400;
    throw hata;
  }
  return sonuc;
}

module.exports = {
  sql,
  ayarKlasoruAyarla,
  ayarlariYukle,
  ayarlariKaydet,
  genelAyarlar,
  durumBilgisi,
  baglan,
  yeniAyarlarlaBaglan,
  havuzAl,
  kurulumYap,
  hataMetni
};
