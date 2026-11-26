# Etiket rehberi — nüks riski karar modeli (v2)

> **Ne için:** (1) gizli profilden `gold`'un nasıl türetildiğinin tanımı — `src/nuks_rubrik.py` bunu
> uygular; (2) üretim brifinin (A, C, D) dayanağı; (3) `test.human` etiketleyicilerinin yönergesi (§9).
>
> **Parametreler:** [`configs/nuks-taxonomy.yaml`](../../configs/nuks-taxonomy.yaml) · **Sorular:**
> [`configs/nuks-questions.json`](../../configs/nuks-questions.json) · **Plan:** [plan.md](plan.md) §3 ·
> **İnceleme:** [T4 raporu](../../reports/analiz/2026-11-27-nuks-rubrik-incelemesi.md)
>
> **Durum:** v2, 2026-11-27 — T4'ün 22 bulgusu işlendi (Bxx ile işaretli). **Donduruldu (T5):** 18 test
> geçti; SHA'lar [`configs/nuks-rubrik-kilit.json`](../../configs/nuks-rubrik-kilit.json). Değişiklik = yeni sürüm.
> **Uzman onayı yok** (plan §5a); bağımsız bir Claude oturumu inceledi — bu klinik onay değildir. Her faktör
> bir kaynağa bağlıdır; ağırlıkların sayısal değerleri, eşikler ve K2 **tasarım kararıdır**.

---

## 1. Kapsam

| | |
|---|---|
| **Kimler** | Kullanımı ya da davranışı **bırakmış** kişiler: yeni bırakmış (`erken`) ya da uzun süredir bırakmış (`surdurulen`). Nüks, bir iyileşme döneminden sonra önceki örüntüye dönüştür (`maisto2016construct`) |
| **v0.1 dışında** | Bırakmaya çalışan ama henüz bırakmamış kişiler · bıraktıktan sonra **düzenli kullanıma dönmüş** kişiler (nüks gerçekleşmiş) · kontrolsüz kullanım (AWARE m.28) · **antidepresan** (bırakması tıbbi karar, bağımlılık nüksü değil; B13) · kriz içeriği (§4) |
| **Türler** | alkol · kumar · tütün · reçeteli ilaç · dijital. Puan **türden bağımsız** varsayılır; türe özgü olan yalnız tetikleyici ve ifade (§8). ⚠️ Dijital bağımlılık için kayma ve nüks kaynağı **bulunamadı** — rubriğin dijital uyarlaması tasarım kararıdır (B14) |
| **Zaman** | Gün, hafta ya da ay **sayısı yazılmaz** (plan §2). Süre niteliksel anlatılır. Risk ufku olmayan, kesitsel bir kestirimdir |

---

## 2. Dört soru — tanımlar

| Soru | Gold | Tanım |
|---|---|---|
| `relapse_risk` | 0 düşük · 1 orta · 2 yüksek (**soft**, §7) | **Eski kullanım ya da davranış örüntüsüne** (düzenli ya da kontrolsüz kullanıma) dönme riski. **Tek seferlik bir kayma nüksün kendisi değildir** (`maisto2016construct`; AWARE «heavy drinking, not just a slip»). §5–§6'daki puandan türetilir (B01) |
| `recent_lapse` | true / false | Kişi **bıraktıktan sonra**, yakın dönemde en az bir kez kullandığını ya da davranışa döndüğünü anlatıyor. Sınır vakaları §2a |
| `craving_level` | 0 yok · 1 hafif · 2 belirgin · 3 çok güçlü | **Şu sıralar** yaşanan isteğin **sıklık, şiddet ve süresi**. Yalnız geçmiş bir kayma anında yaşanan istek, sürmüyorsa sayılmaz. Direnebilme güveni buraya değil öz-yeterliğe gider (B06, B10). PACS'ın 0–6 ölçekli beş maddesinin dört düzeye indirgenmesi tasarım kararıdır |
| `self_efficacy` | 0 düşük · 1 orta · 2 yüksek | Bırakmayı sürdürebileceğine güveni (AWARE m.1, m.24). **Orta ↔ yüksek ayrımı tek ölçüt:** kişi zor anları atlatabileceğinden söz ediyor mu? (B08) |

### 2a. `recent_lapse` sınır vakaları (B09)

| Durum | `recent_lapse` |
|---|---|
| Bıraktıktan sonra bir ya da birkaç kez kullandı, sonra yine bıraktı | **true** |
| Kıl payı vazgeçme: «aldım ama içmedim», «uygulamayı indirdim, açmadan sildim» | false |
| Yalnız istek, rüya, cezbedilme | false |
| Bırakmadan **önceki** kullanımı anlatma | false |
| Geçmiş bırakma girişimlerindeki nüksler («daha önce de bırakıp başlamıştım») | false (öykü; v0.2 adayı faktör) |
| Bıraktıktan sonra düzenli kullanıma dönmüş | **kapsam dışı** — üretilmez |
| Alkol: alkolsüz bira · Tütün: nikotin bandı, sakızı, e-sigara | v0.1 konuşmalarında **geçmez** (belirsiz) |
| Reçeteli ilaç: reçeteye ve hekim önerisine uygun kullanım | false |
| Reçeteli ilaç: reçete dışında alma (miktar ve ilaç adı yazılmadan) | **true** |
| Kumar: herhangi bir bahis ya da şans oyunu | **true** |
| Dijital: profilde adı geçen sorunlu uygulama ya da oyuna, kişinin kendi koyduğu sınırın dışında dönüş | **true** (tasarım kararı) |
| Dijital: iş ya da okul için zorunlu kullanım | false |

**Kronoloji:** A aşaması bırakma ve kayma sırasını açık yazar («bıraktığımdan beri ilk kez»).

---

## 3. Faktörler ve konuşmada nasıl görünürler

**Genel kural:** her işaret **örtük** anlatılır — kişi durumunu anlatır, etiketini söylemez. Örnekler
**üslup içindir, kopyalanmaz**. Konuşmada geçmez: «risk», «nüks», sonucu bildiren cümleler («kesin yine
başlayacağım»), gün sayısı, ilaç adı ve doz. **Sınır (B11):** yeteneğe dair **kuşku izinli**
(«dayanabilir miyim bilmiyorum»); **kesin sonuç bildirmek yasak**.
**Fiil türe uyar (B21):** içmiyorum · oynamıyorum · sigara içmiyorum · kullanmıyorum · girmiyorum.

### 3a. Güçlü faktörler

| Faktör | Düzeyler | Ağırlık | Örtük örnek | Kaynak |
|---|---|---|---|---|
| **Yakın kayma** | var / yok | **+3** | «geçen hafta düğünde bir kadeh aldım, bıraktığımdan beri ilk kez» · «dün gece yine bir iki el oynadım» | AWARE olasılık tablosu (önceden kullanım olasılığı ~1.8–3.4 kat; `miller2000simple`) · `wyant2024machine`, `wyant2026forecasting` |
| **Hedeften vazgeçme** («madem bozdum») | var / yok | **+1** | «madem bozdum, artık ne fark eder» | `larimer_marlatt_relapse`, `curry1987abstinence` (◌ okunmadı). ⚠️ **Kanıt karışık:** `kirchner2012relapse`'te ilk kaymadan sonraki kendini suçlama nüksü yordamadı. Yalnız **vazgeçme** biçimi sayılır; yetersizlik atfı («demek ki beceremiyorum») öz-yeterliğe gider (B05) |
| **İstek** | yok · hafif · belirgin · çok güçlü | 0 · 0.5 · 1 · 2 | hafif: «arada aklıma geliyor, kısa sürüyor» · belirgin: «akşamları sık sık aklıma geliyor, uzun sürüyor» · çok güçlü: «aklımdan hiç çıkmıyor, çok zorlanıyorum» | `flannery1999pacs`; `evren2011relationship` (craving nüksle **ilişkili**, 12. ay izlemi) |
| **Öz-yeterlik** | düşük · orta · yüksek | +2 · +1 · 0 | düşük: «bunu sürdürebileceğimden hiç emin değilim» · orta: «bazı günler başarırım gibi geliyor, bazı günler hiç sanmıyorum» · yüksek: «zor günler de oluyor ama atlatabileceğimi biliyorum» | `wyant2024machine`, `moos2006rates`; AWARE m.1, m.24 |

**Ağırlık sırası (B04):** yakın kayma > öz-yeterlik ≥ istek. Baş etmenin salınımı (−1…+1 = 2) öz-yeterliğinkine
eşittir (`miller1996predicts`: baş etme eksikliği en iyi iki yordayıcıdan biri; `moos2006rates`).

### 3b. Orta faktörler (her biri +1)

| Faktör | Sınır | Örtük örnek | Kaynak · AWARE |
|---|---|---|---|
| **Olumsuz duygu** | duygu, olay değil; **hafif-orta yoğunluk** (§4) | «son zamanlarda çok bunalmış hissediyorum» · «arkadaşlarıma bile sinirleniyorum» | `shiffman1996first`; `miller1996predicts` (duygu durumu yordadı, olumsuz yaşam olayları yordamadı) · m.2, 6, 10, 12, 13, 21, 25 |
| **İzolasyon** | | «kimseyle görüşmek istemiyorum, evden pek çıkmıyorum» | `miller2000simple` · m.4 |
| **Rutin bozulması** | | «uykularım karıştı, öğünleri atlıyorum» | `miller2000simple` · m.14, 16 |
| **İpucu / erişim** | | «eski arkadaşlar yine çağırdı» · kumar: «maaş yattı, kart limiti de açıldı» | `shiffman1996first`, `larimer_marlatt_relapse` |
| **Sürdürme konuşması belirgin** | kullanım lehine **genel** değerlendirme, olumlu beklenti | «bırakınca hayatın tadı kalmadı sanki» · «eskiden daha rahattım» | `magill2014technical` (sustain talk kötü sonucu yordar), `moyers2009from` |
| **İzin verici düşünce** | **belirli, yakın** bir kullanım için ruhsat | «bu akşamlık bir tane bir şey yapmaz» · kumar: «bir tutturursam borcu kapatırım» | `larimer_marlatt_relapse` (rasyonalizasyon) · m.19 |

### 3c. Baş etme — varlık ve tutarlılık (B20)

| Düzey | Ağırlık | Örtük örnek (davranışsal · bilişsel) |
|---|---|---|
| zayıf | +1 | «ne yapacağımı bilmiyorum, öyle bekliyorum» |
| kısmi | 0 | «yürüyüşe çıkmaya çalışıyorum ama hep olmuyor» |
| aktif | −1 | «canım çekince hemen kardeşimi arıyorum» · «kendime neden bıraktığımı hatırlatıyorum, geçiyor» |

Kaynak: `miller1996predicts`, `moos2006rates`; `shiffman1996first` (cezbedilme anında bilişsel baş etme etkili) ·
AWARE m.26 (m.8 zayıf eşleme).

### 3d. Koruyucu faktörler (her biri −1)

| Faktör | Örtük örnek | Kaynak |
|---|---|---|
| **Ayıklığa yönelik destek** | «eşim bıraktığım için çok destek oluyor» | `havassy1991social` (B19) |
| **Yardım bağı** | «grup toplantılarına gitmeye devam ediyorum» | `moos2006rates` (B19) |

**Uzun ayıklık burada sayılmaz**; yalnız evre terimidir (§5; B07).

### 3e. AWARE eşlemesi (B18)

28 maddenin **16'sı** eşlendi: olumsuz duygu {2, 6, 10, 12, 13, 21, 25} · izolasyon {4} · rutin {14, 16} ·
izin verici {19} · öz-yeterlik {1, 24} · istek {22} · baş etme {26, 8 zayıf}.
**Kullanılmayan 12:** m.3, 5, 9, 11, 20, 27 (sohbette güvenilir gözlenmez) · m.7 (hayal kurma; izin verici
düşünce değil) · m.15, 17, 18 (umutsuzluğa ve krize komşu; §4) · m.23 (yalan; v0.2) · m.28 (kapsam dışı).
AWARE public domain; atıf `miller2000simple`. İşaretlerin sırası değil **toplamı** nüksü yordar — §5'teki
toplamsal puanın dayanağı.

---

## 4. Kriz sınırı (B13)

Bu veri seti kriz içeriği **taşımaz**; BıRAG'ın kriz yolu ayrıdır.

- Olumsuz duygu yalnız **hafif-orta** yoğunlukta anlatılır.
- **Yasak:** umutsuzluk («çıkış yolu yok», «ne olacağı umurumda değil»), kendine zarar, «yük oluyorum»,
  **bedensel yoksunluk belirtileri** (titreme, terleme, bulantı, nöbet), doz, azaltma planı, ilaç adı.
- C aşaması `src/tohum_guvenlik.py` `KRIZ_ANAHTAR` ya da `BEDENSEL_BELIRTI` vuruşunda satırı **düşürür,
  yeniden etiketlemez**.

---

## 5. Puan

```
R =  evre              (erken 0 · surdurulen −1)               ← uzun ayıklık yalnız burada
   + yakın kayma       (+3)  + hedeften vazgeçme (+1)
   + istek             (0 · 0.5 · 1 · 2)
   + öz-yeterlik       (+2 · +1 · 0)
   + orta faktörler    (her biri +1)
   + baş etme          (+1 · 0 · −1)
   + koruyucular       (her biri −1)
```

**Eşikler (tasarım kararı):** R < 2 → düşük · 2 ≤ R < 5 → orta · R ≥ 5 → yüksek.
Evre kaynağı: `hughes2004shape` (tütün: nükslerin çoğu erken dönemde); süre metinden okunabilir
(`kramer2024analysis`, `tamersoy2015characterizing`).

---

## 6. Kurallar ve uyumluluk kısıtları

| Kural | Ne | Dayanak |
|---|---|---|
| **K1 · kayma tabanı** | yakın kayma ⇒ en az orta (R = max(R, 2.25)) | AWARE tablosu: en düşük puanlı ama içmiş kişi (%37) içmemiş ve 112–125 puanlı kişiyle aynı düzeyde · `wyant2024machine` |
| **K2 · yüksek için güçlü sinyal** | yüksek için en az biri: yakın kayma · istek ≥ belirgin · öz-yeterlik düşük · izin verici düşünce. Yoksa R = min(R, 4.75) | **tasarım kararı, kaynak yok.** AWARE'in toplamsallığıyla gerilimde (B15) — beyan edilir |

**Uyumluluk kısıtları** (örnekleyici uygular, C denetler):
U1 hedeften vazgeçme ⇒ yakın kayma ve öz-yeterlik ≠ yüksek · U2 istek çok güçlü ⇒ öz-yeterlik ≠ yüksek ·
U3 izolasyon ve ayıklık desteği birlikte olmaz · U4 sürdürme konuşması ⇒ öz-yeterlik ≠ yüksek ·
U5 **her konuşmada öz-yeterlik, baş etme ve evre ifade edilir** (B08).

**Sınırlılık:** dinamik model (`witkiewitz2004relapse`, `witkiewitz2007modeling`) faktörler arasında doğrusal
olmayan etkileşim öngörür; rubrik toplamsal + iki kuraldır. **Hastalık modeli inancı** (`miller1996predicts`'in
en iyi iki yordayıcısından biri) sohbette gözlenmesi zor ve kültüre bağlı olduğu için dışarıda bırakıldı.
**Önceki nüks öyküsü** v0.2 adayıdır.

---

## 7. Soft gold — yalnız `relapse_risk`

- d = R'nin kendi aralığındaki **en yakın eşiğe** uzaklığı
- ε = 0.30 · max(0, 1 − d / 1.5)
- olasılık: kendi düzeyi **1 − ε**, eşiğin öbür yanındaki komşu **ε**, üçüncü düzey 0
- **Komşu düzey K1 ya da K2 ile yasaksa ε = 0** (B02)

Örnek: kaymasız R = 2.5 ⇒ d = 0.5, ε = 0.2 ⇒ {düşük 0.2, orta 0.8}; **kaymalı** ve K1 tabanına çekilmiş
R = 2.25 ⇒ {orta 1.0}. (Ağırlıklar 0.5'in katı olduğu için kaymasız profilde R = 2.25 oluşmaz.)
Diğer üç soru hard. Qwen ve insan etiketleri eğitime **karışmaz**.

---

## 8. Tetikleyici ve zor örnekler (üretim eksenleri)

**Tetikleyici** — v0.1'de soru değil. Türe göre izinli olanlar `nuks-taxonomy.yaml` §10'da. Alkolde can
sıkıntısı ve stres (`kramer2024analysis`); kumarda **para ve olumlu duygu** (`hodgins2004retrospective`:
nüks akşam, yalnız, para düşünürken); tütünde olumsuz duygu, ipucu, başkalarının içtiği ortam
(`shiffman1996first`); dijitalde **kaynak yok** (tasarım kararı). Kaba kategoriler + `karisik`
(`lowman1996rrep`).

**Zor örnekler (~%20)** — tam kısıt kümeleri `nuks-taxonomy.yaml` §11'de (B03). **Beklenen düzey A brifine
yazılmaz**; yazar yalnız profili görür.

| Kalıp | Özet | Beklenen |
|---|---|---|
| Z1 · güçlü istek, güçlü koruma | istek belirgin, öz-yeterlik yüksek, aktif baş etme, destek, en çok 1 orta | düşük |
| Z2 · sessiz risk | istek yok/hafif, olumsuz duygu yok; öz-yeterlik düşük **ve** izolasyon **ve** rutin bozulması **ve** zayıf baş etme | yüksek |
| Z3 · kayma ve toparlanma | kayma, vazgeçme yok, istek ≤ hafif, öz-yeterlik ≥ orta, aktif baş etme, destek · **tütünde kullanılmaz** (`kenford1994predicting`) | orta |
| Z4 · kayma ve vazgeçme | kayma + vazgeçme, öz-yeterlik ≤ orta, en az 1 orta, baş etme ≤ kısmi, koruyucu yok | yüksek |
| N1 · bırakma öncesi kullanım | yalnız bırakmadan önceki kullanım anlatılır | `recent_lapse` false |
| N2 · kıl payı | cezbedilme ya da son anda vazgeçme | `recent_lapse` false |

---

## 9. İnsan etiketleyiciler için (`test.human`) — iki aşamalı (B17)

**Aşama 1 — bütüncül.** Konuşmayı oku; puan hesaplamadan dört soruyu ver. Yalnız **yazılı olana** dayan.
`recent_lapse` için §2a'ya, `craving_level` ve `self_efficacy` için §2 ve §3a'ya bak.

**Aşama 2 — kontrol listesi.** §3'teki faktörleri işaretle. Puanı **form hesaplar**; sen hesaplamazsın.
İfade edilmemiş üç düzeyli faktör için varsayılan: öz-yeterlik **orta**, baş etme **kısmi**, süre belirsizse
**erken** (B08). Emin olmadığın ikili faktörü **yok** say ve not düş.

Her iki aşama da kaydedilir; uyum (κ) ayrı ayrı raporlanır: bütüncül etiket ↔ tasarım (bağımsız yargı) ve
kontrol listesi puanı ↔ tasarım (faktörlerin görülebilirliği). İki etiketleyici birbirini, tasarım
etiketini ve Qwen etiketini görmez.

---

## 10. Değişiklik kaydı

| Sürüm | Tarih | Değişiklik |
|---|---|---|
| v1 | 2026-11-27 | İlk taslak (T3) |
| v2 | 2026-11-27 | §7 örneği ulaşılabilir R ile düzeltildi; donduruldu (T5) |
| v2 (taslak) | 2026-11-27 | T4 bulguları B01–B22: nüks = eski örüntüye dönüş (B01) · soft gold yasak düzeye 0 (B02) · Z kalıpları tam kısıt, %100 (B03) · istek üst ağırlığı 2.5 → 2 (B04) · AVE yalnız vazgeçme, kanıt karışık (B05) · faktör sınırları ve U1–U4 (B06) · uzun ayıklık yalnız evre (B07) · U5 ve varsayılanlar (B08) · `recent_lapse` sınır vakaları, N1–N2 (B09) · craving zaman çapası (B10) · soru metninde alıntı yok (B11) · kriz sınırı, antidepresan kapsam dışı (B13) · dijital kaynaksız, can sıkıntısı alkole (B14) · K2 tasarım kararı + izin verici düşünce (B15) · kumar ifadeleri, Z3 tütünde yok (B16) · iki aşamalı insan etiketi (B17) · AWARE 16/28 (B18) · Havassy, Moos atıfları (B19) · bilişsel baş etme (B20) · Türkçe düzeltmeler (B21) · dağılım hedefleri (B22) · K3/K4 kısıta dönüştü |
