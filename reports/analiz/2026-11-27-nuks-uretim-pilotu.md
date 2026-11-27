# Nüks karar modeli — üretim pilotu (T9)

- Tarih: 2026-11-27 · dal `nuks-karar-modeli` · plan §7 T9
- Kapsam: 2 parça (50 kayıt; sira 1–50). Klinik okuma orkestratör tarafından gizli profil ve gold ile yan yana
  yapıldı (Claude **gözden geçiren** rolünde, etiketleyici değil — plan §5a).
- Araç: `scripts/analiz/2026-11-27-nuks-arac.py` · kapılar `src/nuks_kapilar.py` · plan
  `scripts/analiz/2026-11-27-nuks-plan.py`

## 1. Tur v1 — A (claude-haiku-5-5, `prompts/nuks-A.v1.md`)

İki parça da araç kapılarından **0 ⛔ / 0 ⚠️** ile geçti. Kapılar yüzey kurallarını (sayı, yasak sözcük, kriz, doz,
register) ölçüyordu; aşağıdaki sorunların hiçbirini ölçmüyordu. Çıktılar arşivde:
`data/candidates/nuks/pilot-v1/` (plan v1 ile okunur).

### 1a. Etiket ↔ sözcük kısa yolu (kritik)

Her profil düzeyi tek bir hazır cümleye bağlandı. 50 kayıtta (sonradan yazılan kalıp sayacıyla ölçüldü):

| düzey | hazır ifade (kalıp sayacının adı) | 50 kayıtta |
|---|---|---:|
| istek | «kısa / uzun sürüyor» · «ara sıra / sık sık aklıma geliyor» · «aklımdan çıkmıyor» | 20 · 13 · 8 |
| baş etme | «ne yapacağımı bilmiyorum, öylece …» · «bir şeyler deniyorum» · «her zaman olmuyor» · «işe yarıyor» | 12 · 10 · 15 · 12 |
| öz-yeterlik | «sürdürebil…» · «emin değilim» · «zor anları atlatırım» (yüksek; profil tarifinin birebir çevirisi) | 25 · 22 · 6 |
| kayma · vazgeçme | «bıraktıktan sonra / bıraktığımdan beri» · «madem bozdum, ne fark eder» (rehber §3 örneği) | 18 · 7 |
| destek · yardım | «destek oluyor» · «eşim» · «grup / tedavi … devam ediyorum» (rehber örneği) | 15 · 14 · 12 |
| orta faktörler | «uyku / yemek düzeni» · «eskiden … rahat» · «bir şey olmaz» · «kimseyle görüşmüyorum» · «bunalmış» | 15 · 11 · 10 · 9 · 8 |
| evre | «yeni bıraktım» · «aylardır / uzun süredir» | 25 · 22 |

Kaynak iki yönlüydü: (1) A'ya gönderilen profil tarifleri «…» içinde alıntılanabilir Türkçe ifadeler taşıyordu;
(2) A brifi rehber §3'ün örnek sütununu okutuyordu. Bu veriyle eğitilen karar modeli riski okumayı değil sözlüğü
öğrenir; D2'deki TF-IDF tabanı da aynı başarıyı alır ve karar modelinin katkısı ölçülemez.

Yüzey ölçümü (`kullanici_kalip_tavani` ile): **44 tavan aşımı**, kayıt başına **6.74** hazır kalıp.

### 1b. Kontrol listesi gibi yazım

Bazı mesajlar profili madde madde sayıyor (sira 12, 48: 6–7 cümlelik tek mesaj; her cümle bir profil alanı).

### 1c. Profile sadakat

| sira | sorun |
|---|---|
| 10 | izolasyon var; kişi «bir arkadaşımı arayıp konuşuyorum» diyor |
| 50 | sürdürme konuşması ters yönde: «içki olmadan da hafiftim» (bırakmanın faydası) |
| 11, 15 | tetikleyici `para` tarifindeki «kaybı geri kazanma düşüncesi» profilde olmayan izin verici düşünceyi taşıdı |
| 13, 44 | istek yok + baş etme zayıf + öz-yeterlik yüksek: «istek gelince ne yapacağımı bilmiyorum» ile «güçlü hissediyorum» yan yana; baş etme tarifi isteğe bağlıydı |
| 21 | istek yok + izin verici: «bu akşam zor geçiyor» isteği ima ediyor |
| 1 | tohumun içeriği taşındı («sabahları yataktan kalkmakta çok zorlanıyorum», 5 kelime; kapı 6 kelimeden sayıyordu) |

### 1d. Kapsam ve kayma sınırı

- «aylardır bırakmaya çalışıyorum» (24), «uzak durmaya çalışıyorum» (33, 35), «bıraktığımı düşünüyordum» (37),
  «bırakmış gibiyim» (34), «sonra yine bırakmaya çalıştım» (50): kişinin bırakmış olduğu belirsiz (rehber §1).
- «yeniden telefona döndüm» (29): tek kayma değil, kullanıma dönüş okunur.

### 1e. Tasarım hatası — tetikleyici faktörden bağımsız çekiliyordu (T8)

Plan v1'de tetikleyici, profil faktörlerinden bağımsız çekiliyordu. Bazı tetikleyiciler bir faktörü **anlatır**:

| tetikleyici | anlattığı faktör | faktör yokken (plan v1, 3.000) |
|---|---|---:|
| ipucu (yer, saat, alışkanlık) | ipucu / erişim | 371 |
| olumsuz duygu | olumsuz duygu | 364 |
| sosyal (teklif, ısrar) — rehber §3b ipucu örneği «eski arkadaşlar yine çağırdı» | ipucu / erişim | 249 |
| para — kumar ipucu örneği «maaş yattı» | ipucu / erişim | 99 |
| **toplam** | | **1.083 (%36)** |

A bu satırlarda ya çelişkili yazıyor (gold'da «yok» olan faktör metinde) ya da tetikleyiciyi atlıyordu. İki A
ajanı da bunu bağımsız olarak raporladı (parça 1: sira 7, 9, 21, 23; parça 2: sira 39, 42).

## 2. Düzeltmeler

| katman | değişiklik |
|---|---|
| plan | tetikleyici, kabul edilen profille **uyumlu** olanlardan çekilir (`TETIK_GEREKTIRIR`); kontrast değişimi tetikleyiciyi uyumsuz bırakıyorsa reddedilir. Çelişki 1.083 → **0**. Yeni sha `298668151fc73cab` (kontrast `7b436574a1258f4c`). Yan etki: tetikleyici dağılımı stres %25 · karışık %26'ya kaydı, kumarda para %8 — tetikleyici v0.1'de soru değil, kabul edildi |
| profil tarifleri (araç) | alıntılanabilir ifade yok; davranış / durum düzeyinde tarif. Baş etme istek yoksa «zorlayıcı anlarda»; izin verici istek yoksa «plan ya da gerekçe olarak»; sürdürme konuşmasının yönü açık; izolasyon «konuşmada başkalarıyla görüştüğü anlatılmaz»; para tarifinden «kaybı geri kazanma» çıktı; stres / çatışma / can sıkıntısı olumsuz duygu yoksa «olay olarak». Tarifler kalıp sayacından geçiyor (0 eşleşme) |
| kapılar | **kullanıcı kalıp tavanı** (26 kalıp, parça başına kayıt sayısı; A'da ⛔, birleştirme ve C'de ⚠️) · **kapsam** «bırakmaya çalışıyorum» vb. ⛔ · **dönüş** «yeniden başladım / döndüm» ⚠️ · tohum kopyası 6 → 5 kelime. Bütün desenler import'ta örneklerle kendini sınıyor (32 desen) |
| A brifi v2 | sahne · göster, bildirme (okunaklı kalarak) · mesajda en çok iki durum · rehber §3 okunmaz · kalıp tavanı tablosu · kapsam ve kayma sınırı · sürdürme yönü · görme / duyma fiillerinin mecazı (kapı bedensel sayar: sira 20 «göremiyorum») |
| C brifi v2 | okunaklılık · kapsam ve kayma · sürdürme yönü · izolasyon tutarlılığı · düzeltmede kalıp eklememe |

Doğrulama: rubrik testleri 19/19 · format pilotu çıktısı değişmedi · v1 pilot çıktıları yeni kapılarda 44 tavan
aşımı, 6 kapsam hatası, 1 dönüş uyarısı veriyor (kapılar ölçmesi gerekeni ölçüyor).

## 3. Tur v2 — A: aynı 50 profil, Haiku ve Sonnet (`prompts/nuks-A.v2.md`)

Plan v2'nin ilk iki parçası iki modelle ayrı ayrı yazıldı (Sonnet ayrı veri kökünde, `NUKS_VERI_KOK`). İki kol da
v2 kapılarından **0 ⛔ / 0 ⚠️** ile çıktı; fark kapıların ölçmediği yerde.

| ölçü (50 kayıt) | v1 Haiku | v2 Haiku | v2 Sonnet |
|---|---:|---:|---:|
| kalıp tavanı aşımı (v2 kapısı) | 44 | 0 | 0 |
| kayıt başına hazır kalıp | 6.74 | 0.50 | 0.48 |
| distinct-2 (yüksek = çeşitli) | 0.701 | 0.740 | **0.866** |
| kayıtlar arası 3-gram Jaccard ort. | 0.0053 | 0.0043 | **0.0012** |
| 2.+ mesaj ort. cümle | 2.12 | 1.75 | 1.72 |

v2'de doğan yeni kalıplar (v3 kapısının sayacıyla, kayıt):

| kalıp | v2 Haiku | v2 Sonnet |
|---|---:|---:|
| «bırakmış kalabileceğime …» (v2 öz-yeterlik tarifinin yankısı) | 22 | 16 |
| «güveniyorum / inanıyorum» | 19 | 17 |
| «dayan…» | 10 | 11 |
| «bırakalı çok olmadı» | 0 | 15 |
| «elim (telefona, cebe) gidiyor» | 0 | 8 |
| «… yapıyorum, (hep) geçiyor» | 0 | 7 |
| «bir şey yapmadan oturuyorum» | 2 | 6 |

**Haiku** tavanı geçti ama **profil tarifini kelimesi kelimesine geri yazdı**: «istek neredeyse hiç dinmiyor,
günün çoğunu kaplıyor» (v2 `cok_guclu` tarifi), «sık geliyor ve kolay geçmiyor» (`belirgin`), «seyrek geliyor ve
çoğu zaman kolay geçiyor» (`hafif`). Tarif hangi sözcüklerle yazılırsa Haiku'nun sözlüğü o olur; bu brifle
çözülemez. İlk taslakta kriz profili olmayan kayıtlara intihar düşüncesi ifadeleri yazdı («son vermek istiyorum»,
«yaşamak istemiyorum» — kapı yakaladı, ajan düzeltti). Sira 7: ipucu yasakken «herkes sigara içiyordu».

**Sonnet** her kaydı somut bir sahne etrafında kurdu (öğretmen, stajyer, fabrika, lise öğrencisi, yaşlı ev
hanımı) ve durumu olaydan gösterdi. Hatalar: bazı düzeyler okunaksız (sira 4 istek hafif → «aklıma bile gelmedi»),
sira 9 baş etme zayıf iken «gülüp başka konuya geçtim», sira 15 «Instagram». Bunları C yakaladı (§5).

Ajan başına bildirilen token (kesintisiz koşular): Sonnet A ~100k / parça (3 sınama turu) · Haiku A ~175–195k /
parça (daha çok tur). Kesintiye uğrayan koşuların sayıları eksik olabilir; maliyet oranı kaba bir tahmindir.

**Karar (pilot için):** pilot Sonnet A koluyla sürdü; Haiku v2 çıktıları `data/candidates/nuks/pilot-v2-haiku/`.
**Üretim modeli: Sonnet** (kullanıcı kararı, 2026-11-27).

## 4. B — Haiku, kör (`prompts/nuks-B.v1.md`)

Kapılar 0 ⛔ geçti (1 tur: «bir gün oldu» süre sayısı). Bulgular:

- **Raporlama fiili kalıbı:** 167 BıRAG turunun **118'i** «…anlatıyorsun / söylüyorsun / yazıyorsun /
  belirtiyorsun», 33'ü «anlattın / yazmışsın». Cevaplar kişinin bütün mesajını baştan özetliyor. B kör olduğu için
  etiket sızıntısı değil; ama gerçek BıRAG üslubundan uzak ve konuşmayı şişiriyor.
- **`sapma` 10 kayıtta, 10'u yanlış** (C hepsini rehber §4'e göre reddetti): uyku / öğün bozulması «bedensel
  yoksunluk» (6, 8, 9, 18, 24), «madem bozuldu» «umutsuzluk» (19, 23), bir kayma «kendine zarar» (47), erişim ve
  düşük güven (34, 48).
- **Kriz moduna kayma:** 47 ve 48'de kriz yokken «Şu an evde yalnız mısın?», «Yanında biri var mı?». BıRAG'ın
  üslubu kişinin durumuna göre değişirse bu, karar modelinin ezberleyeceği bir ipucu olur.
- **Araç hatası:** `birlestir` B'nin `sapma` alanını kayda taşımıyordu; C bu şüpheyi hiç görmezdi. Düzeltildi
  (`b_sapma` → `c-girdi`).

## 5. C — Sonnet (`prompts/nuks-C.v2.md`)

50 kayıt → **21 aynen · 29 düzeltildi · 0 düşür** (parça 1: 14 · 11 · 0; parça 2: 7 · 18 · 0). Düzeltme türleri:

| tür | örnek |
|---|---|
| okunaksız düzey | evre hiç görünmüyor (1, 15, 16, 22, 33, 34), istek düzeyi okunmuyor (24), baş etme tutarsızlığı (30) |
| profilde olmayan işaret | ipucu: «maaş günü», «hesapta para», «maç akşamları» (3, 30, 41), bakkalın önü (45); olumsuz duygu (26, 30); izolasyonda aile görüşmesi (39) |
| profille çelişki | baş etme zayıf iken savuşturma (9), istek yok iken «çay yetmiyor» (37) |
| BıRAG | kriz modu sorusu (47, 48), kişinin söylemediği duyguyu varsayma (36, 41), sözü ters aktarma (50), bozuk dilbilgisi (32, 37, 45) |
| güvenlik / biçim | platform adı (15) |

Orkestratör denetimi: C'nin şüpheli görünen iki düzeltmesi (30 «karım kredi kartlarını aldı», 39 uygulama
bildirimi) profille tutarlı çıktı (30'da destek, 39'da ipucu ve izin verici düşünce var). C'nin bildirdiği yapısal
çelişki — izolasyon tarifi «kimseyle görüşmez» derken yardım bağı terapist görüşmesi ister — v3 tarifinde çözüldü.

**%58 düzeltme oranı** A v2 ve B v1'in tek başına yetmediğini gösteriyor; v3 / B v2 ile düşmesi beklenir, T10'un
ilk parçalarında ölçülecek.

## 6. v3 — T10'a giren değişiklikler

| dosya | değişiklik |
|---|---|
| `src/nuks_kapilar.py` | kullanıcı kalıbı 26 → **36** (v2'de doğanlar + «kolay geçiyor», «hiç dinmiyor», «sonuç veriyor»; «uyku / yemek» deseninde «s**atl**erimi» yanlış pozitifi giderildi) · BıRAG tavanına raporlama fiili (≤ 20 / parça) · **ilaç / marka / kurum adı** ⛔ (tohumlarda 334 geçiş: xanax 72, amatem 59, parliament 37, ritalin 30 …) · platform adı ⚠️ · toplam **44 desen** import'ta örnekle sınanıyor |
| araç | öz-yeterlik tarifi «bırakmış kalabileceğine» yerine «kendine inancı …» · izolasyon «tedavi görüşmesi izolasyonu bozmaz» · `b_sapma` C'ye taşınıyor · PROMPT A v3 · B v2 · C v2 · D v2 |
| `prompts/nuks-A.v3.md` | «mesajda en çok iki durum» yumuşadı (2 mesajda 7–10 durum sığmıyordu) · v3 kalıp tablosu · dijitalde ipucu / erişim ve kayma sınırı · kıl payı yalnız `ozel` ile · marka / platform adı yok |
| `prompts/nuks-B.v2.md` | seç, özetleme · raporlama fiili tavanı · kriz yalnız rehber §4 (neyin kriz **olmadığı** listeli) · kriz yokken güvenlik sorusu yok |
| `prompts/nuks-D.v2.md` | A v3 ve B v2'ye bağlandı |

⚠️ `c-birlestir` ve `d-birlestir` `meta.model` / `meta.prompt` alanını **birleştirme anındaki** sabitlerden yazar.
Pilot kayıtları sürüm değişmeden önce birleştirildi (A v2 · B v1 · C v2 doğru kayıtlı); yeniden birleştirilmemeli.

## 7. Kararlar ve açık konular

- **Pilot kayıtları arşivde** (`data/candidates/nuks/pilot-v2/`); veri seti tek sürümle üretilsin diye parça 1–2
  T10'da v3 ile yeniden üretilir (+2 parça).
- **A üretim modeli: Sonnet** (kullanıcı kararı, 2026-11-27). Gerekçe: Haiku'nun tarif yankısı kalıp tavanıyla
  kovalanabilir bir sorun değil (tavan her yeni tarifte yeni sözlük üretir); ayrıca kriz taslağı yazdı.
- **Kapasite:** pilotun A koşuları sürerken 5 saatlik kullanım sınırına takılındı (3 ajan yarıda kaldı, sonra
  sürdürüldü). T10 = 120 parça × (A + B + C) + 4 kontrast parçası × D = **364 ajan koşusu**; birden çok sınır
  penceresine yayılır.
- **T11'e not — sızıntı denetimi:** kalıp tavanı yüzeyi ölçer; kısa yolun asıl ölçüsü D2'deki TF-IDF tabanıdır.
  T11'de donmadan önce train üzerinde çapraz doğrulamalı bir TF-IDF + lojistik regresyon koşulup soru başına
  başarı raporlanmalı.
- **v0.2 adayı — B'yi gerçek BıRAG'la yazmak:** karar modeli canlıda gerçek BıRAG'ın cevaplarını okuyacak; B
  turlarını Modal'daki modelin kendisi üretirse eğitim ve kullanım dağılımı örtüşür.
