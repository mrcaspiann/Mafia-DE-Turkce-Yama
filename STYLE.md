# Mafia: Definitive Edition – Türkçe çeviri üslup rehberi

Oyun: 1930'lar, kurgusal Amerikan şehri Lost Heaven. Taksi şoförü Tommy Angelo, Salieri ailesine katılır.
Rakip aile: Morello. Diyaloglar sokak ağzı, gangster jargonu, kaba ve canlı.

## Genel
- Hedef dil **Türkiye Türkçesi**. Doğal, akıcı; kelime kelime çeviri değil.
- **Arayüz/menü/ipucu** metinleri: resmî, "siz" kipi, kısa ("Kaydet", "Ayarlar", "Devam etmek için … basın").
- **Diyaloglar**: karakterin ağzına uygun, samimi "sen". Mafyöz konuşmalar sert, argo serbest. Küfürler yumuşatılmaz ("Siktir!", "Kahretsin", "Orospu çocuğu").
- Patron/Don'a hitap: "Don Salieri", "efendim", "patron".
- Büyük harfli İngilizce metin → büyük harfli Türkçe (İ, I, Ş, Ğ, Ü, Ö, Ç doğru kullanılsın: "İ" noktalı, "I" noktasız).
- Uzunluk: arayüz metinlerinde orijinale yakın uzunluk; gereksiz uzatma yok.
- Noktalama: orijinaldeki üç nokta (… veya ...), tırnak, ünlem korunur.

## Çevrilmeyenler
- Karakter adları: Tommy/Tom, Paulie, Sam, Salieri, Frank, Morello, Sergio, Ralph, Lucas Bertone, Luigi, Vincenzo, Sarah, Norman, Carlo, Pepé vb.
- Yer adları ve semtler: Lost Heaven, Little Italy, Hoboken, Works Quarter, Chinatown, Downtown, Oakwood, Central Island, New Ark, Hillwood, Salieri's Bar (Salieri'nin Barı olarak da yazılabilir).
- Araç, silah ve marka adları (Thompson 1928, Colt 1911, Bolt Ace, Lassiter, Smith…), dergi/kitap adları.
- Kısaltmalar: FPS, HDR, SSAO, V-Sync, km/h → "km/sa", mph → "mil/sa".
- Saçma test metinleri ("WIP", "this is sample text", "TEXT/", "Debug") olduğu gibi kalır.

## Sözlük (tutarlı kullan)
| İngilizce | Türkçe |
|---|---|
| Story / Chapter | Hikâye / Bölüm |
| Free Ride | Serbest Sürüş |
| Mission / Objective | Görev / Hedef |
| Checkpoint | Kontrol noktası |
| Save / Load | Kaydet / Yükle |
| Options / Settings | Seçenekler / Ayarlar |
| Difficulty (Easy/Normal/Hard/Classic) | Zorluk (Kolay/Normal/Zor/Klasik) |
| Collectibles | Koleksiyon öğeleri |
| Pulp Magazine / Cigarette Card | Pulp Dergisi / Sigara Kartı |
| Police / Cops / Cop | Polis / Polisler / aynasız (argo) |
| Wanted level / Heat | Aranma seviyesi |
| Mob / Family / Don / Consigliere | Mafya / Aile / Don / Consigliere |
| Gun / Ammo / Reload | Silah / Mermi / Şarjör değiştir |
| Melee | Yakın dövüş |
| Cover | Siper |
| Lockpick | Kilit aç |
| Hint / Tutorial | İpucu / Eğitim |
| Additional Content | Ek İçerik |
| Speed limiter | Hız sınırlayıcı |
| Car / Vehicle | Araba / Araç |
| Controller / Mouse / Keyboard | Kumanda / Fare / Klavye |

## Yer tutucular — ASLA değiştirme, silme, çevirme
- `#E_CTRL_…#` (tuş simgeleri), `%s`, `%S`, `%d`, `%02d`, `%0x`, `{…}`, `<b>`, `</b>`, `<h1>`, `<h2>`, `[RET]`, `[QUESTION_ACTION]`, `[QUESTION_SELECT]`, `[HIT_1]`.
- Satır sonları (\n) aynı sayıda kalsın.
- Cümle içinde yerleri Türkçe söz dizimine göre değişebilir ama sayıları aynı kalmalı.

## Ses efekti köşeli parantezleri
- `[grunt]` → `[homurdanır]`, `[laughs]` → `[güler]`, `[sigh]` → `[iç çeker]`, `[scream]` → `[çığlık atar]`, `[coughs]` → `[öksürür]`.
- Ünlemler: Ugh/Agh → "Ah", Huh? → "Ha?", Yeah → "Evet", Hey → "Hey", Damn → "Kahretsin", Jesus → "Tanrım".
