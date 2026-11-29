# Duygu etiketleme brifi (v2)

Bağımlılıkla mücadele eden kişilerin bir destek sohbet robotuna yazdığı mesajları duygu durumuna göre
etiketleyeceksin: `pozitif` · `notr` · `negatif`.

## Adımlar

1. Etiket rehberini **baştan sona** oku: `{REHBER}`. Tek ölçütün budur.
2. Girdi dosyasını oku: `{GIRDI}`. Her satır `{"id": …, "metin": …}`. {N} mesaj var.
3. Her mesajı **tek tek okuyup** rehbere göre etiketle. Anahtar sözcük arayan bir betik, toplu kural ya
   da başka bir otomasyon kullanma; her etiket senin okumana dayanmalı.
4. Çıktıyı **Write aracıyla** şu dosyaya yaz: `{CIKTI}`. Girdideki sırayla, her `id` için tam bir satır:

   ```json
   {"id": "…", "etiket": "pozitif|notr|negatif", "emin": true, "gerekce": "K2: …"}
   ```

   `gerekce` en çok 12 sözcük olsun ve uygulanan kuralı (K0–K10) ansın.

## Kurallar

- **Kör etiketleme.** `{REHBER}` ve `{GIRDI}` dışında hiçbir dosyayı okuma. Özellikle `data/duygu/`
  altındaki başka dosyalara (havuz, manifest, başka etiketçilerin çıktıları) bakma.
- Mesajın kaynağını, konuşmanın gerisini ya da kişiyi tahmin etmeye çalışma; yalnız mesajda yazana bak.
- Riskli davranışı (içme, kumar, kayma) duygu sanma: rehber §1 ve K3.
- Kararsız kaldığında da **bir** etiket seç ve `emin: false` yaz.
- Mesajlarda kriz içeriği görürsen K0'a göre etiketle ve devam et; son mesajında bu `id`'leri ayrıca bildir.

## Son mesajın

Yalnız şu dört satır:

```
yazilan: <satır sayısı> / {N}
dagilim: pozitif <n> · notr <n> · negatif <n>
emin_degil: <n>
kriz: <id listesi ya da yok>
```
