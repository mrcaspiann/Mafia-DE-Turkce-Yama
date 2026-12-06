# Mafia: Definitive Edition – Türkçe Yama

Mafia: Definitive Edition (Steam, PC) için gayriresmî Türkçe yama. Yama oyunun **İngilizce** dilinin yerine geçer.

**Neler Türkçe:**
- Menüler, ayarlar ve başlangıç ekranı
- Görevler ve hedefler, HUD ve ipuçları
- Ara sahne ve oyun içi altyazılar (tüm diyaloglar)
- Toplanabilirler ve kartların açıklamaları, yükleme ekranı yazıları

Yazı tiplerine Türkçe harfler (ı İ ş Ş ğ Ğ) eklenmiştir.

İstatistik: ~17 900 benzersiz metin, oyundaki 27 635 satırın 26 930'u.

## Kurulum (oyuncular için)

1. [Releases](../../releases) sayfasından `Mafia-DE-Turkce-Yama-vX.Y.zip` dosyasını indirin.
2. Zip'i herhangi bir klasöre çıkarın.
3. `Kur.bat` dosyasını çalıştırın.
   - Oyun klasörünü Steam kütüphanelerinden kendisi bulur.
   - Bulamazsa zip'in içeriğini oyun klasörüne (`mafiadefinitiveedition.exe` yanına) kopyalayıp oradan çalıştırın.
4. Oyunda dil **English** olarak kalmalıdır.

Kurulum orijinal dosyaları `<oyun>\_tr_yama_yedek` klasörüne yedekler.

**Kaldırma:** `Kaldir.bat` çalıştırın. Alternatif olarak Steam'de şu yolu izleyin: Mafia: Definitive Edition › Özellikler › Yüklü Dosyalar › **Oyun dosyalarının bütünlüğünü doğrula**.

**Oyun güncellenirse:** Steam yamalı dosyaların üzerine yazabilir ve oyun İngilizceye döner. Bu durumda `Kur.bat` dosyasını tekrar çalıştırın. Güncelleme dosyaların içeriğini değiştirdiyse kurulum oyunu bozmamak için durur ve uyarı verir. O zaman yamanın yeni sürümünü bekleyin.

> Yama yalnızca dil ve yazı tipi dosyalarını değiştirir. Kayıt dosyalarına (save) dokunmaz.

## Değişen dosyalar

| Dosya | İçerik |
|---|---|
| `sds_retail\string_tables\stringtable_en.sds` | Tüm metinler |
| `sds_retail\gui\fonts_en_pc_gui.sds` | Ana yazı tipleri |
| `sds_retail\gui\shared_gui.sds` | Menü arayüzü yazı tipleri |
| `sds_retail\gui\ingame_gui.sds` | Oyun içi HUD yazı tipleri |

## Yamayı kaynaktan derlemek (geliştiriciler için)

Bu repo oyun dosyası içermez. Yama, oyuncunun kendi orijinal dosyalarından derlenir.

Gerekenler:
- Windows
- Python 3.10+
- Pillow (yalnızca önizleme için, isteğe bağlı)

```
python tools\build.py "C:\...\steamapps\common\Mafia Definitive Edition" dist
```

- Oodle sıkıştırma kütüphanesi (`oo2core_8_win64.dll`) oyun klasöründen kullanılır.
- Orijinal dosyalar başka bir klasördeyse `--orig <klasör>` ekleyin.
- Çıktı `dist\sds_retail\...` altına yazılır. Sürüm `v1.0` için çıktının SHA-256 değerleri yayımlanan dosyalarla birebir aynıdır.

### Klasörler
- `ceviri/bNNN.json`: çeviriler. Anahtar, orijinal tablodaki benzersiz metinlerin sıra numarasıdır (`tools/batches.py split`).
- `STYLE.md`: çeviri üslup rehberi ve terimler.
- `tools/mafia_stbl.py`: SDS v20 string table okuma ve yazma (export/import CSV).
- `tools/font_patch.py`, `tools/gfx_fonts.py`: Scaleform GFX içindeki DefineFont3 yazı tiplerine glif ekleme.
- `tools/batches.py`: çeviri partileri (split/merge) ve yer tutucu kontrolü.
- `kurulum/`: `Kur.bat` / `Kaldir.bat`.

### Teknik notlar
- **SDS v20 başlığı:**
  - `0x14`: blok tablosunun (UEzl) ofseti.
  - `0x1C`: slotRam.
  - `0x44`: `0x10..0x44` baytlarının FNV-1 32 özeti. Uymazsa oyun sessizce açılmaz.
- **Bloklar:** 0x10000 bayt, Oodle Kraken ile sıkıştırılır.
- **Blok başlığı (128 bayt):**
  - `+0` ve `+12`: açılmış boyut.
  - `+16`: sıkıştırılmış boyut.
  - Son blokta `+12` gerçek boyut olmalıdır. Aksi halde `ingame_gui` yüklenmez ve HUD bozulur.
- **Türkçe i sorunu:** Oyun metinleri `toUpperCase()` ile büyütür, bu da i → I yapar. Bu yüzden:
  - Çevirilerdeki `i` harfi Kiril `і` (U+0456) ile yazılır.
  - Yazı tiplerinde `і` → i, `І` (U+0406) → İ olarak çizilir.
  - Böylece büyük harfli metinlerde "İ" doğru görünür.
- **Yer tutucular olduğu gibi kalmalıdır:** `#E_CTRL_…#`, `%s`, `%d`, `<b>`, `[RET]`.

## Katkı
Hata veya çeviri önerisi için Issue açın. Mümkünse ekran görüntüsü ve geçtiği yeri (görev adı) ekleyin.

## Yasal
Gayriresmî hayran çalışmasıdır. Hangar 13 / 2K Games ile bağlantısı yoktur. Mafia ve ilgili markalar sahiplerine aittir. Oyunu yasal olarak satın almış olmanız gerekir.
