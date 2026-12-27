# Mafia: Definitive Edition – Türkçe Yama

Mafia: Definitive Edition için Türkçe yama. Menüler, altyazılar, görevler, HUD ve ipuçları Türkçe. Tek tıkla kurulum ve kaldırma.

**Hazırlayan:** [Mr. Caspian](https://steamcommunity.com/id/MrCaspian/) · **Steam rehberi:** [aç](https://steamcommunity.com/sharedfiles/filedetails/?id=3852054131)

## Yama Hakkında

Lost Heaven'ın sokaklarını artık Türkçe yaşayın! Bu yama oyunun **İngilizce** dilinin yerine geçer ve oyunu baştan sona Türkçe yapar.

### Neler Türkçe?

- Ana menü, ayarlar ve başlangıç ekranı
- Tüm ara sahne ve oyun içi diyalog altyazıları
- Görevler, hedefler, HUD ve ipuçları
- Toplanabilirler, kartlar ve dergi açıklamaları
- Yükleme ekranı yazıları

### Özellikler

- ~17.900 benzersiz metin çevrildi (oyundaki satırların %97'si).
- Yazı tiplerine Türkçe karakterler eklendi: **ı İ ş Ş ğ Ğ**
- Büyük harfli yazılarda "İ" doğru görünür.
- Diyaloglar karakterlerin ağzına uygun çevrildi, gangster jargonu korundu.
- Oyun baştan sona bu yamayla oynanarak test edildi.
- Kayıt dosyalarına (save) dokunmaz, istediğiniz zaman kaldırılabilir.

*Not: Seslendirme İngilizcedir. Jenerik ve lisans metinleri ile orijinalinde de İtalyanca olan repliklere dokunulmadı.*

## İndirme

**[► Türkçe Yamayı İndir (GitHub)](https://github.com/mrcaspiann/Mafia-DE-Turkce-Yama/releases/latest)**

Açılan sayfada **Assets** kısmındaki **Mafia-DE-Turkce-Yama-v1.0.zip** dosyasına tıklayın (yaklaşık 7 MB).

Yama oyunun **Steam** sürümü için hazırlandı.

## Kurulum

1. Oyunu kapatın.
2. İndirdiğiniz zip dosyasını herhangi bir klasöre çıkarın.
3. **Kur.bat** dosyasına çift tıklayın. Oyun klasörü otomatik bulunur.
4. "Türkçe yama kuruldu!" yazısını görünce pencereyi kapatın.
5. Oyunda dil **English** olarak kalmalı (yama İngilizcenin yerine geçer).

**Oyun klasörü bulunamazsa:** Zip'in tüm içeriğini oyun klasörüne kopyalayıp Kur.bat'ı oradan çalıştırın. (Steam > oyuna sağ tık > Yönet > Yerel dosyalara göz at)

*Kurulum orijinal dosyaları oyun klasöründeki "_tr_yama_yedek" klasörüne yedekler.*

## Kaldırma

**Kaldir.bat** dosyasını çalıştırın. Oyun orijinal hâline döner.

**Alternatif:** Steam > oyuna sağ tık > Özellikler > Yüklü Dosyalar > **Oyun dosyalarının bütünlüğünü doğrula**.

## Sık Sorulan Sorular

**Oyun hâlâ İngilizce.**  
Ayarlar > Dil kısmında dilin English olduğunu kontrol edin.

**Oyun güncellendi, Türkçe gitti.**  
Kur.bat'ı tekrar çalıştırın.

**Sürüm uyuşmuyor uyarısı alıyorum.**  
Hiçbir dosya değiştirilmemiştir. Steam'den oyun dosyalarının bütünlüğünü doğrulayıp Kur.bat'ı tekrar çalıştırın. Uyarı sürerse oyun güncellenmiştir, lütfen yorumlarda bildirin.

**Kur.bat hata veriyor.**  
Sağ tıklayıp "Yönetici olarak çalıştır" deneyin.

**Antivirüs uyarı veriyor.**  
Kur.bat kısa bir PowerShell betiğini çalıştırır, Not Defteri ile okuyabilirsiniz.

**Kayıtlarım silinir mi?**  
Hayır. Yama kayıt dosyalarına dokunmaz.

**Oyunun tamamı test edildi mi?**  
Evet, oyun baştan sona bu yamayla oynandı.

**Çeviri hatası buldum.**  
Steam rehberinin yorumlarına veya GitHub'da [Issues](https://github.com/mrcaspiann/Mafia-DE-Turkce-Yama/issues) bölümüne yazın. Ekran görüntüsü ve oyunun neresinde olduğunu eklerseniz çok yardımcı olur.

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

## Teşekkürler

Yamayı beğendiyseniz Steam rehberine **puan vermeyi** ve **favorilere eklemeyi** unutmayın.

**Diğer Türkçe yamalarım:**

- [Blacksad: Under the Skin](https://steamcommunity.com/sharedfiles/filedetails/?id=3847568894)
- [SteamWorld Quest](https://steamcommunity.com/sharedfiles/filedetails/?id=3862697489)
- [Red Dead Redemption 2](https://steamcommunity.com/sharedfiles/filedetails/?id=3862503227)
- [The Thaumaturge](https://steamcommunity.com/sharedfiles/filedetails/?id=3863766376)
- [Thronebreaker: The Witcher Tales](https://steamcommunity.com/sharedfiles/filedetails/?id=3864418139)

*Bu yama gayriresmî ve ücretsiz bir hayran çalışmasıdır. Hangar 13 / 2K Games ile bağlantısı yoktur. Bütün haklar sahiplerine aittir. Oyunun yasal bir kopyası gerekir.*
