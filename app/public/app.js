(() => {
  'use strict';

  const $ = (sec) => document.querySelector(sec);
  const $$ = (sec) => Array.from(document.querySelectorAll(sec));

  const state = {
    durum: null,
    sayfa: 'filmler',
    filmler: [],
    seanslar: [],
    salonSeanslar: [],
    tarifeler: [],
    gorunenMusteriler: [],
    seciliSeansNo: null,
    harita: null,
    seciliKoltuklar: new Map(),
    varsayilanTarifeNo: null,
    seciliMusteri: null,
    satisEdiliyor: false
  };

  const esc = (deger) => String(deger == null ? '' : deger).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  const para = (n) => Number(n || 0).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺';
  const sayi = (n) => Number(n || 0).toLocaleString('tr-TR');
  const cap = (s) => s ? s.charAt(0).toLocaleUpperCase('tr-TR') + s.slice(1) : s;

  function tarihNesnesi(iso) {
    if (!iso) return null;
    const d = new Date(iso);
    return isNaN(d.getTime()) ? null : d;
  }
  function tarihSaat(iso) {
    const d = tarihNesnesi(iso);
    if (!d) return '-';
    return d.toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric' }) + ' ' +
      d.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
  }
  function tarihKisa(iso) {
    const d = tarihNesnesi(iso);
    if (!d) return '-';
    return d.toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric' });
  }
  function saat(iso) {
    const d = tarihNesnesi(iso);
    if (!d) return '-';
    return d.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
  }
  function gunBaslik(iso) {
    const d = tarihNesnesi(iso);
    if (!d) return '-';
    return cap(d.toLocaleDateString('tr-TR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }));
  }
  function ymdKisa(ymd) {
    return ymd ? ymd.split('-').reverse().join('.') : '-';
  }
  function yasMetni(yas) {
    return Number(yas) === 0 ? 'Genel' : Number(yas) + '+';
  }

  async function api(yol, secenekler) {
    const cevap = await fetch(yol, secenekler);
    let veri = null;
    try { veri = await cevap.json(); } catch (_) { veri = null; }
    if (!cevap.ok) {
      const mesaj = veri && veri.hata ? veri.hata : 'İstek başarısız oldu (' + cevap.status + ').';
      const hata = new Error(mesaj);
      hata.status = cevap.status;
      throw hata;
    }
    return veri;
  }
  const post = (yol, govde) => api(yol, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(govde || {})
  });

  function toast(mesaj, tur) {
    const kutu = document.createElement('div');
    kutu.className = 'toast' + (tur ? ' ' + tur : '');
    kutu.textContent = mesaj;
    $('#toastlar').appendChild(kutu);
    setTimeout(() => { kutu.remove(); }, 4200);
  }

  // ==========================================================================
  // BAĞLANTI DURUMU
  // ==========================================================================
  function durumArayuzu() {
    const d = state.durum || { sunucuErisilebilir: false, veritabaniHazir: false, ayarlar: {} };
    const nokta = $('#durum-noktasi');
    nokta.classList.remove('hazir', 'kurulum', 'hata');
    const bant = $('#uyari-bandi');
    const kurulumDugme = $('#uyari-kurulum');

    if (d.veritabaniHazir) {
      nokta.classList.add('hazir');
      $('#durum-metni').textContent = 'Bağlı';
      nokta.title = 'Veritabanı bağlantısı hazır.';
      bant.classList.add('gizli');
      bant.classList.remove('hata');
    } else if (d.sunucuErisilebilir) {
      nokta.classList.add('kurulum');
      $('#durum-metni').textContent = 'Kurulum gerekli';
      nokta.title = d.mesaj || 'Veritabanı kurulumu gerekiyor.';
      bant.classList.remove('gizli', 'hata');
      $('#uyari-metni').textContent = d.mesaj || 'Veritabanı kurulumu gerekiyor.';
      kurulumDugme.classList.remove('gizli');
    } else {
      nokta.classList.add('hata');
      $('#durum-metni').textContent = 'Bağlantı yok';
      nokta.title = d.hata || d.mesaj || 'SQL Server bağlantısı kurulamadı.';
      bant.classList.remove('gizli');
      bant.classList.add('hata');
      $('#uyari-metni').textContent = d.hata || d.mesaj || 'SQL Server bağlantısı kurulamadı.';
      kurulumDugme.classList.add('gizli');
    }
  }

  async function durumuYenile() {
    try {
      state.durum = await api('/api/durum');
    } catch (hata) {
      state.durum = { sunucuErisilebilir: false, veritabaniHazir: false, hata: hata.message, ayarlar: {} };
    }
    durumArayuzu();
    if (state.durum.veritabaniHazir) {
      await verileriYukle();
      sayfayaGec(state.sayfa);
    }
  }

  async function verileriYukle() {
    try {
      const [tarifeler, musteriler, filmler] = await Promise.all([
        api('/api/tarifeler'), api('/api/musteriler'), api('/api/filmler')
      ]);
      state.tarifeler = tarifeler;
      state.gorunenMusteriler = musteriler;
      state.filmler = filmler;
      varsayilanTarifeAyarla();
      turFiltresiniDoldur();
      filmSelectDoldur();
      musteriListesiniCiz();
      filmleriCiz();
      await seanslariYukle();
    } catch (hata) {
      toast(hata.message, 'hata');
    }
  }

  // ==========================================================================
  // SAYFA GEÇİŞİ
  // ==========================================================================
  function sayfayaGec(sayfa) {
    state.sayfa = sayfa;
    $$('.sekme').forEach((b) => b.classList.toggle('aktif', b.dataset.sayfa === sayfa));
    $$('.sayfa').forEach((s) => s.classList.toggle('aktif', s.id === 'sayfa-' + sayfa));
    if (!state.durum || !state.durum.veritabaniHazir) return;
    if (sayfa === 'filmler') filmleriYukle();
    else if (sayfa === 'seanslar') seanslariYukle();
    else if (sayfa === 'satis') satisSayfasiHazirla();
    else if (sayfa === 'biletler') biletleriYukle();
    else if (sayfa === 'raporlar') raporlariYukle();
    else if (sayfa === 'salonlar') salonlariYukle();
  }

  // ==========================================================================
  // FİLMLER
  // ==========================================================================
  async function filmleriYukle() {
    try {
      state.filmler = await api('/api/filmler');
      turFiltresiniDoldur();
      filmSelectDoldur();
      filmleriCiz();
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  function turFiltresiniDoldur() {
    const secim = $('#tur-filtresi');
    const onceki = secim.value;
    const turler = [...new Set(state.filmler.flatMap((f) => f.turler))].sort((a, b) => a.localeCompare(b, 'tr'));
    secim.innerHTML = '<option value="">Tüm türler</option>' +
      turler.map((t) => `<option value="${esc(t)}">${esc(t)}</option>`).join('');
    if (turler.includes(onceki)) secim.value = onceki;
  }

  function filmSelectDoldur() {
    const secim = $('#seans-film');
    const onceki = secim.value;
    secim.innerHTML = '<option value="">Tüm filmler</option>' +
      state.filmler.map((f) => `<option value="${f.filmNo}">${esc(f.filmAdi)}</option>`).join('');
    if (onceki) secim.value = onceki;
  }

  function filmleriCiz() {
    const q = $('#film-arama').value.trim().toLocaleLowerCase('tr-TR');
    const tur = $('#tur-filtresi').value;
    const liste = state.filmler.filter((f) => {
      if (tur && !f.turler.includes(tur)) return false;
      if (!q) return true;
      const metin = [f.filmAdi, f.yonetmen, f.ozet, f.dil, ...f.turler,
        ...f.oyuncular.map((o) => o.oyuncu + ' ' + o.rol)].join(' ').toLocaleLowerCase('tr-TR');
      return metin.includes(q);
    });
    $('#film-bos').classList.toggle('gizli', liste.length > 0);
    $('#film-grid').innerHTML = liste.map((f) => {
      const oyuncular = f.oyuncular.length
        ? f.oyuncular.map((o) => `<li><b>${esc(o.oyuncu)}</b> — ${esc(o.rol)}</li>`).join('')
        : '<li class="soluk">Kadro bilgisi yok.</li>';
      return `
        <article class="film-kart">
          <div class="film-ust">
            <div class="film-poster" aria-hidden="true">${esc(f.filmAdi.charAt(0))}</div>
            <div>
              <h3>${esc(f.filmAdi)}</h3>
              <div class="film-rozetler">
                <span class="rozet">${f.sureDk} dk</span>
                <span class="rozet yas">${esc(yasMetni(f.yasSiniri))}</span>
                <span class="rozet">${esc(f.dil)}</span>
              </div>
            </div>
          </div>
          <p class="film-ozet">${esc(f.ozet || 'Özet bulunmuyor.')}</p>
          <div class="tur-etiketleri">${f.turler.map((t) => `<span class="rozet">${esc(t)}</span>`).join('')}</div>
          <dl class="film-bilgi">
            <div><dt>Yönetmen</dt><dd>${esc(f.yonetmen)}</dd></div>
            <div><dt>Vizyon</dt><dd>${esc(ymdKisa(f.vizyonTarihi))}</dd></div>
            <div><dt>Seans</dt><dd>${f.seansSayisi} seans</dd></div>
          </dl>
          <details class="kadro">
            <summary>Oyuncu kadrosu (${f.oyuncular.length})</summary>
            <ul>${oyuncular}</ul>
          </details>
        </article>`;
    }).join('');
  }

  // ==========================================================================
  // SEANSLAR
  // ==========================================================================
  async function seanslariYukle() {
    try {
      state.seanslar = await api('/api/seanslar');
      seansTarihSecenekleriniDoldur();
      seanslariCiz();
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  function seansTarihSecenekleriniDoldur() {
    const secim = $('#seans-tarih');
    const onceki = secim.value;
    const tarihler = [...new Set(state.seanslar.map((s) => s.BaslangicZamani.slice(0, 10)))];
    secim.innerHTML = '<option value="">Tüm tarihler</option>' +
      tarihler.map((t) => `<option value="${t}">${esc(gunBaslik(t + 'T00:00:00'))}</option>`).join('');
    if (tarihler.includes(onceki)) secim.value = onceki;
  }

  function seanslariCiz() {
    const filmNo = $('#seans-film').value;
    const tarih = $('#seans-tarih').value;
    const liste = state.seanslar.filter((s) => {
      if (filmNo && String(s.FilmNo) !== filmNo) return false;
      if (tarih && s.BaslangicZamani.slice(0, 10) !== tarih) return false;
      return true;
    });
    const kap = $('#seans-liste');
    if (liste.length === 0) {
      kap.innerHTML = '<div class="panel"><div class="bos-durum">Seçilen ölçütlere uygun yaklaşan seans bulunamadı.</div></div>';
      return;
    }
    const gruplar = new Map();
    for (const s of liste) {
      const gun = s.BaslangicZamani.slice(0, 10);
      if (!gruplar.has(gun)) gruplar.set(gun, []);
      gruplar.get(gun).push(s);
    }
    kap.innerHTML = Array.from(gruplar.entries()).map(([gun, seanslar]) => `
      <div class="seans-gun">
        <div class="gun-baslik">${esc(gunBaslik(seanslar[0].BaslangicZamani))}</div>
        <div class="gun-seanslari">
          ${seanslar.map((s) => {
            const oran = s.Kapasite > 0 ? Math.round((s.SatilanKoltuk / s.Kapasite) * 100) : 0;
            return `
              <article class="seans-kart">
                <div class="seans-saat">
                  <strong>${esc(saat(s.BaslangicZamani))} – ${esc(saat(s.BitisZamani))}</strong>
                  <span>${s.SureDk} dk · ${esc(yasMetni(s.YasSiniri))}</span>
                </div>
                <h3>${esc(s.FilmAdi)}</h3>
                <div class="seans-meta">
                  <span class="rozet altin">${esc(s.SalonAdi)}</span>
                  <span class="rozet">${esc(s.SalonTipi)}</span>
                  <span class="rozet">Seans #${s.SeansNo}</span>
                </div>
                <div class="seans-alt">
                  <span class="doluluk-metin"><b>${s.SatilanKoltuk}</b> / ${s.Kapasite} dolu · <b>${s.BosKoltuk}</b> boş (%${oran})</span>
                  <button class="birincil-dugme kucuk" data-seans-sec="${s.SeansNo}">${s.BosKoltuk > 0 ? 'Koltuk Seç →' : 'Dolu'}</button>
                </div>
              </article>`;
          }).join('')}
        </div>
      </div>
    `).join('');
  }

  async function satisaGit(seansNo) {
    state.seciliSeansNo = seansNo;
    state.seciliKoltuklar.clear();
    $('#satis-sonuc').classList.add('gizli');
    sayfayaGec('satis');
  }

  // ==========================================================================
  // BİLET SATIŞI
  // ==========================================================================
  function satisSeansSecenekleriDoldur() {
    const secim = $('#satis-seans');
    const onceki = state.seciliSeansNo ? String(state.seciliSeansNo) : secim.value;
    const gruplar = new Map();
    for (const s of state.seanslar) {
      const gun = s.BaslangicZamani.slice(0, 10);
      if (!gruplar.has(gun)) gruplar.set(gun, []);
      gruplar.get(gun).push(s);
    }
    let html = '';
    for (const [gun, seanslar] of gruplar) {
      html += `<optgroup label="${esc(gunBaslik(seanslar[0].BaslangicZamani))}">`;
      for (const s of seanslar) {
        html += `<option value="${s.SeansNo}">${esc(saat(s.BaslangicZamani))} — ${esc(s.FilmAdi)} · ${esc(s.SalonAdi)} (${s.BosKoltuk} boş)</option>`;
      }
      html += '</optgroup>';
    }
    secim.innerHTML = html || '<option value="">Yaklaşan seans yok</option>';
    if (onceki && state.seanslar.some((s) => String(s.SeansNo) === onceki)) {
      secim.value = onceki;
    } else if (state.seanslar.length) {
      secim.value = String(state.seanslar[0].SeansNo);
    }
  }

  async function satisSayfasiHazirla() {
    if (!state.tarifeler.length || !state.filmler.length) await verileriYukle();
    satisSeansSecenekleriDoldur();
    varsayilanTarifeAyarla();
    musteriListesiniCiz();
    seciliMusteriCiz();
    const secim = $('#satis-seans');
    const secili = state.seciliSeansNo || (secim.value ? Number(secim.value) : null);
    if (secili && state.seanslar.some((s) => s.SeansNo === secili)) {
      await seansHaritasiYukle(secili);
    } else if (!state.seanslar.length) {
      $('#satis-seans-bilgi').innerHTML = '<div class="bos-durum">Yaklaşan seans bulunmuyor.</div>';
      $('#koltuk-alani').classList.add('gizli');
    }
  }

  async function seansHaritasiYukle(seansNo) {
    state.seciliSeansNo = seansNo;
    state.seciliKoltuklar.clear();
    const secim = $('#satis-seans');
    if (secim.value !== String(seansNo)) secim.value = String(seansNo);
    try {
      const veri = await api('/api/seanslar/' + seansNo + '/koltuklar');
      state.harita = veri;
      seansBilgiCiz();
      koltukHaritasiCiz();
      seciliGuncelle();
    } catch (hata) {
      state.harita = null;
      $('#satis-seans-bilgi').innerHTML = `<div class="bos-durum">${esc(hata.message)}</div>`;
      $('#koltuk-alani').classList.add('gizli');
      toast(hata.message, 'hata');
    }
  }

  function seansBilgiCiz() {
    const s = state.harita.seans;
    $('#satis-seans-bilgi').innerHTML = `
      <div class="film-ad">${esc(s.FilmAdi)}</div>
      <span class="bilgi-parca"><b>${esc(tarihSaat(s.BaslangicZamani))}</b> – ${esc(saat(s.BitisZamani))}</span>
      <span class="bilgi-parca">${esc(s.SalonAdi)} <span class="rozet">${esc(s.SalonTipi)}</span></span>
      <span class="bilgi-parca">Yaş sınırı: <b>${esc(yasMetni(s.YasSiniri))}</b></span>
      <span class="bilgi-parca">Kapasite: <b>${s.Kapasite}</b> · Satılan: <b>${s.SatilanKoltuk}</b> · Boş: <b>${s.BosKoltuk}</b></span>
      ${s.Basladi ? '<span class="rozet yas">Bu seans başladı, bilet satılamaz</span>' : ''}`;
  }

  function koltukHaritasiCiz() {
    const { seans, koltuklar } = state.harita;
    const satirlar = new Map();
    for (const k of koltuklar) {
      if (!satirlar.has(k.SiraNo)) satirlar.set(k.SiraNo, []);
      satirlar.get(k.SiraNo).push(k);
    }
    const html = Array.from(satirlar.entries())
      .sort((a, b) => a[0] - b[0])
      .map(([sira, liste]) => {
        const koltuklarHtml = liste
          .sort((a, b) => a.SutunNo - b.SutunNo)
          .map((k) => {
            const tipSinif = k.KoltukTipi === 'VIP' ? ' tip-vip' : (k.KoltukTipi === 'Engelli' ? ' tip-engelli' : '');
            const engelli = k.Satildi ? ' disabled' : (seans.Basladi ? ' disabled' : '');
            const baslik = `Koltuk ${k.KoltukSira} (${k.KoltukTipi}) — ${k.Satildi ? 'Satılmış' : 'Boş'}`;
            return `<button type="button" class="koltuk${tipSinif}${k.Satildi ? ' satildi' : ''}"${engelli}
              data-koltuk="${k.KoltukNo}" data-sira="${k.SiraNo}" data-sutun="${k.SutunNo}" data-koltuk-sira="${k.KoltukSira}" data-tip="${esc(k.KoltukTipi)}"
              title="${esc(baslik)}">${k.KoltukSira}</button>`;
          }).join('');
        return `<div class="koltuk-satiri"><span class="sira-no">${sira}</span>${koltuklarHtml}</div>`;
      }).join('');
    $('#koltuk-haritasi').innerHTML = html;
    $('#koltuk-alani').classList.remove('gizli');
  }

  function koltukTikla(dugme) {
    if (!dugme || dugme.disabled || !state.harita) return;
    if (state.harita.seans.Basladi) return;
    const koltukNo = Number(dugme.dataset.koltuk);
    if (state.seciliKoltuklar.has(koltukNo)) {
      state.seciliKoltuklar.delete(koltukNo);
      dugme.classList.remove('secili');
    } else {
      if (state.seciliKoltuklar.size >= 10) {
        toast('Tek işlemde en fazla 10 koltuk seçebilirsiniz.', 'hata');
        return;
      }
      state.seciliKoltuklar.set(koltukNo, {
        KoltukNo: koltukNo,
        KoltukSira: Number(dugme.dataset.koltukSira),
        SiraNo: Number(dugme.dataset.sira),
        SutunNo: Number(dugme.dataset.sutun),
        KoltukTipi: dugme.dataset.tip,
        TarifeNo: state.varsayilanTarifeNo
      });
      dugme.classList.add('secili');
    }
    seciliGuncelle();
  }

  function tarifeBul(tarifeNo) {
    return state.tarifeler.find((t) => Number(t.TarifeNo) === Number(tarifeNo)) || null;
  }

  function varsayilanTarifeAyarla() {
    if (tarifeBul(state.varsayilanTarifeNo)) return;
    const tam = state.tarifeler.find((t) => /tam/i.test(t.TarifeAdi));
    state.varsayilanTarifeNo = tam ? tam.TarifeNo : (state.tarifeler[0] ? state.tarifeler[0].TarifeNo : null);
    for (const k of state.seciliKoltuklar.values()) {
      if (!tarifeBul(k.TarifeNo)) k.TarifeNo = state.varsayilanTarifeNo;
    }
  }

  function seciliKoltukSirali() {
    return Array.from(state.seciliKoltuklar.values()).sort((a, b) => a.SiraNo - b.SiraNo || a.SutunNo - b.SutunNo);
  }

  function seciliGuncelle() {
    const secili = seciliKoltukSirali();
    $('#secili-adet').textContent = secili.length + ' koltuk';
    $('#secili-koltuklar').innerHTML = secili.length
      ? secili.map((k) => {
          const tarife = tarifeBul(k.TarifeNo);
          const secenekler = state.tarifeler.map((t) => `<option value="${t.TarifeNo}"${Number(t.TarifeNo) === Number(k.TarifeNo) ? ' selected' : ''}>${esc(t.TarifeAdi)}</option>`).join('');
          return `<div class="koltuk-secim" data-koltuk="${k.KoltukNo}">
            <span class="koltuk-etiket" title="Koltuk ${k.KoltukSira} (${esc(k.KoltukTipi)})"><b>${k.KoltukSira}</b><small>${esc(k.KoltukTipi)}</small></span>
            <select class="girdi kucuk-girdi koltuk-tarife" data-koltuk-tarife="${k.KoltukNo}" aria-label="Koltuk ${k.KoltukSira} tarifesi">${secenekler}</select>
            <span class="koltuk-fiyat">${para(tarife ? tarife.Fiyat : 0)}</span>
            <button type="button" class="koltuk-kaldir" data-kaldir="${k.KoltukNo}" title="Kaldır" aria-label="Koltuk ${k.KoltukSira} seçimini kaldır">✕</button>
          </div>`;
        }).join('')
      : '<span class="soluk">Henüz koltuk seçilmedi.</span>';
    toplamGuncelle();
  }

  function toplamGuncelle() {
    const secili = seciliKoltukSirali();
    const toplam = secili.reduce((acc, k) => {
      const tarife = tarifeBul(k.TarifeNo);
      return acc + (tarife ? Number(tarife.Fiyat) : 0);
    }, 0);
    $('#toplam-tutar').textContent = para(toplam);

    const tarifelerHazir = secili.length > 0 && secili.every((k) => !!tarifeBul(k.TarifeNo));
    const hazir = tarifelerHazir && !!state.seciliMusteri &&
      state.harita && !state.harita.seans.Basladi && !state.satisEdiliyor;
    $('#satis-yap').disabled = !hazir;
    $('#satis-yap').textContent = state.satisEdiliyor ? 'İşleniyor…' : 'Bileti Satın Al';
  }

  function musteriListesiniCiz() {
    const kap = $('#musteri-liste');
    if (!state.gorunenMusteriler.length) {
      kap.innerHTML = '<span class="soluk">Müşteri bulunamadı. Yeni müşteri ekleyebilirsiniz.</span>';
      return;
    }
    const seciliNo = state.seciliMusteri ? Number(state.seciliMusteri.MusteriNo) : null;
    kap.innerHTML = state.gorunenMusteriler.map((m) => `
      <button type="button" class="musteri-satir${Number(m.MusteriNo) === seciliNo ? ' secili' : ''}" data-musteri="${m.MusteriNo}">
        <span><b>${esc(m.Ad + ' ' + m.Soyad)}</b></span>
        <small>${esc(m.Eposta)} · ${esc(m.Telefon)}</small>
      </button>`).join('');
  }

  function seciliMusteriCiz() {
    const kap = $('#secili-musteri');
    if (!state.seciliMusteri) {
      kap.classList.add('soluk');
      kap.textContent = 'Müşteri seçilmedi.';
      return;
    }
    const m = state.seciliMusteri;
    kap.classList.remove('soluk');
    kap.innerHTML = `<b>${esc(m.Ad + ' ' + m.Soyad)}</b><small>${esc(m.Eposta)} · ${esc(m.Telefon)}</small>`;
  }

  function musteriSec(musteriNo) {
    const m = state.gorunenMusteriler.find((x) => Number(x.MusteriNo) === Number(musteriNo));
    if (!m) return;
    state.seciliMusteri = { ...m };
    seciliMusteriCiz();
    musteriListesiniCiz();
    seciliGuncelle();
  }

  async function musterileriAra(q) {
    try {
      state.gorunenMusteriler = await api('/api/musteriler?q=' + encodeURIComponent(q));
      musteriListesiniCiz();
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  async function satisYap() {
    if (state.satisEdiliyor) return;
    const seciliKopya = seciliKoltukSirali();
    if (!state.seciliSeansNo || seciliKopya.length === 0 || !state.seciliMusteri ||
        seciliKopya.some((k) => !tarifeBul(k.TarifeNo))) {
      toast('Seans, koltuk, tarife ve müşteri seçimi zorunludur.', 'hata');
      return;
    }
    const koltuklar = seciliKopya.map((k) => ({ koltukNo: k.KoltukNo, tarifeNo: k.TarifeNo }));
    const seansNo = state.seciliSeansNo;
    const filmAdi = state.harita && state.harita.seans ? state.harita.seans.FilmAdi : '';

    state.satisEdiliyor = true;
    toplamGuncelle();
    let basarili = false;
    let cevap = null;
    try {
      cevap = await post('/api/biletler', {
        seansNo,
        koltuklar,
        musteriNo: state.seciliMusteri.MusteriNo
      });
      basarili = true;
    } catch (hata) {
      toast(hata.message, 'hata');
    } finally {
      state.satisEdiliyor = false;
    }

    try {
      await seanslariYukle();
      satisSeansSecenekleriDoldur();
      await seansHaritasiYukle(seansNo);
      if (basarili && cevap) {
        const biletler = cevap.biletler || [];
        const satirlar = biletler.map((b, i) => {
          const k = seciliKopya[i] || {};
          const tarife = tarifeBul(k.TarifeNo);
          const tarifeAdi = tarife ? ' · ' + esc(tarife.TarifeAdi) : '';
          return `<li>Bilet <b>#${b.BiletNo}</b> · Koltuk ${k.KoltukSira ?? '-'}${tarifeAdi} · ${para(b.BirimFiyat)}</li>`;
        }).join('');
        const toplam = biletler.reduce((acc, b) => acc + Number(b.BirimFiyat || 0), 0);
        $('#satis-sonuc').classList.remove('gizli');
        $('#satis-sonuc').innerHTML = `<b>${esc(filmAdi)}</b> — ${biletler.length} bilet satıldı (toplam ${para(toplam)}).<ul>${satirlar}</ul>`;
        toast(biletler.length + ' bilet satıldı.', 'basarili');
      } else {
        seciliGuncelle();
      }
    } catch (hata) {
      toast(hata.message, 'hata');
      seciliGuncelle();
    }
  }

  // ==========================================================================
  // BİLETLER
  // ==========================================================================
  async function biletleriYukle() {
    try {
      const q = $('#bilet-arama').value.trim();
      const veri = await api('/api/biletler?limit=100&q=' + encodeURIComponent(q));
      const govde = $('#bilet-tablo tbody');
      $('#bilet-bos').classList.toggle('gizli', veri.length > 0);
      govde.innerHTML = veri.map((b) => `
        <tr>
          <td><b>#${b.BiletNo}</b></td>
          <td>${esc(b.FilmAdi)}</td>
          <td>${esc(tarihSaat(b.BaslangicZamani))}<span class="alt-satir">Seans #${b.SeansNo || ''}</span></td>
          <td>${esc(b.SalonAdi)}</td>
          <td>Koltuk ${b.KoltukSira ?? b.SutunNo}<span class="alt-satir">${esc(b.KoltukTipi)}</span></td>
          <td>${esc(b.Musteri)}<span class="alt-satir">${esc(b.Eposta)}</span></td>
          <td><span class="rozet">${esc(b.TarifeAdi)}</span></td>
          <td class="sag"><b>${para(b.BirimFiyat)}</b></td>
          <td>${esc(tarihSaat(b.SatisZamani))}</td>
          <td class="sag">${b.Basladi
            ? '<span class="rozet">Başladı</span>'
            : `<button class="tehlike-dugme" data-iptal="${b.BiletNo}">İptal</button>`}</td>
        </tr>`).join('');
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  async function biletIptal(biletNo) {
    if (!window.confirm('#' + biletNo + ' numaralı bilet iptal edilsin mi? Bu işlem geri alınamaz.')) return;
    try {
      const cevap = await post('/api/biletler/' + biletNo + '/iptal', {});
      toast(cevap.Mesaj || 'Bilet iptal edildi.', 'basarili');
      await biletleriYukle();
    } catch (hata) {
      toast(hata.message, 'hata');
    }
  }

  // ==========================================================================
  // RAPORLAR
  // ==========================================================================
  async function raporlariYukle() {
    try {
      const r = await api('/api/raporlar');
      const o = r.ozet;
      const kartlar = [
        ['Film', sayi(o.FilmSayisi), ''],
        ['Salon', sayi(o.SalonSayisi), ''],
        ['Koltuk', sayi(o.KoltukSayisi), ''],
        ['Yaklaşan Seans', sayi(o.YaklasanSeans), ''],
        ['Müşteri', sayi(o.MusteriSayisi), ''],
        ['Satılan Bilet', sayi(o.BiletSayisi), ''],
        ['Toplam Ciro', para(o.ToplamCiro), 'altin']
      ];
      $('#rapor-kartlari').innerHTML = kartlar.map(([etiket, deger, sinif]) =>
        `<div class="istatistik-kart"><span class="etiket">${esc(etiket)}</span><span class="deger ${sinif}">${esc(deger)}</span></div>`
      ).join('');

      $('#rapor-gunluk tbody').innerHTML = r.gunlukCiro.map((g) => `
        <tr><td>${esc(ymdKisa(g.SatisGunu))}</td><td class="sag">${sayi(g.BiletSayisi)}</td>
        <td class="sag">${sayi(g.MusteriSayisi)}</td><td class="sag"><b>${para(g.Ciro)}</b></td></tr>`).join('')
        || '<tr><td colspan="4" class="soluk">Kayıt yok.</td></tr>';

      $('#rapor-tarife tbody').innerHTML = r.tarifeDagilim.map((t) => `
        <tr><td>${esc(t.TarifeAdi)}</td><td class="sag">${sayi(t.BiletSayisi)}</td>
        <td class="sag"><b>${para(t.ToplamTutar)}</b></td></tr>`).join('');

      const maxHasilat = Math.max(1, ...r.filmHasilat.map((f) => Number(f.Hasilat)));
      $('#rapor-filmler').innerHTML = r.filmHasilat.map((f) => {
        const genislik = Math.max(1.5, (Number(f.Hasilat) / maxHasilat) * 100);
        return `<div class="bar-satir">
          <span class="bar-ad" title="${esc(f.FilmAdi)}">${esc(f.FilmAdi)}</span>
          <span class="bar-iz"><span class="bar-dolgu" style="width:${genislik.toFixed(1)}%"></span></span>
          <span class="bar-deger">${sayi(f.SatilanBilet)} bilet · ${para(f.Hasilat)}</span>
        </div>`;
      }).join('');

      $('#rapor-doluluk tbody').innerHTML = r.doluluk.map((d) => {
        const yuzde = Number(d.DolulukYuzde || 0);
        return `<tr>
          <td>${esc(d.FilmAdi)}</td><td>${esc(d.SalonAdi)}</td><td>${esc(tarihSaat(d.BaslangicZamani))}</td>
          <td class="sag">${d.Kapasite}</td><td class="sag">${d.Satilan}</td><td class="sag">${d.Bos}</td>
          <td><span class="doluluk-cubuk"><i style="width:${Math.min(100, yuzde).toFixed(1)}%"></i></span>%${yuzde.toLocaleString('tr-TR', { maximumFractionDigits: 1 })}</td>
        </tr>`;
      }).join('') || '<tr><td colspan="7" class="soluk">Kayıt yok.</td></tr>';

      $('#rapor-hareketler tbody').innerHTML = r.sonHareketler.map((h) => `
        <tr>
          <td>#${h.HareketNo}</td><td>#${h.BiletNo}</td><td>Seans ${h.SeansNo}</td>
          <td><span class="islem-etiket islem-${esc(h.IslemTuru)}">${esc(h.IslemTuru)}</span></td>
          <td class="sag">${para(h.BirimFiyat)}</td><td>${esc(tarihSaat(h.IslemZamani))}</td>
        </tr>`).join('') || '<tr><td colspan="6" class="soluk">Kayıt yok.</td></tr>';
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  // ==========================================================================
  // SALONLAR
  // ==========================================================================
  async function salonlariYukle() {
    try {
      const [salonlar, seanslar] = await Promise.all([
        api('/api/salonlar'),
        api('/api/seanslar')
      ]);
      state.salonSeanslar = seanslar;
      salonFilmleriDoldur();
      salonDolulukCiz();
      $('#salon-grid').innerHTML = salonlar.map((s) => {
        const satirlar = new Map();
        for (const k of s.koltuklar) {
          if (!satirlar.has(k.SiraNo)) satirlar.set(k.SiraNo, []);
          satirlar.get(k.SiraNo).push(k);
        }
        const plan = Array.from(satirlar.entries()).sort((a, b) => a[0] - b[0]).map(([, liste]) => {
          const kolonlar = liste.sort((a, b) => a.SutunNo - b.SutunNo).map((k) => {
            const sinif = k.KoltukTipi === 'VIP' ? ' vip' : (k.KoltukTipi === 'Engelli' ? ' engelli' : '');
            return `<span class="mini-kol${sinif}" title="Koltuk ${k.KoltukSira} (${esc(k.KoltukTipi)})"></span>`;
          }).join('');
          return `<div class="mini-satir">${kolonlar}</div>`;
        }).join('');
        const normal = s.Kapasite - s.VipKoltuk - s.EngelliKoltuk;
        return `
          <article class="salon-kart">
            <div class="salon-ust">
              <div>
                <h3>${esc(s.SalonAdi)}</h3>
                <div class="seans-meta" style="margin-top:6px">
                  <span class="rozet altin">${esc(s.SalonTipi)}</span>
                  <span class="rozet">${s.SiraSayisi} sıra × ${s.SutunSayisi} sütun</span>
                </div>
              </div>
              <div class="salon-kapasite" style="text-align:right">${s.Kapasite}<small>koltuk (KOLTUK)</small></div>
            </div>
            <div class="salon-ozet">
              <span class="rozet">Normal: ${normal}</span>
              <span class="rozet altin">VIP: ${s.VipKoltuk}</span>
              <span class="rozet">Engelli: ${s.EngelliKoltuk}</span>
            </div>
            <div class="mini-plan"><div class="mini-perde"></div>${plan}</div>
          </article>`;
      }).join('');
    } catch (hata) { toast(hata.message, 'hata'); }
  }

  function salonFilmleriDoldur() {
    const secim = $('#salon-film');
    const onceki = secim.value;
    secim.innerHTML = '<option value="">Film seçin</option>' +
      state.filmler.map((f) => `<option value="${f.filmNo}">${esc(f.filmAdi)}</option>`).join('');
    if (state.filmler.some((f) => String(f.filmNo) === onceki)) secim.value = onceki;
  }

  function salonDolulukCiz() {
    const filmNo = Number($('#salon-film').value);
    const kap = $('#salon-doluluk');
    if (!filmNo) {
      kap.innerHTML = '<div class="bos-durum">Doluluk bilgisi için film seçin.</div>';
      return;
    }

    const seanslar = state.salonSeanslar.filter((s) => Number(s.FilmNo) === filmNo);
    if (!seanslar.length) {
      kap.innerHTML = '<div class="bos-durum">Bu film için yaklaşan seans bulunmuyor.</div>';
      return;
    }

    kap.innerHTML = seanslar.map((s) => {
      const kapasite = Number(s.Kapasite) || 0;
      const dolu = Number(s.SatilanKoltuk) || 0;
      const bos = Number(s.BosKoltuk) || 0;
      const yuzde = kapasite > 0 ? Math.min(100, (dolu / kapasite) * 100) : 0;
      return `<article class="salon-seans">
        <div class="salon-seans-baslik">
          <div><b>${esc(s.SalonAdi)}</b><span>Seans ${s.SeansNo} · ${esc(tarihSaat(s.BaslangicZamani))}</span></div>
          <strong>%${yuzde.toLocaleString('tr-TR', { maximumFractionDigits: 1 })}</strong>
        </div>
        <div class="salon-doluluk-iz" role="img" aria-label="%${yuzde.toLocaleString('tr-TR', { maximumFractionDigits: 1 })} dolu">
          <span style="width:${yuzde.toFixed(1)}%"></span>
        </div>
        <div class="salon-seans-sayilar"><span>${sayi(dolu)} dolu</span><span>${sayi(bos)} boş</span><span>${sayi(kapasite)} koltuk</span></div>
      </article>`;
    }).join('');
  }

  // ==========================================================================
  // AYARLAR MODALI
  // ==========================================================================
  function ayarlariAc() {
    const a = (state.durum && state.durum.ayarlar) || {};
    $('#ay-server').value = a.server || '(localdb)\\MSSQLLocalDB';
    $('#ay-database').value = a.database || 'SinemaDB';
    $('#ay-driver').value = a.driver || 'ODBC Driver 17 for SQL Server';
    const sqlAuth = a.trustedConnection === false;
    document.querySelector('input[name="ay-auth"][value="' + (sqlAuth ? 'sql' : 'windows') + '"]').checked = true;
    $('#ay-user').value = a.user || '';
    $('#ay-password').value = '';
    $('#ay-encrypt').checked = !!a.encrypt;
    $('#ay-sql-alanlari').classList.toggle('gizli', !sqlAuth);
    const mesaj = $('#ayarlar-mesaj');
    mesaj.classList.add('gizli');
    mesaj.textContent = '';
    $('#ayarlar-kaydet').disabled = false;
    $('#ayarlar-kaydet').textContent = 'Kaydet ve Bağlan';
    $('#ayarlar-modal').classList.remove('gizli');
    setTimeout(() => $('#ay-server').focus(), 30);
  }

  function ayarlariKapat() {
    $('#ayarlar-modal').classList.add('gizli');
  }

  function ayarlarMesaj(metin, tur) {
    const kutu = $('#ayarlar-mesaj');
    kutu.textContent = metin;
    kutu.className = 'form-mesaj ' + (tur || 'hata');
    kutu.classList.remove('gizli');
  }

  async function ayarlariKaydet(olay) {
    olay.preventDefault();
    const sqlAuth = document.querySelector('input[name="ay-auth"]:checked').value === 'sql';
    const govde = {
      server: $('#ay-server').value.trim(),
      database: $('#ay-database').value.trim() || 'SinemaDB',
      driver: $('#ay-driver').value,
      trustedConnection: !sqlAuth,
      user: sqlAuth ? $('#ay-user').value.trim() : '',
      password: sqlAuth ? $('#ay-password').value : '',
      encrypt: $('#ay-encrypt').checked
    };
    const dugme = $('#ayarlar-kaydet');
    dugme.disabled = true;
    dugme.textContent = 'Bağlanıyor…';
    try {
      const durum = await post('/api/ayarlar', govde);
      state.durum = durum;
      durumArayuzu();
      if (durum.veritabaniHazir) {
        ayarlariKapat();
        toast('Bağlantı kuruldu.', 'basarili');
        await verileriYukle();
        sayfayaGec(state.sayfa);
      } else if (durum.sunucuErisilebilir) {
        ayarlariKapat();
        toast('Sunucuya bağlanıldı; veritabanı kurulumu gerekiyor.', 'bilgi');
        await durumuYenile();
      } else {
        ayarlarMesaj(durum.hata || durum.mesaj || 'Bağlantı kurulamadı.', 'hata');
      }
    } catch (hata) {
      ayarlarMesaj(hata.message, 'hata');
    } finally {
      dugme.disabled = false;
      dugme.textContent = 'Kaydet ve Bağlan';
    }
  }

  async function kurulumCalistir() {
    if (!window.confirm('SinemaDB veritabanı oluşturulup örnek verilerle doldurulacak. Devam edilsin mi?')) return;
    const dugme = $('#uyari-kurulum');
    dugme.disabled = true;
    dugme.textContent = 'Kuruluyor…';
    try {
      const durum = await post('/api/kurulum', {});
      state.durum = durum;
      durumArayuzu();
      toast('Veritabanı kuruldu ve örnek veriler yüklendi.', 'basarili');
      await verileriYukle();
      sayfayaGec(state.sayfa);
    } catch (hata) {
      toast(hata.message, 'hata');
    } finally {
      dugme.disabled = false;
      dugme.textContent = 'Veritabanını Kur';
    }
  }

  // ==========================================================================
  // OLAY BAĞLAMALARI
  // ==========================================================================
  function olaylariBagla() {
    $$('.sekme').forEach((b) => b.addEventListener('click', () => sayfayaGec(b.dataset.sayfa)));

    // Filmler
    $('#film-arama').addEventListener('input', filmleriCiz);
    $('#tur-filtresi').addEventListener('change', filmleriCiz);

    // Seanslar
    $('#seans-film').addEventListener('change', seanslariCiz);
    $('#seans-tarih').addEventListener('change', seanslariCiz);
    $('#seans-yenile').addEventListener('click', seanslariYukle);
    $('#seans-liste').addEventListener('click', (e) => {
      const dugme = e.target.closest('[data-seans-sec]');
      if (dugme) satisaGit(Number(dugme.dataset.seansSec));
    });

    // Satış
    $('#satis-seans').addEventListener('change', (e) => {
      const no = Number(e.target.value);
      if (!no) return;
      state.seciliKoltuklar.clear();
      $('#satis-sonuc').classList.add('gizli');
      seansHaritasiYukle(no);
    });
    $('#koltuk-haritasi').addEventListener('click', (e) => {
      const dugme = e.target.closest('button.koltuk');
      if (dugme) koltukTikla(dugme);
    });
    $('#secili-koltuklar').addEventListener('click', (e) => {
      const dugme = e.target.closest('[data-kaldir]');
      if (!dugme) return;
      const no = Number(dugme.dataset.kaldir);
      state.seciliKoltuklar.delete(no);
      const koltukDugme = document.querySelector('#koltuk-haritasi button[data-koltuk="' + no + '"]');
      if (koltukDugme) koltukDugme.classList.remove('secili');
      seciliGuncelle();
    });
    $('#secili-koltuklar').addEventListener('change', (e) => {
      const secim = e.target.closest('select[data-koltuk-tarife]');
      if (!secim) return;
      const no = Number(secim.dataset.koltukTarife);
      const koltuk = state.seciliKoltuklar.get(no);
      if (!koltuk) return;
      koltuk.TarifeNo = Number(secim.value);
      const tarife = tarifeBul(koltuk.TarifeNo);
      const satir = secim.closest('.koltuk-secim');
      const fiyat = satir && satir.querySelector('.koltuk-fiyat');
      if (fiyat) fiyat.textContent = para(tarife ? tarife.Fiyat : 0);
      toplamGuncelle();
    });
    let aramaZaman = null;
    $('#musteri-arama').addEventListener('input', (e) => {
      clearTimeout(aramaZaman);
      const q = e.target.value.trim();
      aramaZaman = setTimeout(() => musterileriAra(q), 250);
    });
    $('#musteri-liste').addEventListener('click', (e) => {
      const dugme = e.target.closest('[data-musteri]');
      if (dugme) musteriSec(Number(dugme.dataset.musteri));
    });
    $('#yeni-musteri-ac').addEventListener('click', () => {
      $('#yeni-musteri-form').classList.remove('gizli');
      $('#ym-ad').focus();
    });
    $('#yeni-musteri-kapat').addEventListener('click', () => {
      $('#yeni-musteri-form').classList.add('gizli');
      $('#yeni-musteri-form').reset();
    });
    $('#yeni-musteri-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const govde = {
        ad: $('#ym-ad').value.trim(),
        soyad: $('#ym-soyad').value.trim(),
        eposta: $('#ym-eposta').value.trim(),
        telefon: $('#ym-telefon').value.trim()
      };
      try {
        const cevap = await post('/api/musteriler', govde);
        state.seciliMusteri = {
          MusteriNo: cevap.musteriNo,
          Ad: cevap.ad,
          Soyad: cevap.soyad,
          Eposta: cevap.eposta,
          Telefon: cevap.telefon
        };
        toast('Müşteri kaydedildi.', 'basarili');
        $('#yeni-musteri-form').reset();
        $('#yeni-musteri-form').classList.add('gizli');
        $('#musteri-arama').value = '';
        await musterileriAra('');
        seciliMusteriCiz();
        seciliGuncelle();
      } catch (hata) {
        toast(hata.message, 'hata');
      }
    });
    $('#satis-yap').addEventListener('click', satisYap);
    $('#salon-film').addEventListener('change', salonDolulukCiz);

    // Biletler
    let biletZaman = null;
    $('#bilet-arama').addEventListener('input', () => {
      clearTimeout(biletZaman);
      biletZaman = setTimeout(biletleriYukle, 250);
    });
    $('#bilet-yenile').addEventListener('click', biletleriYukle);
    $('#bilet-tablo tbody').addEventListener('click', (e) => {
      const dugme = e.target.closest('[data-iptal]');
      if (dugme) biletIptal(Number(dugme.dataset.iptal));
    });

    // Raporlar
    $('#rapor-yenile').addEventListener('click', raporlariYukle);

    // Ayarlar
    $('#ayarlar-ac').addEventListener('click', ayarlariAc);
    $('#uyari-ayarlar').addEventListener('click', ayarlariAc);
    $('#durum-noktasi').addEventListener('click', ayarlariAc);
    $('#ayarlar-kapat').addEventListener('click', ayarlariKapat);
    $('#ayarlar-iptal').addEventListener('click', ayarlariKapat);
    $('#ayarlar-modal').addEventListener('click', (e) => {
      if (e.target === $('#ayarlar-modal')) ayarlariKapat();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') ayarlariKapat();
    });
    $$('input[name="ay-auth"]').forEach((r) => r.addEventListener('change', () => {
      const sqlAuth = document.querySelector('input[name="ay-auth"]:checked').value === 'sql';
      $('#ay-sql-alanlari').classList.toggle('gizli', !sqlAuth);
    }));
    $('#ayarlar-form').addEventListener('submit', ayarlariKaydet);
    $('#uyari-kurulum').addEventListener('click', kurulumCalistir);
  }

  document.addEventListener('DOMContentLoaded', () => {
    olaylariBagla();
    durumuYenile();
  });
})();
