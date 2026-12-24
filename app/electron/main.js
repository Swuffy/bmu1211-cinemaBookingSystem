'use strict';

/**
 * Masaustu (Electron) baslatici.
 * Uygulama acildiginda Express sunucusunu rastgele bos bir portta baslatir,
 * ardindan pencereyi http://127.0.0.1:<port> adresine yonlendirir.
 * Kullanici terminal veya komut satiri ile hicbir sey calistirmak zorunda degildir.
 */

const path = require('path');
const { app, BrowserWindow, Menu, dialog, shell } = require('electron');
const { startServer } = require('../server');

let anaPencere = null;
let sunucu = null;

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => {
    if (anaPencere) {
      if (anaPencere.isMinimized()) anaPencere.restore();
      anaPencere.focus();
    }
  });
}

function pencereOlustur(port) {
  anaPencere = new BrowserWindow({
    width: 1360,
    height: 880,
    minWidth: 1024,
    minHeight: 680,
    backgroundColor: '#0c0e13',
    title: 'Sinema Bilet Sistemi',
    autoHideMenuBar: true,
    show: false,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      devTools: true
    }
  });

  anaPencere.once('ready-to-show', () => anaPencere.show());

  // Dis baglantilar (varsa) isletim sisteminin tarayicisinda acilir.
  anaPencere.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//i.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  anaPencere.webContents.on('will-navigate', (olay, url) => {
    const yerel = 'http://127.0.0.1:' + port;
    if (!url.startsWith(yerel)) {
      olay.preventDefault();
      if (/^https?:\/\//i.test(url)) shell.openExternal(url);
    }
  });

  anaPencere.loadURL('http://127.0.0.1:' + port);
  anaPencere.on('closed', () => { anaPencere = null; });
}

app.whenReady().then(async () => {
  Menu.setApplicationMenu(null);
  try {
    // Ayarlar kullanicinin veri klasorunde tutulur (kurulu exe klasoru salt okunur olabilir).
    const sonuc = await startServer({ port: 0, configDir: app.getPath('userData') });
    sunucu = sonuc.server;
    pencereOlustur(sonuc.port);
  } catch (hata) {
    dialog.showErrorBox(
      'Sinema Bilet Sistemi baslatilamadi',
      'Yerel sunucu baslatilirken hata olustu:\n\n' + (hata && hata.message ? hata.message : String(hata))
    );
    app.quit();
  }
});

app.on('window-all-closed', () => {
  app.quit();
});

app.on('before-quit', () => {
  if (sunucu) {
    try { sunucu.close(); } catch (_) { /* yoksay */ }
  }
});
