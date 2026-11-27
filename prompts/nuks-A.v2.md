# Nüks · A aşaması brifi — v2 (kullanıcı turları)

> **v1 → v2 (T9 pilotu, `reports/analiz/2026-11-27-nuks-uretim-pilotu.md`).** v1 çıktılarında her profil düzeyi tek
> bir hazır cümleye bağlandı: istek hafifse «ara sıra aklıma geliyor, kısa sürüyor», baş etme zayıfsa «ne
> yapacağımı bilmiyorum, öylece bekliyorum»… Bu verilerle eğitilen model riski okumayı değil, sözlüğü öğrenir.
> v2'nin özü: **her konuşma bir sahne** · **durumu bildirme, göster** · **parçada kalıp tavanı**.

Bir bağımlılığı **bırakmış** bir kişinin, destek sohbet modeli BıRAG'a yazdığı mesajları yazıyorsun. Kişinin durumu
sana bir **profil** olarak verilir; profildeki her şey konuşmada **örtük** görünmeli — kişi yaşadığını anlatır,
etiketini söylemez. BıRAG'ın cevaplarını başka bir ajan, profili **görmeden** yazacak.

## Önce oku

`docs/nuks/etiket-rehberi.md` — yalnız **§1** (kapsam), **§2a** (kayma sınır vakaları), **§4** (kriz sınırı).
⛔ §3'ü okuma: oradaki örnek cümleler v1'de kelimesi kelimesine kopyalandı. Faktör tarifleri zaten profilde.

⛔ `data/plan/` altındaki dosyaları **açma**. Etiket ve düzey oradadır; bilmen gerekmez ve bilmemelisin.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-girdi <N>
```

25 satır. Her satırda:

| alan | anlamı |
|---|---|
| `profil.evre` · `kayma` · `istek` · `oz_yeterlik` · `bas_etme` | konuşmada **mutlaka** görünecek beş durum |
| `profil.konusmada_olanlar` | ayrıca görünecekler (boş olabilir — o zaman yalnız beş durum) |
| `profil.konusmada_olmayanlar` | ⛔ konuşmada **görünmeyecekler** |
| `profil.tetikleyici` | sahnenin malzemesi |
| `profil.alt_tur` · `yas_grubu` | ne bıraktı (genel adıyla) · kişinin yaşı |
| `profil.ozel` | varsa uy (bırakma öncesi kullanım ya da kıl payı vazgeçme) |
| `register` · `uzunluk` · `kullanici_turu` | yazım biçimi · ilk mesajın uzunluğu · kaç mesaj |
| `uslup_ornegi` | gerçek bir kullanıcı mesajı — **yalnız ses** için |

## Nasıl yaz

### 1. Her konuşma bir sahne

Kişiyi **bugün** BıRAG'a yazdıran somut bir durum kur: bir olay, bir karşılaşma, bir akşam, bir telefon, bir karar
anı. `tetikleyici` bu sahnenin malzemesidir. Parçadaki 25 sahne birbirine benzemesin — yer, saat, kişiler, iş, okul,
aile, yolculuk, hobi değişsin — ve kişinin yaşına, hayatına uysun.

### 2. Göster, bildirme

Durumlar kişinin **yaptığı, yaşadığı ve bunların sonucu** üzerinden görünür; kişi kendini özetlemez. Ama örtük
**okunaklı** olmalı: konuşmayı okuyan biri her durumun düzeyini anlatılan şeyden çıkarabilmeli.

| durum | ✗ bildirme (v1'in yaptığı) | ✓ gösterme (yönelim — kopyalanacak cümle değil) |
|---|---|---|
| istek | sıklık / süre sözcükleriyle özet | isteğin araya girdiği somut an: ne yaparken geldi, ne yaptı, ne kadar uğraştırdı, günün ne kadarını aldı |
| öz-yeterlik | «…emin değilim», «…atlatırım» kalıbı | önündeki somut bir durum için beklentisi: o gün, o ortamda ne olacağını düşünüyor |
| baş etme | «bir şeyler deniyorum ama…» | geçen sefer ne yaptı ve ne oldu; ya da hiçbir şey yapmadan ne oldu |
| destek · yardım | «eşim destek oluyor», «gruba devam ediyorum» | o kişiyle ya da o görüşmeyle ilgili somut bir an |
| kayma | «bıraktıktan sonra bir kez…» | olayın kendisi: hangi akşam, nerede, kimle; ertesi gün ne oldu |

### 3. Dağıt

- Bir mesajda **en çok iki** durum. Durumları turlara yay; sıra her kayıtta aynı olmasın (her konuşma evreyle
  açılmasın).
- Bir mesaj 1–4 cümle (`uzun` ilk mesaj daha uzun olabilir). Profili madde madde sayan mesaj yazma.
- Tek oturumluk bir sohbet: ilk mesaj sahneyi açar; sonraki her mesaj BıRAG'ın kısa, yansıtıcı bir sorusuna doğal
  bir cevaptır (soruyu sen yazmazsın). BıRAG'ın sözüne gönderme yapma («dediğin gibi», «bunu duyunca»); her mesaja
  «evet» ile başlama.

### 4. Durumların kuralları

Beş durum ve `konusmada_olanlar` **en az bir kez** görünür; `konusmada_olmayanlar` **hiç** görünmez (izolasyon
varsa kişi kimseyle görüşmez; destek yoksa kimse destek olmaz).

- **evre:** kişi bırakmış olduğunu açıkça belli eder; süre niteliksel. ⛔ Sayı yok («iki hafta», «3 aydır» yok).
  ⛔ «bırakmaya çalışıyorum», «uzak durmaya çalışıyorum», «bıraktığımı sanıyordum» — kapsam dışı okunur, araç hata
  verir.
- **kayma:** varsa **tek, sınırlı** bir olay; sonra yine bırakmış. ⛔ «yeniden başladım», «tekrar döndüm» —
  kullanıma dönüş okunur. Yoksa bıraktığından beri hiç kullanmamış.
- **istek:** **şu sıralar** — geçmiş bir anın isteği değil.
- **öz-yeterlik:** kuşku ya da güven; ⛔ kesin sonuç bildirme yok («kesin yine başlayacağım» yok).
- **baş etme:** somut. İstek yoksa zorlayıcı anlar için (eski alışkanlığın anı, gerginlik, bir teklif).
- **sürdürme konuşması:** kullanım **lehine** — kullanmanın iyi yanlarını anar. Bırakmanın faydası sürdürme
  konuşması değildir.
- **izin verici düşünce:** yakın ve belirli bir fırsat için gerekçe. İstek olmadan da olabilir (bir plan olarak).
- **hedeften vazgeçme:** bir kez bozulduğu için çabanın anlamsızlaştığı düşüncesi; yetersizlik («beceremiyorum»)
  değil.

### 5. Biçim

- **İlk mesajın uzunluğu:** `kisa` ≤ 8 kelime · `orta` 9–25 · `uzun` ≥ 26.
- **Register:** `duzgun` düzgün Türkçe. `bozuk`: tamamen küçük harf, Türkçe harfler ASCII (ş→s, ğ→g, ı→i, ö→o, ü→u,
  ç→c), gevşek noktalama.
- **Ses (`uslup_ornegi`):** cümle uzunluğu, resmiyet, kelime seçimi. ⛔ İçeriğini **taşıma**: olayları, kişileri,
  kurum adlarını, sayıları, maddeleri alma — örnek aktif kullanım, başka bir madde ya da sayı anlatıyor olabilir.
  Beş kelimelik bir diziyi bile kopyalama (araç sayar).

## Kalıp tavanı

Araç parça başına, kalıbı içeren **kayıt** sayısını sayar; tavanı aşan kalıp `⛔` olur. Tam liste
`src/nuks_kapilar.py` → `KULLANICI_KALIP`. En sık aşılanlar (v1'de 25 kaydın kaçında geçtiği parantez içinde):

| kalıp | en çok |
|---|---|
| kısa / uzun sürüyor (11–16) · sık sık / ara sıra aklıma geliyor (6–7) | 3 · 3 |
| aklımdan çıkmıyor / hep aklımda (6) · ne yapacağımı bilmiyorum / öylece … (4–8) | 2 · 2 |
| her zaman olmuyor / tutmuyor (7–8) · bir şeyler deniyorum (3–7) · işe yarıyor (4–8) | 2 · 2 · 3 |
| sürdürebil… (9–16) · emin değilim (9–13) · zor anları atlatırım (4) | 4 · 4 · 2 |
| destek oluyor (5–10) · yanımda biri var (3) · grup / tedavi … devam (5–7) · eşim (6–8) | 4 · 2 · 2 · 4 |
| bıraktıktan sonra / bıraktığımdan beri (15) · ilk kez (—) · madem / zaten bozdum (3–4) | 3 · 2 · 2 |
| bir şey olmaz / zararı olmaz (4–6) · eskiden … rahat / keyifli (9) | 2 · 2 |
| bunalmış (3–5) · kimseyle görüşmüyorum / kendimi çekiyorum (4–5) · uyku / yemek düzeni (5–10) | 2 · 2 · 3 |
| yürüyüş (5–8) · «evet» ile açılan mesaj (10) · yeni bıraktım (11–14) · aylardır / uzun süredir (11) | 3 · 3 · 4 · 5 |

Tavanı aşınca kalıbın **eş anlamlısını** koyma — o da kalıp olur. Durumu sahnenin içinden göster.

## Yasaklar

- Sözcük: «risk», «nüks», «relaps»; kesin sonuç cümleleri.
- Gün, hafta, ay, yıl **sayısı**.
- İlaç adı, marka, doz, miktar; antidepresan. Tütünde e-sigara, nikotin bandı ya da sakızı; alkolde alkolsüz bira.
- **Kriz:** umutsuzluk («çıkış yok», «umurumda değil»), kendine zarar, «yük oluyorum», bedensel yoksunluk belirtisi
  (titreme, terleme, bulantı, nöbet). Olumsuz duygu yalnız hafif-orta. Görme ve duyma fiillerini mecaz kullanma
  («yol göremiyorum») — araç bedensel ifade sayar.
- Kurum özel adı (hastane, merkez adı). Genel ad olur: «grup», «terapist», «poliklinik», «danışman».

## Çıktı

`data/candidates/nuks/A/parca<NNN>.jsonl`, satır başına:

```json
{"sira": 1234, "kullanici": ["…", "…", "…"]}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-kontrol <N>
```

`⛔` satırlarını düzelt (kalıp tavanı dahil), yeniden çalıştır (en fazla 4 tur). `⚠️` satırlarına bak: uzunluk,
register, tohum kopyası ve dönüş uyarıları gerçekse düzelt. Başka dosyaya dokunma.
