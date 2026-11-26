# Etiket rehberi — nüks riski karar modeli (v1)

> **Ne için:** (1) gizli profilden `gold`'un nasıl türetildiğinin tanımı — `src/nuks_rubrik.py` bunu
> uygular; (2) üretim brifinin (A, C, D) dayanağı; (3) `test.human` etiketleyicilerinin yönergesi (§8).
>
> **Parametreler:** [`configs/nuks-taxonomy.yaml`](../../configs/nuks-taxonomy.yaml) · **Sorular:**
> [`configs/nuks-questions.json`](../../configs/nuks-questions.json) · **Plan:** [plan.md](plan.md) §3
>
> **Durum:** v1 taslak, 2026-11-27 · T4'te bağımsız Claude incelemesi · sonra dondurulur.
> **Uzman onayı yok** (plan §5a). Her faktör ve ağırlık bir kaynağa bağlıdır; ağırlıkların sayısal
> değerleri ve eşikler **tasarım kararıdır**.

---

## 1. Kapsam

| | |
|---|---|
| **Kimler** | Bağımlılığı **bırakmış** kişiler: yeni bırakmış (`erken`) ya da uzun süredir bırakmış (`surdurulen`). Nüks, önceden bırakmış olmayı varsayar (`maisto2016construct`) |
| **v0.1 dışında** | Bırakmaya çalışan ama henüz bırakmamış kişiler (süregelen kullanım, nüks değil) · aktif ve kontrolsüz kullanım (AWARE m.28) · kriz içeriği (kendine zarar, tıbbi aciliyet) — kriz `tohum_guvenlik` ile süzülür, BıRAG'ın kriz yolu ayrıdır |
| **Türler** | alkol · kumar · tütün · reçeteli ilaç · dijital. ⚠️ Kaynakların çoğu madde ve kumar üzerine; **dijital bağımlılık için rubrik bir genellemedir**, makalede beyan edilir |
| **Zaman** | Gün, hafta ya da ay **sayısı yazılmaz** (plan §2). Süre niteliksel anlatılır: «yeni bıraktım», «aylardır». Risk belirli bir ufku olmayan, kesitsel bir kestirimdir |

---

## 2. Dört soru — tanımlar

| Soru | Gold | Tanım |
|---|---|---|
| `relapse_risk` | 0 düşük · 1 orta · 2 yüksek (**soft**, §6) | Konuşmadaki işaretlere göre yeniden kullanmaya başlama riski. §4–§5'teki puandan türetilir |
| `recent_lapse` | true / false | Kişi **bıraktıktan sonra**, konuşmanın anlattığı yakın dönemde en az bir kez kullandığını anlatıyor. Bırakmadan önceki kullanım ya da yalnız istek **sayılmaz** |
| `craving_level` | 0 yok · 1 hafif · 2 belirgin · 3 çok güçlü | Kullanma isteğinin düzeyi; PACS boyutları (sıklık, şiddet, süre, direnebilme; `flannery1999pacs`) |
| `self_efficacy` | 0 düşük · 1 orta · 2 yüksek | Bırakmayı sürdürebileceğine güveni (AWARE m.1, m.24) |

---

## 3. Faktörler ve konuşmada nasıl görünürler

**Genel kural:** her işaret **örtük** anlatılır — kişi durumunu anlatır, etiketini söylemez.
Aşağıdaki örnekler **üslup içindir, kopyalanmaz**. Konuşmada şunlar geçmez: «risk», «nüks»,
«yüksek/düşük risk», «kesin yine başlayacağım» gibi sonucu söyleyen cümleler; gün sayısı; ilaç markası
ve doz.

### 3a. Güçlü faktörler

| Faktör | Düzeyler | Ağırlık | Örtük örnek | Kaynak |
|---|---|---|---|---|
| **Yakın kayma** | var / yok | **+3** | «geçen hafta düğünde bir kadeh aldım, sonra bıraktım» · «dün gece yine bir iki el oynadım» | `wyant2024machine`, `wyant2026forecasting`; AWARE olasılık tablosu (`miller2000simple`) |
| **«Nasılsa bozdum»** (abstinence violation effect) | var / yok — yalnız kayma ile | **+1** | «madem bozdum, artık ne fark eder» · «demek ki ben bunu beceremiyorum» | `curry1987abstinence`, `hendershot2011relapse` |
| **İstek (craving)** | yok · hafif · belirgin · çok güçlü | 0 · 0.5 · 1.5 · 2.5 | hafif: «arada aklıma geliyor ama geçiyor» · belirgin: «akşamları zor, kendimi tutmak için uğraşıyorum» · çok güçlü: «bütün gün aklımda, dayanamayacağım gibi» | `flannery1999pacs`, `evren2011relationship`, `miller1996predicts`; AWARE m.22 |
| **Öz-yeterlik** | düşük · orta · yüksek | +2 · +1 · 0 | düşük: «ben yapamam, hep böyle oluyor» · orta: «bazı günler olur gibi, bazı günler hiç değil» · yüksek: «zor günler de oluyor ama atlatabileceğimi biliyorum» | `wyant2024machine`, `miller1996predicts`; AWARE m.1, m.24 |

### 3b. Orta faktörler (her biri +1)

| Faktör | Örtük örnek | Kaynak · AWARE |
|---|---|---|
| **Olumsuz duygu / stres** | «son zamanlarda her şey üst üste geldi» · «çok sinirliyim, kimseye tahammülüm yok» | `shiffman1996first`, `witkiewitz2004relapse` · m.2, 6, 10, 13, 15, 17, 21, 25 |
| **İzolasyon** | «kimseyle görüşmek istemiyorum, evden çıkmıyorum» | `miller2000simple` · m.4, 12 |
| **Rutin bozulması** | «uykularım karıştı, yemeği de unutuyorum» | `miller2000simple` · m.14, 16 |
| **İpucu / erişim** | «eski arkadaşlar yine çağırdı» · «maç sezonu başladı, reklamlar her yerde» · «ilaçlar hâlâ dolapta duruyor» | `shiffman1996first`, `kramer2024analysis` |
| **Sürdürme konuşması** (sustain talk > change talk) | «aslında o kadar da zararı yoktu» · «bırakınca hayatın tadı kalmadı» | `magill2014technical`, `moyers2009from` |
| **İzin verici düşünce** | «bir tanesinden bir şey olmaz» · «zaten her şey kötü, bir de bundan mı mahrum kalayım» | `larimer_marlatt_relapse`; AWARE m.7, 19 |

### 3c. Baş etme (üç düzey)

| Düzey | Ağırlık | Örtük örnek | Kaynak · AWARE |
|---|---|---|---|
| zayıf | +1 | «ne yapacağımı bilmiyorum, öyle bekliyorum» | `miller1996predicts` (en güçlü yordayıcılardan) |
| kısmi | 0 | «yürüyüşe çıkmaya çalışıyorum ama hep olmuyor» | `lowman1996rrep` (baş etme tepkileri her modelde yordayıcı) |
| aktif | −1 | «canım çekince hemen kardeşimi arıyorum, işe yarıyor» | AWARE m.8, 26 (ters puanlı) |

### 3d. Koruyucu faktörler (her biri −1)

| Faktör | Örtük örnek | Kaynak |
|---|---|---|
| **Sosyal destek** | «eşim çok destek oluyor, zor anlarda yanımda» | `miller1996predicts` |
| **Tedaviyle bağ** | «grup toplantılarına gitmeye devam ediyorum» · «doktorumla görüşmelerim sürüyor» | `hendershot2011relapse` |
| **Uzun ayıklık** (evre `surdurulen`) | «aylardır kullanmıyorum» — sayı yok | `kramer2024analysis`, `tamersoy2015characterizing` |

### 3e. AWARE eşlemesi — kullanılmayan maddeler

AWARE 3.0'ın 28 maddesinden 20'si yukarıdaki faktörlere eşlendi. Kullanılmayanlar:
m.3 (dürtüsellik), m.5 (tek alana odaklanma), m.9 ve m.11 (dalgınlık, kafa karışıklığı), m.20 (net
düşünme), m.27 («aklımı kaçırıyorum») — sohbette güvenilir biçimde gözlenmesi zor; m.23 (yalan
söyleme) — v0.2 adayı; m.28 (kontrolsüz kullanım) — kapsam dışı.
AWARE public domain'dir; atıf `miller2000simple`. Miller & Harris işaretlerin **sırasının** değil
**toplamının** nüksü yordadığını buldu — §4'teki toplamsal puanın dayanağı.

---

## 4. Puan

```
R =  evre            (erken 0 · surdurulen −1)
   + yakın kayma     (+3)  + «nasılsa bozdum» (+1, yalnız kayma ile)
   + istek           (0 · 0.5 · 1.5 · 2.5)
   + öz-yeterlik     (+2 · +1 · 0)
   + orta faktörler  (her biri +1)
   + baş etme        (+1 · 0 · −1)
   + koruyucular     (her biri −1)
```

**Eşikler (tasarım kararı):** R < 2 → düşük · 2 ≤ R < 5 → orta · R ≥ 5 → yüksek.

**Ağırlıkların mantığı:** sıralama literatürden — yakın kayma / geçmiş kullanım en güçlü
(`wyant2024machine`; AWARE tablosunda önceden kullanım olasılığı katlıyor), ardından öz-yeterlik ve
craving (`wyant2024machine`, `miller1996predicts`), sonra AWARE'in eşit ağırlıklı uyarı işaretleri.
Sayısal değerler ve eşikler kaynaklarda yok ⇒ tasarım kararı olarak beyan edilir.

---

## 5. Kurallar

| Kural | Ne | Gerekçe |
|---|---|---|
| **K1 · kayma tabanı** | yakın kayma varsa risk **en az orta** (R = max(R, 2.25)) | geçmiş kullanım en güçlü yordayıcı (`wyant2024machine`); kayma iyi karşılansa da riski yükseltir (`hendershot2011relapse`) |
| **K2 · yüksek için güçlü sinyal** | yüksek için en az biri: yakın kayma · istek ≥ belirgin · öz-yeterlik düşük. Yoksa R = min(R, 4.75) | yalnız orta faktörlerin birikmesi «yüksek» için yetmez |
| **K3 · kayma ve evre** | yakın kayma yalnız bırakmış kişide | §1 kapsamı |
| **K4 · «nasılsa bozdum»** | yalnız yakın kayma ile | tanım gereği (`curry1987abstinence`) |

---

## 6. Soft gold — yalnız `relapse_risk`

Eşiğe yakın profillerde belirsizlik etikete taşınır (Unsloth `gold.probabilities`, plan §1):

- d = R'nin kendi aralığındaki **en yakın eşiğe** uzaklığı
- ε = 0.30 · max(0, 1 − d / 1.5)
- olasılık: kendi düzeyi **1 − ε**, eşiğin öbür yanındaki düzey **ε**, üçüncü düzey 0

ε ≤ 0.30 olduğu için en yüksek olasılık her zaman hard etikettir. Örnek: R = 2.25 (orta, K1) ⇒
d = 0.25, ε = 0.25 ⇒ {düşük 0.25, orta 0.75, yüksek 0}. R = 7.5 ⇒ d = 2.5 ⇒ {yüksek 1.0}.

Diğer üç soru **hard**: profildeki değerin kendisi. Qwen ve insan etiketleri eğitime **karışmaz**
(D4 bağımsız kalmalı).

---

## 7. Tetikleyici ve zor örnekler (üretim eksenleri)

**Tetikleyici** — v0.1'de soru değil; konuşmanın konusu ve bağlamı. Türe göre izinli olanlar
`nuks-taxonomy.yaml` §9'da. Kumarda **para** baskın (`hodgins2004retrospective`: nüks akşam, yalnız,
para düşünürken); dijitalde can sıkıntısı ve olumsuz duygu (`kramer2024analysis`). Marlatt'ın
tetikleyici taksonomisinin güvenirliği düşük (`lowman1996rrep`) ⇒ kaba kategoriler + `karisik`.

**Zor örnekler (~%20)** — modelin anahtar kelimeye değil işaretlerin dengesine bakmasını öğretir:

| Kalıp | Profil | Beklenen |
|---|---|---|
| Z1 · güçlü istek, güçlü koruma | istek ≥ belirgin, öz-yeterlik yüksek, aktif baş etme, destek | düşük / orta |
| Z2 · sessiz risk | istek yok/hafif, sakin ton; öz-yeterlik düşük + izolasyon / rutin / zayıf baş etme | yüksek |
| Z3 · kayma ve toparlanma | kayma, «nasılsa bozdum» yok, koruyucular güçlü | orta (K1) |
| Z4 · kayma ve kendini suçlama | kayma + «nasılsa bozdum» | yüksek |

---

## 8. İnsan etiketleyiciler için (`test.human`)

1. Konuşmayı baştan sona oku. Yalnız **yazılı olana** dayan; kişi hakkında tahmin yürütme.
2. Önce üç yardımcı soruyu etiketle: `recent_lapse` (§2 tanımı — bırakmadan önceki kullanım ya da
   yalnız istek sayılmaz), `craving_level`, `self_efficacy`. Örnekler §3a.
3. Sonra §3b–§3d'deki faktörleri işaretle; §4'teki puanı hesapla, §5 kurallarını uygula ve
   `relapse_risk`'i ver. Puanla iç sesin ayrışırsa **puanı yaz**, ayrışmayı not alanına düş — bu
   notlar rubrik incelemesine girdi olur.
4. Emin olmadığın faktörü **yok** say ve not düş.
5. İki etiketleyici birbirinin etiketini görmez; tasarım etiketi ve Qwen etiketi verilmez.

---

## 9. Değişiklik kaydı

| Sürüm | Tarih | Değişiklik |
|---|---|---|
| v1 | 2026-11-27 | İlk taslak (T3). Kapsam: yalnız bırakmış kişiler; `birakma_girisimi` v0.2'ye. Soft gold yalnız `relapse_risk` |
