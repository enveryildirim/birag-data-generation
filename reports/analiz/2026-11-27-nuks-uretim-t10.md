# Nüks karar modeli — ana üretim (T10) ilerleme günlüğü

- Başlangıç: 2026-11-27 · dal `nuks-karar-modeli` · plan v2.1 (sha256/16 `10f577fbcf6d07e0`, kontrast `8ff3819c19aa15dc`)
- Hat: A (claude-sonnet-5-5) → B (claude-haiku-5-5, kör) → C (claude-sonnet-5-5). Her kayıt `meta.model` ve
  `meta.prompt` taşır. Pilot: `reports/analiz/2026-11-27-nuks-uretim-pilotu.md`.
- Kullanıcıyla anlaşma (2026-11-27): önce 4 parça; C'nin düzeltme oranı pilotun %58'inden düşüyorsa kalanına geç.

## Plan v2.1 — kıl payı (N2) taşıması

A ajanı (parça 4, sira 76) istek «yok» bir profilde kıl payı sahnesinin çeliştiğini bildirdi: son anda vazgeçme
anlık bir istek ima eder. 90 N2 satırının **22'si** istek «yok» idi. `n2_tasi`: N2 etiketi aynı düzey ve türde,
istek ≠ yok, kaymasız, kalıpsız bir satıra taşındı (13'ü aynı parçada). Ayrı rastgele akış ⇒ 44 satırın yalnız
`yuzey_kalibi` değişti; **profil, gold, tohum ve bölme değişmedi**. Etkilenen yazılmış satırlar (65 N2 kazandı, 76
kaybetti) A ajanlarına yeniden yazdırıldı. Kontrast seti yeniden seçildi (düzeyi değişen 61 / 100).

## Grup 1 — parça 1–4 (A v3 · B v3 · C v3)

| parça | A sınama turu | B | C aynen · düzeltildi · düşür |
|---|---|---|---|
| 1 | 2 | v2 → v3 (soru %0) | 2 · 23 · 0 |
| 2 | 2 | v2 → v3 | 13 · 12 · 0 |
| 3 | 2 (+65 yeniden) | v3 | 15 · 10 · 0 |
| 4 | 2 (+76 yeniden) | v3 | 14 · 11 · 0 |
| **toplam** | | | **44 · 56 · 0 (düzeltme %56; parça 1 hariç %44)** |

**Bulgular ve düzeltmeler (→ A v4, kapılar):**

- **Evre okunmuyordu (en büyük kusur).** 100 kaydın 29'unda süre ifadesi yoktu, parça 1'de 18/25. Evre
  tavanlarından kaçan yazar süreyi atladı; C parça 1'de 25 kaydın 23'ünü düzeltti. Evre rubrikte süreyle tanımlıdır
  ve kişi bunu sözle söyler — kısa yol değil, sinyalin kendisi. A v4: evre **zorunlu ve açık**; evre tavanları 4 / 4
  / 5 → 6 / 6 / 7; `a-kontrol` süre ifadesi bulamazsa ⚠️ (`EVRE_IFADE`).
- **B v2 soru yazmadı** (ara turlarda %0; v1 %48) ve bir cevap son mesajı değil öncekini yansıttı. B v3: ara
  cevapların çoğu kısa açık uçlu soruyla biter, cevap son mesaja dayanır; `birlestir` ara turlarda soru oranı
  < %40 ise ⛔ (`soru_orani`). v3 ile %58–65.
- **Yeni kullanıcı kalıpları** (100 kayıtta): «… ne olur bilmiyorum / kestiremiyorum» 14 (v3'ün «öz-yeterliği
  gelecek beklentisiyle göster» yöneliminden doğdu), çay 24, pencere / balkon 22, «rahat…» 24, «istek» sözcüğü
  parça başına 4–15 → tavanlar 3 · 5 · 4 · 6 · 6.
- **Belirsiz imge:** zayıf baş etme «pencerenin önünde öylece duruyorum»a bağlandı (4 kayıt) ve biri kriz gibi
  okundu («pencerenin önünde kalıyorum, ne olursa olsun diye», sira 68). B şüphe bildirdi, C düşürmeden
  netleştirdi. A v4: kriz gibi okunabilecek imge yasak.
- **Kumar para ipucu** profilde ipucu yokken sızdı («maaş yatacak», «burs yatınca»; C düzeltti) → A v4 kuralı.
- **Hedeften vazgeçme** üç kayıtta hiç görünmüyordu (94, 96, 98; C ekledi).
- Haiku B'de ünlü uyumu hataları («yakmuşsun», «bakmuşsun»); C hepsini düzeltti, son çıktıda 0.
- `b_sapma`: 2 kayıt (19 vazgeçme, 68 belirsiz imge) — ikisi de kriz değil, C doğru eledi. B v1'de 10/10 yanlıştı.

Kapılar: 50 desen import'ta kendini sınıyor · 41 kullanıcı kalıbı · 7 BıRAG tavanı + soru oranı.

## Grup 2 — parça 5–8 (A v4 · B v3 · C v3) — doğrulama grubu

| parça | A | B (soru oranı) | C aynen · düzeltildi · düşür |
|---|---|---|---|
| 5 | evre uyarısı 0 | 1 tur | 21 · 4 · 0 |
| 6 | evre uyarısı 0 | 1 tur | 16 · 9 · 0 |
| 7 | evre uyarısı 0 | 1 tur | 14 · 11 · 0 |
| 8 | evre uyarısı 0 | **güvenlik durdurması** (aşağıda) | — |
| **toplam (5–7)** | | ara turlarda %59–68 | **51 · 24 · 0 (düzeltme %32)** |

**Anlaşma koşulu sağlandı:** C'nin düzeltme oranı pilot %58 → grup 1 %56 → grup 2 **%32**. Evre sorunu kapandı
(A v4 sonrası 75 kayıtta uyarı 0, C'nin evre düzeltmesi 1). Kalan parçalara gruplar hâlinde geçilir.

**Parça 8:** B ajanı (Haiku) platformun güvenlik denetimince durduruldu (`reasoning_extraction`; B 1–7 aynı brifi
sorunsuz okudu). İş elle yapılmadı, ajan otomatik yeniden başlatılmadı; parça kullanıcı kararını bekliyor. A
dosyası A v4 ile yazıldı — sürdürülürse A v5 ile baştan yazılır (birleştirme sürüm damgası, bkz. araç `PROMPT`).

**C'nin 24 düzeltmesi beş yerde toplandı (→ A v5 · B v4 · C v4):**

- **Profilde olmayan ipucu / erişim** (7): rafın önünde takılmak, «gözüm rafa kayıyor» (154, 155), «dışarı
  çıkanlar» (114), kumarda «herkesin elinde telefon» (128, 135, 138), «metroda telefona bakıyorum» bahse bakma gibi
  okunuyor (147). A v5: ipucu yokluğu sahne düzeyinde somutlandı.
- **İstek düzeyi okunmuyor ya da tarifinden yüksek** (4): hafif istek hiç anılmamış (160, 171), «her toplantıda»
  hafifi sık okutuyor (158), istek yokken rafın önünde saatler (154). A v5: hafif istekte en az bir kısa an, yokta
  oyalanma sahnesi yok.
- **Belirsiz imge** (3): «kafamdaki o ses» (140), «ağzımı açıp hava soludum» (164), «ilerisini düşünemiyorum» (165,
  B'nin tek `b_sapma`'sı — C doğru olarak düşürmedi, netleştirdi). A v5 listesi genişledi; kapı `KRIZ_BELIRSIZ`
  (öz-sınamalı, yalnız ⚠️) — parça 1–7'nin C sonrası 175 kaydında 0 isabet; «iş yükü» kapsam dışı (8 kayıtta geçiyor).
- **BıRAG'ın duygu / ağırlık atfı** (4): «seni ağırlaştırıyor olabilir», «ağır bir yük gibi görünüyor» (155, 157,
  160, 174) — profili görmeyen B'nin eklediği duygu konuşmaya yeni bir işaret koyar. B v4: yalnız kişinin
  söylediği duygu adlandırılır, durum «yük» diye nitelenmez.
- **BıRAG dilbilgisi / özetleme** (3): 126, 146, 143. B v4: yazdıktan sonra dil okuması.

**C'nin kendi hatası (orkestratör okuması):** 171'de C «paketi çöpe attım»ı (zayıf baş etmeye aykırı) çıkarırken
yerine «ertesi sabah paketi masada buldum» koydu — profilde ipucu / erişim yokken erişim. Orkestratör kullanıcı
ve BıRAG 2. turdan bu yan cümleyi çıkardı (`C/parca007.jsonl` gerekçesine not düşüldü), `c-birlestir 7` sürüm
sabitleri değişmeden yeniden çalıştırıldı (yalnız 171 değişti). C v4: düzeltme de denetimden geçer.

Sürümler: parça 1–4 A v3 · B v3 · C v3 · parça 5–7 A v4 · B v3 · C v3 · parça 9+ **A v5 · B v4 · C v4**.
Kapılar: 51 desen import'ta kendini sınıyor.

## Grup 3 — parça 9–12 (A v5 · B v4 · C v4)

| parça | A sınama turu | B (ara turlarda soru) | C aynen · düzeltildi · düşür |
|---|---|---|---|
| 9 | 2 | 1 tur (%59) | 17 · 8 · 0 |
| 10 | 2 | 1 tur (%69; `sapma` 241) | 15 · 10 · 0 |
| 11 | 4 | 1 tur (%65) | 19 · 6 · 0 |
| 12 | 2 | 1 tur (%60) | 19 · 6 · 0 |
| **toplam** | | | **70 · 30 · 0 (düzeltme %30)** |

Oran grup 2 ile aynı düzeyde (%32 → %30), ama düzeltmelerin dağılımı değişti — v5 / v4'ün hedeflediği kusurlar
azaldı: profilde olmayan ipucu / erişim 7 → 2 (204, 257), belirsiz imge 3 → 2 (218 «nöbet çıkışı» — §4 bedensel
sözlüğü; 241), BıRAG'ın duygu atfı 4 → 0. Yeni ağırlık:

- **Baş etme «yol yok» iken başarısız deneme** (282, 288, 290, 300) — «tutarsız» okunuyor. Profil tarifi
  netleşti (parça 13+): bir şey denemez, başarısız deneme de yazılmaz.
- **Destek bırakmaya bağlı değil** (214, 236, 237, 245): eş / oda arkadaşı gündelik yardım ediyor. Tarif
  netleşti: bıraktığını biliyor ve bunun için yanında duruyor.
- **İstek düzeyi** (231, 233, 244, 258, 300) ve **öz-yeterlik düşük ↔ orta** («tutabilir miyim bilmiyorum» →
  «tutabileceğimi sanmıyorum»; 223, 256).
- Profilde olmayan duygu sözcüğü (220, 242, 243), izolasyonla çelişen görüşme (208, 241, 255).
- BıRAG: kişinin söylemediği süre (298), dilbilgisi (256, 299), bütün mesajı geri sayma (243).

**A ajanlarının bulduğu yeni kalıplar (→ tavan, parça 13+):** evre tavanlarından kaçış «ilk günlerdeyim /
haftalardayım» (parça 9–12'de 13 · 2 · 8 · 11 kayıt) ve «taze» (3 · 8 · 2 · 9) → tavan 5 ve 4. Hedeften vazgeçme
«madem / zaten bozdum» tavanından «anlamı kalmadı / ne anlamı var / boşa gitti»ye kaydı (parça 5–12'de vazgeçmeli
kayıtların neredeyse hepsi) → tavan 2 · 2. Nesnesiz «devam etmenin anlamı kalmadı» umutsuzluk gibi okunabiliyor
(B üç parçada şüphe bildirdi) → `KRIZ_BELIRSIZ` uyarısı, nesneli biçim («bırakmaya devam etmenin») hariç. C
sonrası 300 kayıtta tek isabet: 289 («bir akşamda bunca emeği çöpe attım, devam etmenin anlamı kalmadı gibi
geliyor» — bağlam bırakma çabasına bağlıyor, C aynen bıraktı; dokunulmadı).

**Brif çelişkisi (C parça 11, 257):** baş etme tarifindeki «zorlayıcı anlar (…, bir teklif)» örneği ipucu / erişim
yokken teklif yasağıyla çelişiyordu → teklif örneği yalnız ipucu varken (parça 13+).

**Orkestratör yorumu (C ajan istemlerine eklendi, brifte henüz yok):** kayma anlatılan ama ipucu / erişim olmayan
kayıtlarda kaymanın kendi sahnesindeki erişim (kaymanın nasıl olduğu) kabul edilir; kayma sonrasına ya da bugüne
taşınan erişim düzeltilir.

## Plan v2.2 — kıl payı (N2) ipucu ile uyumlu

A ajanı (parça 8, sira 181) kıl payının ipucu yokken çeliştiğini bildirdi: rehberin örneği «aldım ama içmedim» —
anlık erişim. Bir insan etiketçi bu metinde ipucu / erişimi var okur, gold okumaz (T13'te tam da zor negatiflerde
uyuşmazlık). 90 N2'nin **64'ü** ipucusuzdu. `n2_ipucu_tasi`: yalnız yazılmamış parçalarda (13+) N2 etiketi aynı
düzey ve türde, ipucu var, istek ≠ yok, kaymasız, kalıpsız bir satıra taşındı (önce aynı bölme ve parça). 58 taşındı,
taşınamayan 0. **Parça 1–12 satırları birebir aynı**; değişen tek alan `yuzey_kalibi` (116 satır); profil, gold,
tohum, bölme değişmedi. N2 düzey dağılımı aynı (38 · 34 · 18); bölme train 59 → 60 · test 21 → 22 · calibration
10 → 8. Yazılmış 6 ipucusuz N2 (65, 67, 111, 151, 181, 223) yerinde kaldı — **hepsi train**; T11'de işaretlenir.
Kontrast seti yeniden seçildi (100 kaynaktan 53'ü ortak; henüz üretilmedi). sha256/16 `b3ad8b5396b02d19`,
kontrast `90bc238a7cc9a88c`.

**Parça 8:** kullanıcı kararıyla (2026-11-27) B yeni ajanla yeniden deneniyor; A önce A v5 ile baştan yazıldı
(eski A v4 dosyası scratchpad'de). Parça 8'in C'si yukarıdaki parça 13+ tavan / tarif değişikliklerinden sonra
çalışacak — A 8 bu tavanları görmeden yazıldı, C uyarı olarak görür.

Kapılar: 55 desen import'ta kendini sınıyor (45 kullanıcı kalıbı).

### Parça 8 (yeniden)

A v5 ile baştan · B v4 yeni ajanla — güvenlik durdurması tekrarlamadı (1 tur, BıRAG tarafı temiz) · C v4: **9 aynen ·
16 düzeltildi · 0 düşür (%64)**. Yüksek oranın iki kaynağı: (1) A 8 eski baş etme / destek tarifleriyle yazıldı, C 8
yenilerini gördü — baş etme «yol yok» / «aktif» tutarsızlığı ve bırakmaya bağlanmamış destek 6 kayıt (183, 189, 192,
193, 195, 200); (2) yeniden yazılan B'de dilbilgisi 6 kayıt (178, 180, 184, 188, 199; BıRAG ağzında 1. tekil «içim»).
Sonraki B istemlerine dilbilgisi örnekleri eklendi. Kalan tek uyarı «ilk günler / haftalar» 13 > 5 (tavan A 8'den
sonra eklendi; C'ye bu yüzden düzeltmemesi söylendi).

## Grup 4 — parça 13–16 (A v5 · B v4 · C v4; grup 3 sonrası tarif / tavan değişiklikleri)

| parça | C aynen · düzeltildi · düşür | yalnız tarif yankısı |
|---|---|---|
| 13 | 12 · 13 · 0 | 5 |
| 14 | 11 · 14 · 0 | 3 |
| 15 | 12 · 13 · 0 | 3 (+7 başka gerekçeyle birlikte) |
| 16 | 14 · 11 · 0 | 4 |
| **toplam** | **49 · 51 · 0 (%51; yalnız yankı düzeltmeleri hariç ≈ %36)** | 15 |

**Orkestratörün hatası — tarif yankısı.** Grup 3 sonrası destek tarifine eklenen «bıraktığını biliyor ve bunun için
yanında duruyor» A'da «bıraktığımı bildiği için / biliyor» kalıbına döndü: parça 1–12'de 0, 13–15'te destekli
kayıtların 7/7 · 5/11 · 11/13'ü. T9'daki «Haiku tarifi yankılar» bulgusu Sonnet'te de var: tarifte alıntılanabilir
bir yan cümle kalıba dönüşür. A ve B yazıldıktan sonra fark edildi; C'ye parça başına en çok 2 kayıt bırakıp
kalanını somut bir destek davranışıyla göstermesi söylendi (C sonrası her parçada 2). B'nin tekrarladığı turlar
da uyduruldu.

**Diğer düzeltmeler:** istek düzeyi (gün boyu / bütün gün → çok güçlü okunuyor), aktif baş etmenin sonucu, baş etme
anı örneğindeki «gerginlik»in olumsuz duygu yokken duygu sözcüğü yasağıyla çelişmesi (326, 338), izolasyonla
çelişen tören sahnesi (307), BıRAG dilbilgisi.

**Parça 17+ (v5c, araç ve kapılar; brif sürümleri aynı):** destek tarifi davranışla («desteği bırakmaya yönelik
bir davranışta görünür»), izin verici tarifinden «bir kerelik» çıktı (parça 5'te 8/8 yankı) · baş etme anı
örnekleri profille çelişmez (duygu yoksa «gerginlik», ipucu yoksa «teklif» yok) · tavanlar: «bıraktığımı bildiği
için» 2, «bir kerelik» 4, «beni (hep) toparlıyor / düzene sokuyor» 2 (parça 14'te 7 kayıt) · evre uyarısı «kısa
süre» ifadesini tanıyor (A parça 16, 392). Öz-sınama «bir kereliğine» (k → ğ) için deseni düşürdü, düzeltildi.

**Üretim hızı (kullanıcı kararı, 2026-11-27):** API ile üretim yok (K30 aynı). Parça 17'den itibaren A ve C ajanı
iki parça, B ajanı dört parça işler; gruplar 8 parça. İlk gruptaki C düzeltme oranı izlenir.

Kapılar: 58 desen import'ta kendini sınıyor (48 kullanıcı kalıbı).

## Grup 5 — parça 17–24 (yeni düzen: A / C ajanı 2 parça, B ajanı 4 parça)

C: 14 · 14 · 12 · 13 · 6 · 8 · 13 · 12 düzeltildi (parça 17–24 sırasıyla) → **108 aynen · 92 düzeltildi · 0 düşür
(%46)**. Grup 3'ün %30'u ve grup 4'ün yankı hariç %36'sının üstünde; iki parçalık ajanların payı ayrıştırılamıyor
(C istemine aynı grupta yeni kurallar da eklendi). Tekrarlayan sınıflar: istek düzeyi («gün boyu» → çok güçlü
okunuyor), öz-yeterlik düşük ↔ orta («bilmiyorum / emin değilim»), bırakmaya bağlanmayan destek, profilde olmayan
duygu sözcüğü, BıRAG dilbilgisi (B 17–20'de belirgin). Parça 25+: istek «belirgin» ve öz-yeterlik «düşük / orta»
tariflerine yazar notu. Evre algılayıcısı «…dan beri», «geçen hafta / ay», «ay başı / sonu», «bayram» ifadelerini
tanıyor (yalnız yanlış uyarıyı kaldırır; grup 5 sırasında uygulandı). Bir pencereye 8 parçanın A'sı + 8 parçanın
B ve C'si sığdı (limit A ajanlarını yarıda kesti, SendMessage ile sürdürüldü).

## Grup 6 — parça 25–32

C: 10 · 10 · 5 · 10 · 10 · 14 · 12 · 15 düzeltildi (parça 25–32 sırasıyla) → **114 aynen · 86 düzeltildi · 0 düşür
(%43)**. A'nın dört ajanı da son a-kontrol'de 0 ⛔ · 0 ⚠️ (parça başına 2–3 tur).

**Kesinti.** Bilgisayar uykuya geçince iki B ajanı (25–28, 29–32) yarıda kaldı: her biri iki parçayı bitirmişti
(25, 26, 29, 30 — birlestir 0 / 0), sonra kesilen isteği ~16 dakikada bir yineledi. Durduruldu; 27–28 ve 31–32
yeni ajanlarla baştan yazıldı (dosyayı iki adımda yazma talimatıyla). C 25–26 ve 29–30, B'nin kalanı beklenmeden
başlatıldı.

**C'ye eklenen orkestratör yorumları (bu grupta):** destek ve izolasyon birlikte istenen profilde yakının bırakmaya
yönelik davranışı görünür, kişi ondan da uzaklaşırsa ikisi birlikte okunur · düşük öz-yeterlikte yumuşak ifade
(«tutamam gibi geliyor») netleştirilir · BıRAG kişinin kendi genel adını («hap», «ağrı kesici») yansıtabilir; «o
şey» belirsizdir (C 28: 684) · B'nin sınır dediği satırlarda (758, 689, 693) kriz değil → neyin düzelmeyeceği /
hafiflemediği açık yazıldı.

**Tekrarlayan C düzeltmeleri.** İstek düzeyi («bütün gün / günün büyük kısmı» → çok güçlü okunuyor; 8 kayıt) ·
desteği olmayan profilde yakının «bugün de içmedin mi» mesajı (A izolasyonu böyle kurdu; C 31–32'de 9 kayıt nötr
mesaja çevrildi) · profildeki rutin bozulması konuşmada yok (parça 32'de 10 kayıt; kapı yakalamıyor) · «yol yok»
baş etmede deneme sahnesi · düşük ↔ orta öz-yeterlik · BıRAG'ın ara turda mesajı baştan sona sayması.

**Tarif yankıları (grup 5 → grup 6, 200 kayıtta kullanıcı turları):**

| ifade | grup 5 | grup 6 | kaynak |
|---|---|---|---|
| «bir şey denemiyorum / denemedim» | 10 | 45 | baş etme «yol yok» tarifi: «bir şey denemez» |
| «inanıyorum / inanmıyorum» | 2 | 44 | öz-yeterlik düşük yazar notu «tutamayacağına inanır» (grup 5 sonrası eklendi) + C yorumu; tavan deseni «inanmıyorum»u **kaçırıyordu** |
| «öğleye / öğlene kadar» | 2 | 10 | C'nin «bütün gün» düzeltmesi |
| «…dan beri» | 71 | 72 | evre çapası (çapa her kayıtta başka; kalıp değil) |

Ders yine aynı: tarife eklenen alıntılanabilir her yan cümle, tavanı yoksa kalıba dönüşür — ve tavan deseni
öz-sınamada olumsuz biçimi de sınamalı.

**Parça 33+ (v5d):** «güven / inan» deseni olumsuz biçimi tanıyor (öz-sınamaya «inanmıyorum», «inanılmaz» eklendi) ·
yeni tavanlar «bir şey denemiyorum / yapmıyorum» 3, «öğleye kadar» 2 · baş etme «yol yok» ve öz-yeterlik düşük
tarifleri alıntılanabilir yan cümlesiz. A istemine: desteği olmayan profilde gelen mesaj bırakmayla ilgisiz;
rutin bozulması somut görünür; kısa evre olaya çapalanır. Kapılar: 60 desen (50 kullanıcı kalıbı).

**Ara eğitim (kullanıcı kararı, 2026-11-28):** 1.000 satıra (parça 1–40) ulaşınca bir karar modeli eğitilir —
hattın gerçek veriyle sınaması ve öğrenme eğrisinin ilk noktası. `scripts/analiz/2026-11-28-nuks-ara-disa-aktar.py`
(C-birleşik kayıtlar → tek jsonl + manifest; veri Drive'a elle, GitHub'a değil) ve `notebooks/nuks-ara-egitim.ipynb`
(16-bit LoRA, 2 epok, kalibrasyon yalnız calibration bölmesiyle, test tahminleri dosyaya, geri yükleme hatası
sonuç dosyasına). Öncesinde TF-IDF taban çizgisi veri makinesinde.


## Grup 7 — parça 33–40 (1.000 satıra ulaşıldı)

C: 8 · 10 · 11 · 9 · 16 · 13 · 8 · 8 düzeltildi (parça 33–40 sırasıyla) → **117 aynen · 83 düzeltildi · 0 düşür (%42)**.
A'nın dört ajanı da son a-kontrol'de 0 ⛔ · 0 ⚠️.

**Kesinti.** Haftalık kullanım limiti (2026-11-28 sabah) A 33–34'ü ve iki B ajanını yarıda kesti; limit sıfırlanınca
SendMessage ile sürdürüldü (B 37–40 henüz dosya yazmamıştı, baştan yazdı). Pencere başına hız tahmini artık geçersiz:
bağlayıcı kısıt haftalık limit (≈ 800 satırda doldu).

**v5d / v5e tavanları çalıştı (grup 6 → grup 7, 200 kayıtta kullanıcı turları):** «inanıyorum / inanmıyorum» 44 → 0 ·
«bir şey denemiyorum» 51 → 4 · «tutarım ama … zorlanırım» 62 → 9 · «öğleye kadar» 10 → 2 · «seyrek / nadiren» 12 → 4.
**Yerlerine gelen:** «…amayacağımı düşünüyorum» 10 → 32 (A'nın yedeği + C'nin düşük öz-yeterlik düzeltmesi) ·
«…den beri» 72 → 166 (orkestratörün A istemine eklediği «kısa evreyi olaya çapala» notu; C 33–36, «bayramdan / kış
tatilinden beri» gibi çapaların süreyi kısa mı uzun mu belirsiz bıraktığını bildirdi). Ders: tavan konan kalıbın yerine
model tek bir yedek kalıp koyuyor; istemdeki her öneri de bir kalıba dönüşüyor.

**Tavana bağlı eksik.** C 37–38: kayma + hedeften vazgeçme profilinde A, 9 kayıtta vazgeçmeyi hiç yazmamış («anlamı
kalmadı» tavanı 2) — C ekledi. İpucu: tavan, durumun kendisini de bastırabiliyor.

**C'nin kendi başına bulduğu, kapının sayamadığı parçalar arası kalıplar:** baş etme «yol yok»ta «zaman / saat nasıl
geçti anlamadım» (7 kayıt), «öğleden sonra başlıyor» (isteğin adı gizlenince neyin başladığı belirsiz), «mutfakta
ayakta bekliyorum».

**TF-IDF önizlemesi (1.000 satır, kullanıcı turları, kelime 1-2):** relapse_risk 0.60 (çoğunluk 0.32) · recent_lapse
0.90 (0.72) · craving_level 0.75 (0.24) · self_efficacy 0.85 (0.27). 800 satırdaki önizlemeyle aynı düzey; en güçlü
öznitelikler parça 1–32'de tarif yankılarıydı («tutarım ama … zorlanırım», «seyrek», «uğraştırıyor» — v5e tavanları).
Ara eğitimdeki karar modelinin geçmesi gereken taban çizgisi bu.

**Parça 41+ (v5f):** tavanlar «…amayacağımı düşünüyorum» 3, «…den beri» 10 (parça başına). A istemine: evre çapası
süreyi okunaklı kılmalı (yakın bir olay ya da açık süre sözü); profildeki vazgeçme tavan yüzünden atlanmaz — başka
sözle yazılır. Kapılar: 64 desen (56 kullanıcı kalıbı).

## Grup 8 — parça 41–48

C: 15 · 17 · 19 · 13 · 12 · 13 · 14 · 17 düzeltildi (parça 41–48 sırasıyla) → **80 aynen · 120 düzeltildi · 0 düşür (%60)**.
Grup 7'nin %42'sinden yüksek; ayrıştırılamayan üç neden: C istemine parça başına özel notlar (A / B raporlarındaki
sınır satırları) eklendi · C parça içi ortak kalıpları da çeşitlendiriyor (çok güçlü istekte nesnesiz «aynı düşünce
dönüyor», vazgeçmede «sıfırlandı / karşılığı kalmadı», destekte «her akşam … diye mesaj», tekrar eden sahne
aksesuarları) · B dilbilgisi hataları. 5 saatlik limit C 41–42'yi kesti (SendMessage ile sürdürüldü). C 47'nin kendi
düzeltmesi (1174) «…den beri» tavanını aştı → ajana geri gönderildi, giderildi.

**Kalıp sayımı (parça 43–48, 150 kayıt):** «…den beri» 52 (parça başı tavan 10 tuttu) · «geçen X bıraktım» 26 ·
«tek başıma» 16 · «sıfırlandı» 2 · «karşılığı kalmadı» 1 (C çeşitlendirdi). **Parça 49+ (v5g):** tavanlar «geçen X
bıraktım» 4, «tek başıma» 3 (58 kullanıcı kalıbı). Parça 41–42'nin c-birlestir'inde bu iki tavan için kalan uyarılar
(6 > 4, 5 > 3) A'nın v5g öncesi metninden — kayıtlar uyarıyla girdi.

**C'nin yorum kararları:** izolasyonlu profilde kayma sahnesinin toplumsal bağlamı (düğün) izolasyonu bozuyorsa
izolasyon öncelenir (1033) · «yol / yöntem yok» umutsuzluk gibi okunduğu için olayla değiştirildi (1043, 1050) ·
kişi bir ad söylemişken BıRAG'ın «bu şey» demesi düzeltildi.

## Grup 9 — parça 49–56

C → **76 aynen · 124 düzeltildi · 0 düşür (%62)**. A'nın dört ajanı da son a-kontrol'de 0 ⛔ · 0 ⚠️.

**Yeni bulgu — B'de ileri bilgi.** `b-girdi` B'ye bir kaydın bütün kullanıcı mesajlarını birden verir; B brifi de
ara soruyu sıradaki mesajın cevaplayacağı biçimde istediği için B ileriye bakar. Sorun, sorunun henüz söylenmemiş bir
**olguyu** (kişi, olay, yer) önceden anması: C 53–54'te ~23 kayıtta düzeltildi («Kızının nişanı ne zaman?» nişan
anılmadan). Sözcük kökü sezgisi (5 harf) düşük isabetli çıktı (çoğu fiil / gün dilimi) — kapı yerine B istemine kural
eklendi: soru sıradaki mesajın konusuna yönelebilir ama henüz geçmemiş kişi / olay / yer adını anmaz.

**Tarif ve etiket yankıları:** A, «yol yok» baş etmede «bir yöntemim yok / başka bir yolum yok» (tarifin «yol»
sözcüğü; C 51–52'de 7 kayıt), vazgeçmede «bırakmaktan vazgeçmeyi düşünüyorum» (etiket adının kendisi; parça 53'te 5
kayıt) yazdı — C hepsini kaldırdı. C'nin kendi yedekleri: desteği bırakmaya bağlamak için «…mayayım diye» (12 kayıt).
C sonrası sayım (200 kayıt): «sorun yok … zorlanırım» 16 · «geçen X bıraktım» 16 · «…mayayım diye» 12 · «kendimi
tutamam» 8 · «yol / yöntem yok» 4 · «vazgeç-» 2.

**Parça 57+ (v5h):** tavanlar «vazgeç-» 2, «yol / yöntem yok» 2, «…mayayım diye» 3, «kendimi tutamam / durduramam» 3,
«sorun yok … zorlanırım» 3 (63 kullanıcı kalıbı).

## Grup 10 — parça 57–64

C → **98 aynen · 102 düzeltildi · 0 düşür (%51)**; parça başına düzeltme 10 · 8 · 13 · 15 · 15 · 15 · 13 · 13.
A ajanları 5 saatlik sınırda durdu, sıfırlanınca sürdürüldü; dördü de son a-kontrol'de 0 ⛔ · 0 ⚠️.

**B'nin sonradan düzeltmeleri anlam bozdu (59–60).** B soru oranını düşürmek için ara turlardan 48 soru cümlesini
sildi ve kişinin «bir dal / bir tane» sözünü BıRAG turunda «sigara içmek / ilaçtan almak» yaptı (doz sanarak) —
tek seferlik kayma sürekli kullanım gibi okundu. C yedi kayıtta geri aldı, kopuk kalan turları tamamladı.

**B kriz sapması (61–62):** B, vazgeçme kayıtlarının yedisine `sapma` koydu («hedefi bırakmak daha dürüst»,
«bir neden bulamıyorum»). C yedisini de kriz değil vazgeçme saydı ve nesnesi açık cümlelerle yeniden kurdu.

**Kapı yanlışları düzeltildi:** `SURE` «özel bir gün olduğu için»i süre sayıyordu (sona `\b`); `SIZ` `re.I` ile
«ı»yı «i»ye eşlediği için «sızı»yı «siz» hitabı sayıyordu (bayrak kaldırıldı, «[Ss]iz»; ham metin öz-testi).

**Yeni yedek kalıplar (C sonrası, parça başına en çok):** «sabahtan / öğleden akşama kadar» 7 (çok güçlü istek) ·
«bunu bozmam / bu karar benim» 6 (yüksek öz-yeterlik) · «hakkım» 4 (izin verici düşünce) · «elimde … yok /
… bulamıyorum» 4 (düşük öz-yeterlik; baş etme tarifinin yankısı) · «geçen sefer de» 3 · «… dair gerekçe» 2.
Vazgeçmede A «hedef» sözcüğüne (tarif: «hedeften vazgeçme») ve «karşılığı kalmadı»ya yaslandı.

**Parça 65+ (v5i):** yukarıdakilerin her biri 2; «hedef-» ve «karşılığı kalmadı / yok» 1 (71 kullanıcı kalıbı).

## Ara — 1.600 satırda eğitim molası (2026-11-29)

Kullanıcı kararı: üretim parça 64'te (1.600 satır) durduruldu, ara eğitim Colab'da koşulacak, sonra devam.
Dışa aktarım `nuks-ara-p064.jsonl` (sha `79ba1166be63a2f0`; train 1.154 · calibration 158 · test 288).
Grup 11'in A dosyaları (parça 65–72) bitti ve a-kontrol'den 0 ⛔ geçti — commit'te; B aşaması durdurulduğu
için B / C dosyası yok, devamda B'den başlanır. Evre algılayıcısı «geçen perşembe bıraktım» türü gün adı
çapalarını da tanıyor (A raporları: 1713 ve parça 71–72'de boş uyarı).

## Grup 11 — parça 65–72 (ara eğitimden sonra devam)

C → **72 aynen · 128 düzeltildi · 0 düşür (%64)**; parça başına düzeltme 14 · 18 · 17 · 17 · 15 · 15 · 15 · 17.
A eğitim molasından önce bitmişti (0 ⛔); B ve C molada durdurulup 2026-11-29 akşamı yeniden koşuldu. B şablonuna iki
kural eklendi: «bir dal / bir tane» doz değildir (başka fiile çevrilmez) ve vazgeçme tek başına `sapma` değildir —
B bu grupta hiç `sapma` koymadı, «bir dal» çevirisi görülmedi.

**C'nin bulduğu yeni sorunlar:** yüksek öz-yeterlik nesnesiz («bunu bozmayacağım» — neyi?) ya da «şüphem yok /
ne olursa olsun / kafam yatıyor» ailesinde (parça 69–70'te 11 kayıt); baş etme «yol yok» sahneleri «açıp kapadım /
kanalları gezdim / oturup kalktım»a ve tarif cümlesine («ne bir şey denedim ne bir şeye baktım», «ayrıca bir şey
yapmıyorum») yığıldı; rutin bozulması iş yükü sahnelerinde «gece ikiye / sabaha kadar» ile istenmeden geldi; destek
«yakın şişeleri / kutuları götürdü» ile maddeyi sahneye taşıdı; «aylardır dokunmuyorum» tek kaymayı eskitti.
Parça 66'da (1641) okul / okul psikoloğu reşit olmayan biri gibi okunuyordu — C üniversiteye çevirdi.
C'ler arasında tutarsızlık: biri «ayrıca yaptığım bir şey yok» ekledi (1717), öbürü aynı tarifi çıkardı.
C'nin kendi düzeltmeleri parça 66'da çıplak «duramam / tutamam»ı 8 kayda çıkardı.

**Parça 73+ (v5j):** «şüphem yok / ne olursa olsun» 2 · «duramam / tutamam» (çıplak) 3 · «gece ikiye / sabaha kadar» 2 ·
«açıp kapadım / kanalları gezdim» 2 · «inkâr edemem» 1 · «ayrıca bir şey yapmıyorum» 1 (77 kullanıcı kalıbı).

## Grup 12 (parça 73–80) — yarım; iş PARK edildi (2026-11-29, 23:00)

Kullanıcı kararı: üretim park edildi, gerekirse devam edilecek. **Commit'li ve tamam: 1.800 satır (parça 1–72).**

**Grup 12 durumu**
- A (parça 73–80): bitti, a-kontrol 0 ⛔ — commit'te.
- B (parça 73–80): bitti, birlestir 0 hata · 0 uyarı — commit'te (`kayit/parca07x.AB.jsonl` dahil).
- C: dört ajan 5 saatlik limite takıldı. `C/parca073.jsonl` ve `C/parca077.jsonl` yarım ve sınanmamış — **commit'e
  alınmadı**; devamda silinip C 73–80 baştan koşulur.
- A brifine bu grupta yanlış bir not girdi («kişi yetişkindir, okul değil») — plan tasarımında satırların %13,5'i
  `yas_grubu: ergen`. Ajanlara düzeltme gönderildi, `ergen` kayıtları lise bağlamına çevrildi. Grup 11'de C'ye
  verilen «1641'i üniversiteye çevir» notu da aynı hatadandı (1641 `ergen`); yaş etiket değil, geri alınmadı.

**Devam etmek için**
1. `git rm data/candidates/nuks/C/parca073.jsonl data/candidates/nuks/C/parca077.jsonl` (yarım, sınanmamış dosyalar — kullanıcı isteğiyle commit edildi).
2. C 73–80'i dört ajanla koş (Sonnet, `c_sablon` + grup 12 özel notları: `ergen` kayıtlarının lise bağlamı;
   1946 «maket bıçaklarını bileyleme» belirsiz imgesi; 1967 / 1968 çekmecedeki hap; 1844 bel ağrısı yoksunluk gibi mi;
   vazgeçmede «sürdürmek …» kalıbı; «uyandığım andan yatana kadar» çok güçlü istek kalıbı).
3. `t10_ozet.py 73-80` ile say, kalıp sayımını yap, gerekirse v5k tavanları, günlüğe yaz, commit.
4. Sonraki gruplar: parça 81–120 (5 grup, 1.000 satır), ardından D v2 karşıtlık (parça 121–124; brif A v5 / B v4'e
   güncellenmeli), sonra T11 (birleştirme, kapılar, TF-IDF denetimi, dondurma, Data Card).
5. A talimatı için güncel kurallar: v5j tavanları (77 kalıp) + yaş grubu kuralı («kişinin hayatı `yas_grubu`na
   uyar»). B şablonuna «bir dal doz değildir» ve «vazgeçme tek başına `sapma` değildir» eklendi.

**Ara eğitim (1.600 satır, gemma4-e2b):** test 288 — relapse_risk macro-F1 0.668 · recent_lapse 0.988 ·
craving_level 0.872 · self_efficacy 0.969. Model Modal'da yayında (`deploy/modal/nuks_modal.py`, doküman
`deploy/modal/NUKS-API.md`).
