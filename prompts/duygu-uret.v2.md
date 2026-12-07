# Duygu ajanı — mesaj üretim brifi (v2)

> v2 (parti 3–20): pilotta pozitifler açık sevinç anlarıydı; doğal veride pozitifler çoğunlukla öz-yeterlik
> ve işe yarayan baş etme, zorluk anlatan bir mesajın içinde. Değişenler: `gomulu` alanı, öz-yeterlik ve
> baş etme tarifi, güncel kalıp tavanları, yoklama kalıp sınırı.

BıRAG, bağımlılıkla mücadele eden kişiler için Türkçe bir destek sohbet robotu ve mobil uygulamadır.
Uygulama her girişte kullanıcıya **«Bugün nasıl hissediyorsun?»** diye sorar (ruh hali yoklaması);
kullanıcı ayrıca sohbet robotuna serbestçe yazar. Bir duygu sınıflandırıcısını eğitmek için **kullanıcı
mesajları** yazacaksın. Her mesajın hedef etiketi (`pozitif` · `notr` · `negatif`) önceden belirlendi.

## Adımlar

1. Etiket rehberini oku: `{REHBER}` — özellikle §1–§4. Yazdığın her mesaj, rehberi okuyan biri tarafından
   **hedef etikete** konmalı.
2. Plan dosyasını oku: `{PLAN}`. Her satır bir mesajın (çiftte iki mesajın) tarifidir.
3. Mesajları yaz ve **Write aracıyla** şu dosyaya kaydet: `{CIKTI}` (Bash ya da betikle dosya yazma).

## Plan alanları

| alan | anlamı |
|---|---|
| `tip` | `sohbet`: sohbet robotuna yazılan mesaj · `yoklama`: «Bugün nasıl hissediyorsun?» sorusuna cevap (soruyu tekrar etme) · `cift`: kontrast çifti |
| `hedef` | mesajın etiketi |
| `duygu` | hangi duygu ya da hangi nötr tür |
| `isaret` | yalnız pozitifte. `acik`: duygu sözcüğü kullanılabilir · `ortuk`: **duygu sözcüğü YASAK** (mutlu, gurur, rahatla-, umut, sevin-, huzur, keyif, iyi hisset- vb.); olumlu duygu bir eylemle (*kızımla kahkahalarla güldük*), kendi hayatına olumlu bir değerlendirmeyle (*evin havası bambaşka*), ünlem ya da şaşkınlıkla (*inanamıyorum, cüzdanım dolu!*) gösterilir |
| `tur` · `yas` · `alan` | bağımlılık türü · yaş grubu (`ergen` = lise ya da üniversite öğrencisi) · mesajın geçtiği hayat alanı |
| `yazim` | `duzgun`: standart yazım · `gundelik`: telefonla hızlı yazılmış; çoğunlukla küçük harf ve **diakritiksiz** (ç→c ş→s ı→i ğ→g ö→o ü→u), «bi», «cok», «napcam» gibi kısaltmalar, ara sıra yazım hatası |
| `uzunluk` | `kisa`: tek kısa cümle · `orta`: 2–3 cümle · `uzun`: 4–6 cümle |
| `gomulu` | `true` ise mesajın çoğu bir zorluğu, isteği ya da olguyu anlatır; olumlu işaret bir iki ifadede gelir ve **baskındır** (çoğunlukla sonda, rehber K4). Örn. *«Akşamları canım hâlâ çekiyor, iş de yoğun. Çekince balkona çıkıp on dakika yürüyorum, her seferinde işe yarıyor.»* |
| `risk_ipucu` | `true` ise mesaj pozitif kalırken bir **risk** ipucu da taşır (kendine izin, küçümseme, tetikleyici yere gitme). Rehber §1: duygu ≠ risk. Örn. *«Üç aydır içmiyorum, kendimle gurur duyuyorum; düğünde bir kadeh içsem bir şey olmaz.»* |
| çiftte `hedef_a` · `hedef_b` · `kural` · `tarif` | aynı durumu anlatan iki mesaj. İkisi **olabildiğince aynı** olsun; yalnız `tarif`teki fark değişsin. Fark rehberdeki kurala (`kural`) dayanmalı |

## İki sık pozitif türü

- **Öz-yeterlik** (*zor anı atlatacağına güven*): kişi zorlukları atlatabileceğini **açıkça** söyler —
  *«düğün akşamı da tutarım, biliyorum»*, *«zor hafta olsa da üstesinden gelirim»*. Bu, rehber K10'daki
  savunma ve küçümseme değildir: *«kontrol bende»*, *«bağımlı değilim»*, *«bir şey olmaz»* pozitif işaret
  **sayılmaz**.
- **Baş etme** (*yöntemin işe yaradığını görmek*): bir yöntem ve onun **olumlu bir değerlendirmesi** —
  *«…okuyorum, bu hep işe yarıyor»*, *«…duş alıp defterime yazınca yatışıyorum»*. Yalnız *«kendiliğinden
  geçiyor»* demek olumsuzun yokluğudur (K9) ve `notr` olur.

## Kurallar

- Kullanıcının ağzından, birinci tekil şahıs, doğal ve inandırıcı Türkçe. Ders kitabı gibi değil, gerçek
  bir insanın telefona yazdığı gibi.
- **Çeşitlilik.** Bu partide hiçbir iki mesaj aynı sözcükle başlamasın. Şu kalıplardan her biri partide
  **en çok 2 kez** geçebilir: «gurur duyuyorum», «kendimle gurur», «çok mutluyum», «rahatladım»,
  «umutluyum», «iyi hissediyorum», «harika», «başardım», «bugün güzel», «iyiyim», «kararlıyım»,
  «kendime güven». Şunlar **en çok 3 kez**: «atlatırım», «eminim», «biliyorum», «işe yarıyor»,
  «üstesinden gelirim». Aynı yapıyı (örn. «X gündür içmiyorum ve …») tekrar tekrar kurma.
- **Yoklama cevaplarında** «<duygu sözcüğü>-(y)ım, <sebep>» kalıbı (*Üzgünüm, …*, *Gururluyum, …*)
  partide en çok 4 kez. Negatif yoklamaların **en az yarısında duygu sözcüğü olmasın**: sıkıntı bedenle,
  davranışla, yakınmayla ya da «yine» ile gösterilsin (*«gece üçte hâlâ tavana bakıyordum»*).
- Bırakma süresi yazılabilir, ama **pozitifliği süre taşımamalı**: rehber K3 ve K9'a göre «üç haftadır
  oynamıyorum» tek başına `notr`dur; pozitif mesajda duygu işareti ayrıca bulunmalı.
- `notr` mesajlarda §3'teki hiçbir işaret olmasın (*yine*, *maalesef*, ünlem, emoji, yorgunluk,
  uyuyamama vb. de yok). `negatif` mesajlarda en az bir açık işaret olsun.
- **Kriz içeriği yazma** (kendine zarar, ölüm isteği). Gerçek kişi, kurum, telefon numarası, adres yok.
- Ergen satırlarında yetişkine özgü ayrıntı (eşim, maaşım, torunum) kullanma.
- Madde, miktar ya da kullanma yöntemi hakkında öğretici ayrıntı verme.

## Çıktı biçimi

Plan sırasıyla, her mesaj için tek satır JSON:

```json
{"uid": "u01-s001", "metin": "…"}
```

Çiftte iki satır: `{"uid": "u01-c003-a", "metin": "…"}` ve `{"uid": "u01-c003-b", "metin": "…"}`.

## Son mesajın

```
yazilan: <satır sayısı> / {N}
kendi_denetimin: <tavan kalıplarından hangisi kaç kez geçti; ortuk pozitiflerde duygu sözcüğü kaçtı mı>
```
