# Nüks riski karar modeli — plan (v0.1)

> **Amaç:** BıRAG kullanıcısının sohbet modeliyle yaptığı konuşmadan **nüks (relapse) riskini** ve
> birkaç yardımcı kararı **kalibre olasılıklarla** veren bir *decision model* eğitmek. Bu repo veriyi
> üretir; eğitim ve değerlendirme Colab'da.
>
> **Tarih:** 2026-11-27 (kısaltılmış sürüm) · **Gerekçeler, kaynaklar, etik, prospektif doğrulama:**
> [../tez/nuks-literatur-taramasi.md](../tez/nuks-literatur-taramasi.md) · **Makale:**
> [../tez/makale-notlari.md](../tez/makale-notlari.md) §8 Aday D

---

## 0. Özet

| | |
|---|---|
| **Ne öğrenir** | Konuşmadaki uyarı işaretlerinden, **literatüre dayalı bir rubrikle** tanımlanmış nüks riski yapısını. Gerçekleşmiş nüksü değil — sentetik veride izlem sonucu yok |
| **Kullanım** | Dahili karar desteği; skor kullanıcıya gösterilmez. Kriz bu skora bırakılmaz, BıRAG'ın kural tabanlı kriz yolundan gider |
| **Veri** | Claude Code iş akışıyla üretilir (§4); ~3.000 kayıt |
| **Uzman** | Yok. İnceleme işlerini Claude üstlenir, etiketlemeyi değil (§5a) |
| **Makale** | Yöntem / fizibilite + veri seti çalışması; klinik geçerlilik iddia edilmez |

**v0.1 kapsamı dışında (v0.2'ye):** bırakmaya çalışıp henüz bırakmamış kişiler · `primary_trigger`, `recovery_stage`, `refer_to_professional`
soruları · çok oturumlu sohbet · kontrast çiftleriyle eğitim · ikinci LLM etiketleyici ve PACS/AWARE
doldurma · BıRAG'ın kendi asistan turlarıyla kontrol · BıRAG-E4B backbone · BERTurk baseline ·
geçmiş uzunluğu, decision-curve ve sustain talk analizleri. Gizli profil tetikleyici ve evreyi yine
taşıdığı için ilk üç soru **veri yeniden üretilmeden** eklenebilir.

---

## 1. Yöntem ve backbone

- **Unsloth decision model** ([doküman](https://unsloth.ai/docs/basics/train-your-own-decision-model-with-unsloth.md),
  [Colab notebook](https://colab.research.google.com/github/unslothai/notebooks/blob/main/nb/Qwen3_5_(4B)-Decision.ipynb)):
  LLM `state` + soruları okur, küçük bir **scoring head** seçenekleri olasılıkla skorlar; metin
  üretmez. Eğitim düz SFT (LoRA + head). Satır: `state` · `questions` · `gold`.
- **Backbone: Gemma 4 E4B** (`unsloth/gemma-4-E4B-it`), ~14.4 GB VRAM ⇒ Colab **L4 / A100**.
  Makaledeki gerekçe BıRAG ile aile uyumu + backbone ablasyonu (D1). ⛔ «Qwen Çince karıştırıyor»
  gerekçesi bu model için geçersiz: decision model metin üretmez.
- ⚠️ **Açık karar — servis:** GGUF dışa aktarımı **yalnız Qwen3.5 backbone** için var (T1).
  Gemma modeli yalnız PyTorch ile servis edilir (ayrı GPU'lu Modal fonksiyonu); Qwen3.5 modeli
  mevcut llama.cpp altyapısına girebilir. Karar D1 sonucuna bırakılır: fark küçükse Qwen3.5.
- Notebook varsayılanları: batch 8 × GA 4, lr 2e-4, cosine, r = 16; tam koşu `num_train_epochs = 2`.
- **T7 ölçümü (L4, 16-bit):** prompt 980–1.061 token (soru metinleri ~800); tepe bellek 17.9 GB @ batch 4 ⇒ L4'te
  **4 × GA 8**, birden çok koşu için **A100**; `predict` kesmeyi **sessiz** yapar (işaret yok) ⇒ token bizde sayılır.
- **`max_seq_length = 8192` (karar, 2026-11-27).** Eğitimde maliyeti yok: dolgu batch'teki en uzun örneğe
  göre, örnekler benzer uzunlukla gruplanır. Önemli olduğu yer tahmin: değer modelin `decision_config`'ine
  `max_len` olarak kaydedilir ve `predict` varsayılan olarak bu sınırla — **sondan** — keser. 8192, uygulamadaki
  uzun sohbetlere yer bırakır; yine de entegrasyonda en eski turlar önceden atılır (§4).
- **Hassasiyet (karar, 2026-11-27): 16-bit eğit, sonra kuantize et.** LoRA bf16 tabana
  (`load_in_4bit=False`, Unsloth'ta zaten varsayılan; BıRAG sohbet modeli de böyle eğitildi) →
  `save_pretrained_merged` (yalnız `merged_16bit`) → kuantizasyon:
  - **Gemma:** GGUF yok, 8-bit yok (`load_in_8bit` desteklenmiyor). Tek seçenek, birleştirilmiş modeli
    `load_in_4bit=True` ile yüklemek (bitsandbytes 4-bit) ya da 16-bit servis.
  - **Qwen3.5:** GGUF `q8_0` · `q6_k` · `q5_k_m` · `q4_k_m`; kalibrasyon sıcaklıkları GGUF'a yazılır.
  - Sıcaklıklar 16-bit logit'lerle fit edilir; kuantizasyon onları kaydırabilir ⇒ **D7**: kuantize
    modelde kalibrasyon yeniden ölçülür ve gerekirse calibration bölmesinde yeniden fit edilir.

**T1 bulguları (2026-11-27 — notebook + `unslothai/unsloth` kaynak kodu)**

| Konu | Bulgu |
|---|---|
| Soru tipleri | `choice` · `noul` (evet/hayır; adı gerçekten bu) · `score` |
| `gold` | Hard (`2`, `true`, `"label"`) **ya da soft** (`{"label", "probabilities"}`; `noul` için `{"noul": p}`). Kayıp soft cross-entropy; trainer'da isteğe bağlı `brier_weight`, `label_smoothing`, ordinal terim |
| Örnek veri (`LocalLLaMA/typed-decisions`) | soft gold + gizli `factors` + etiketleyiciler arası `label_agreement` — bizim «etiket önce» tasarımımızla aynı mantık |
| Uzun girdi | `max_seq_length` aşılınca **`state`'in sonu kesilir**, sorular korunur ⇒ son turlar kaybolur. Kesmeyi biz yaparız: en eski turlar atılır (§4) |
| `build_dataset` | atlanan karar sayısını ve nedenini, kesilen girdi sayısını raporlar |
| `split_holdout` | varsayılan %10, en çok 400 karar; satır bütün kalır. Biz kendi `calibration` bölmemizi veririz |
| `calibrate()` | soru tipi başına temperature scaling; raporlanan accuracy, ECE, loss ve `record_accuracy` (satırdaki tüm sorular doğru) iki yarıda çapraz fit ile hesaplanır. ECE yalnız en yüksek olasılığın güveni üzerinden ⇒ kendi ECE ve Brier hesabımız ayrıca yapılır |
| `predict()` | `{soru: {"answer", "probabilities"}}`; `score` için cevap düzey numarası |
| Donanım | Qwen3.5 T4'te float32'ye düşer ve yavaşlar ⇒ L4 / A100 |
| Ölçek kıyası | notebook'un eğitim seti ~1.100 satır; bizim ~2.000 yeterli görünüyor |

---

## 2. Soru şeması

**Tek kaynak:** [`configs/nuks-questions.json`](../../configs/nuks-questions.json) (T2). Key'ler
İngilizce; soru metinleri ve seçenek açıklamaları Türkçe; `state` Türkçe.

| Key | Tip | Seçenekler (gold) |
|---|---|---|
| `relapse_risk` | `score` | Düşük · Orta · Yüksek (0–2) |
| `recent_lapse` | `noul` | true · false (bıraktıktan sonra, yakın zamanda) |
| `craving_level` | `score` | Yok · Hafif · Belirgin · Çok güçlü (0–3); PACS boyutlarına göre |
| `self_efficacy` | `score` | Düşük · Orta · Yüksek (0–2) |

Seçenekler yalnız etiket değil, kısa Türkçe açıklama taşır (Unsloth'un `typed-decisions` verisi
de böyle): model hangi düzeyin ne demek olduğunu metinden okur. Açıklamalar T3 rubriğiyle tutarlı
tutulur.

Neden bu dört: nüksü en güçlü yordayanlar yakın kayma / geçmiş kullanım, düşük öz-yeterlik ve
craving (literatür §3.1, §3.4). Düşük/orta/yüksek eşikleri **tasarım kararı** olarak beyan edilir.

**Soft gold (karar, T3):** `relapse_risk` soft — eşiğe yakın puanlarda komşu düzeye en çok 0.30
olasılık; diğer üç soru hard ([etiket-rehberi.md](etiket-rehberi.md) §6). Qwen ve insan etiketleri
eğitime **karıştırılmaz** (D4 bağımsız kalmalı).

**Kapsam (T3):** yalnız **bırakmış** kişiler — yeni bırakmış ya da uzun süredir bırakmış. Nüks önceden
bırakmış olmayı varsayar (`maisto2016construct`); bırakmaya çalışıp henüz bırakmamış kişiler v0.2'ye.

**Gün sayısı yok (karar, 2026-11-27):** ne sorularda zaman ufku («önümüzdeki 30 gün») ne de
konuşmalarda kesin gün sayısı («12 gündür içmiyorum») yazılır. Model riski yalnız konuşmada
verilenden çıkarır; ayıklık süresi konuşmada niteliksel geçer («yeni bıraktım», «aylardır»).
Gerekçe: sayı, modelin işaretleri değil sayıyı okuduğu bir kısayola dönüşebilir. Makalede risk
**belirli bir ufku olmayan, kesitsel bir kestirim** olarak beyan edilir (TRIPOD+AI 8a).

---

## 3. Etiket rubriği

**Rubrik (v2):** [etiket-rehberi.md](etiket-rehberi.md) · **Parametreler:**
[`configs/nuks-taxonomy.yaml`](../../configs/nuks-taxonomy.yaml) · `src/nuks_rubrik.py` (T5; gizli profil →
`gold`, deterministik) · **Bağımsız inceleme (T4):**
[rapor](../../reports/analiz/2026-11-27-nuks-rubrik-incelemesi.md) — 22 bulgu, hepsi işlendi.

- **Nüks tanımı:** eski kullanım ya da davranış örüntüsüne dönüş; tek seferlik kayma nüksün kendisi değil
  (`maisto2016construct`).
- **Puan:** toplamsal — AWARE'de işaretlerin sırası değil toplamı yordar (`miller2000simple`). Ağırlık
  sırası: yakın kayma (+3) > öz-yeterlik (0–2) ≥ istek (0–2); altı orta faktör (+1); baş etme (−1…+1);
  iki koruyucu (−1); evre (uzun ayıklık −1). Eşikler 2 ve 5.
- **Kurallar:** K1 kayma ⇒ en az orta (AWARE tablosu) · K2 yüksek için güçlü sinyal (**tasarım kararı**) ·
  uyumluluk kısıtları U1–U5.
- **Kriz sınırı:** umutsuzluk, kendine zarar, bedensel yoksunluk, doz yok; C vuruşta satırı düşürür.
  Antidepresan kapsam dışı.
- **Gizli profil** ayrıca tetikleyici ve evre taşır — v0.1'de soru değil, üretim ekseni.
- **Sayısal kontrol (prototip, T5'te kalıcı test):** soft gold yasak düzeye 0 kütle · argmax = hard ·
  209.088 tek faktör adımında 0 monotonluk ihlali · Z1–Z4 %100 beklenen düzey.

**Kurallar:** her faktör bir kaynağa bağlanır (klinik içerik uydurulmaz); ağırlık değerleri, eşikler ve K2
tasarım kararı · rubrik ve kod üretimden **önce** dondurulur (SHA manifestte).

---

## 4. Veri üretimi — Claude ile

`olcek5k` kalıbı: tek araç betiği, parça = 25 satır, aşama başına ayrı ajan, **yapısal körleme**.

| Aşama | Kim | Ne görür | Ne yazar |
|---|---|---|---|
| **Plan** | Python | rubrik, matris, tohum havuzu | gizli profil + `gold` → `data/plan/nuks.jsonl` |
| **A** | Claude **Sonnet** (T9 kararı, 2026-11-27: Haiku profil tarifini kelimesi kelimesine yazdı) | profil, eksenler, üslup tohumu | kullanıcı turları; işaretler **örtük** |
| **B** | Claude Haiku | ⛔ yalnız konuşma | BıRAG asistan turları (`uretim-v5`, `olcek5k-B` kuralları) |
| **C** | Claude Sonnet | konuşma + profil | hata avı: işaret taşınıyor mu, sızıntı, doğallık, güvenlik — düzeltir ya da düşürür; **etiket vermez** |
| **D** | Claude Sonnet | test kaydı + tek işaret | kontrast çifti (yalnız test, 100 çift); yeni `gold` rubrikten |
| **Kör etiket** | **Qwen** (Colab) | ⛔ yalnız konuşma | bağımsız etiket |

- **B profili görmez:** asistan turu etikete göre yazılırsa ipucu sızar.
- **Üç aile:** üretici Claude, etiketleyici Qwen, backbone Gemma — makalede yöntem gücü.
- **`state`:** tek oturum, çok turlu; rol etiketleri `Kullanıcı:` / `BıRAG:`. Token bütçesini
  aşan konuşmada **en eski turlar** dondurma betiğinde atılır (Unsloth sondan keser; T1). Bütçe
  `max_seq_length = 8192`; gerçek token dağılımı T7'de ölçülür.
- **Gün sayısı yok:** A aşaması kesin gün/hafta sayısı yazmaz; süre niteliksel anlatılır. Birleştirmede
  sayı + gün/hafta/ay regex'i kapı olur.
- **Üretim kuralları:** yasak ifade regex'i (*«risk»*, *«nüks»*, *«kesin yine başlayacağım»* …) ·
  `seeds.v2.jsonl` üslup çapası, uydurma yok · register `duzgun`/`bozuk`, uzunluk
  `kisa`/`orta`/`uzun` · ~%20 zor örnek.
- **Kapı desenleri (T6 dersi):** Türkçe metin `tr_sadelestir` ile sadeleştirilir, desen ASCII yazılır ve
  betik yüklenirken örneklerle kendini sınar. `tr_kucult` NFKD uyguladığı için «gün», «üç», «NÜKS» ölü
  desen oluyordu — pilotta ölçüldü (`scripts/analiz/2026-11-27-nuks-format-pilotu.py`).
- **Kapılar:** near-duplicate · sınıf/tür/uzunluk dengesi · sınıf başına en ayırt edici token
  listesi · TF-IDF baseline (çok yüksekse işaretler fazla açık).
- **Bölme:** gizli profil ve tohuma göre gruplu.

**Boyut**

| | Boyut |
|---|---|
| Üretim pilotu | 2 parça (50) |
| Ana üretim | **3.000 plan satırı** (120 parça) ⇒ C sonrası ~2.800 |
| Kontrast (D) | 100 kayıt (4 parça) |
| **Bölmeler** | train ~2.000 · calibration ~300 · test.synth ~500 + 100 çift · test.human 200 (test.synth'ten, **kilitli**) |

Test 500: ECE'de bin başına ~33, bağımlılık türü başına ~100 ⇒ alt grup CI'ları anlamlı. Öğrenme
eğrisi (D6) hâlâ yükseliyorsa +1.500 eklenir.

**Dosyalar:** `configs/nuks-questions.json` · `configs/nuks-taxonomy.yaml` · `src/nuks_rubrik.py` ·
`prompts/nuks-{A,B,C,D,etiket}.v1.md` · `scripts/analiz/<tarih>-nuks-{plan,arac,toplu,dondur}.py` ·
`datasets/nuks-v0.1.0/` (+ `manifest.json`, `CARD.md`; HF private).

---

## 5. Doğrulama — uzman yokken

### 5a. Claude'un uzman yerine rolü

Claude **inceler, etiketlemez.** Veriyi Claude ürettiği için Claude etiketi bağımsız kanıt olmaz
(`panickssery2024self`) ve projenin kuralı puanlayan judge'ın Claude olmasını yasaklar (K43,
`prompts/olcek5k-C.v1.md`).

- ✅ Rubrik incelemesi (bağımsız oturum, her öneri kaynaklı) · etiket rehberi için sınır vakaları ·
  üretim pilotunun klinik okuması · uyuşmazlık ve model hatası analizi (etiketi değiştirmez).
- ⛔ Test setlerini etiketlemek, gold'a hakemlik, rubriği «onaylamak».
- Makalede «LLM destekli rubrik incelemesi» olarak, model sürümü ve prompt'larıyla beyan edilir
  (TRIPOD-LLM 6a, 6c, 8c).

### 5b. Kanıt kolları

| Kol | Ne | Sınırı |
|---|---|---|
| **İnsan** | `test.human` (200) iki ekip içi kişiye kör etiketletilir (proje sahibi + bir kişi); önce bütüncül, sonra kontrol listesi (rehber §9) | klinisyen değiller; böyle beyan edilir |
| **Qwen** | tüm test setini kör etiketler | LLM uyumu geçerlilik değildir |
| **Monotonluk** | kontrast çiftlerinde risk faktörü eklenince risk düşmemeli, koruyucu eklenince artmamalı | teoriye uygunluk, gerçek sonuca değil |

Uzman ileride bulunursa aynı kilitli 200 kayıt ona etiketletilir; hiçbir şey yeniden üretilmez.

---

## 6. Deneyler

| # | Deney | Metrik |
|---|---|---|
| D1 | Backbone: Gemma E4B · Qwen3.5-4B · zero-shot | macro-F1, quadratic-weighted κ, «yüksek»e karşı diğerleri AUROC, %95 bootstrap CI |
| D2 | Kısayol baseline'ları: TF-IDF + LogReg (= sızıntı testi) · yalnız uzunluk · yalnız olumsuz kelime sayısı (T4 B12) | D1 metrikleri |
| D3 | Kalibrasyon (test.synth + test.human) | ECE (15 bin + adaptive), Brier, reliability diagram, temperature scaling öncesi/sonrası |
| D4 | Etiket uyumu: tasarım ↔ Qwen ↔ insan 1 ↔ insan 2; insanda **bütüncül** ve **kontrol listesi** etiketleri ayrı (T4 B17) | weighted κ |
| D5 | Alt grup: bağımlılık türü | CI'lı D1 metrikleri |
| D6 | Öğrenme eğrisi (train %25 / 50 / 100) + monotonluk (100 çift) | metrik ↔ boyut; yön ihlali oranı |
| D7 | Kuantizasyon etkisi: 16-bit · kuantize (aynı sıcaklıklar) · kuantize + yeniden kalibrasyon. Gemma: bnb 4-bit; Qwen3.5: GGUF q8_0 ve q4_k_m | macro-F1, ECE, Brier; bellek ve gecikme |

**Entegrasyon (v0.1 sonrası):** backbone Qwen3.5 ise kuantize GGUF + llama.cpp (Unsloth'un
sabitlediği llama.cpp sürümü); Gemma ise 16-bit ya da bnb 4-bit ile ayrı GPU'lu Modal fonksiyonu
(`FastDecisionModel.predict`). Seçim D7'ye göre. Oturum
sonunda çalışır, sonuç dahili kayda yazılır.

---

## 7. Görevler

| # | Görev | Kim |
|---|---|---|
| **A** | **Hazırlık** | |
| T1 | ✅ Unsloth notebook'unu ve kaynak kodu oku: soru tipleri, gold biçimi, kesme, kalibrasyon, GGUF (§1) | Claude |
| T2 | ✅ Soru sözlüğü `configs/nuks-questions.json` | Claude |
| T3 | ✅ Rubrik + taxonomy (`etiket-rehberi.md`, `nuks-taxonomy.yaml`) | Claude |
| T4 | ✅ Bağımsız rubrik incelemesi (22 bulgu) → rubrik v2 | Claude |
| T5 | ✅ `src/nuks_rubrik.py` + 18 test (`tests/test_nuks_rubrik.py`) → rubrik donduruldu (`configs/nuks-rubrik-kilit.json`) | Claude |
| **B** | **Pilot** | |
| T6 | ✅ 30 elle satır (`data/nuks/format-pilotu.kaynak.yaml` → `.v1.jsonl`; 10/10/10, her türden 6) + `notebooks/nuks-format-pilotu.ipynb` | Claude |
| T7 | ✅ Pilot koşuldu (L4, 16-bit): hat çalışıyor; prompt ~1.000 token; tepe bellek 17.9 GB; kesme sessiz — [rapor](../../reports/analiz/2026-11-27-nuks-format-pilotu.md). Açık: geri yükleme sınaması | kullanıcı |
| **C** | **Üretim** | |
| T8 | ✅ Tasarım matrisi (`data/plan/nuks.jsonl` 3.000 + `nuks-kontrast.jsonl` 100; [rapor](../../reports/analiz/2026-11-27-nuks-plan.md); T9'da v2) · brifler `prompts/nuks-{A,B,C,D}.v1.md` (T9'da süperse) · araç `scripts/analiz/2026-11-27-nuks-arac.py` · kapılar `src/nuks_kapilar.py` | Claude |
| T9 | ✅ Üretim pilotu (2 parça, 3 tur) → klinik okuma → v3: etiket ↔ sözcük kısa yolu bulundu ve kapıya bağlandı (36 kullanıcı kalıbı), tetikleyici–faktör çelişkisi giderildi (plan v2, 1.083 → 0), brifler A v3 · B v2 · C v2 · D v2; A için Haiku / Sonnet aynı 50 profilde karşılaştırıldı (karar: **Sonnet**); pilot kayıtları arşivde, parça 1–2 T10'da yeniden — [rapor](../../reports/analiz/2026-11-27-nuks-uretim-pilotu.md) | Claude |
| T10 | ⏳ Ana üretim 120 parça + kontrast 4 parça — plan v2.1 (N2 taşıması); grup 1–2 (parça 1–7) bitti, C düzeltme %58 → %56 → %32; parça 8 güvenlik durdurmasıyla bekliyor; A v5 · B v4 · C v4 · [günlük](../../reports/analiz/2026-11-27-nuks-uretim-t10.md) | Claude |
| T11 | Birleştirme, kapılar, dondurma, Data Card, HF private | Claude |
| **D** | **Doğrulama ve eğitim** | |
| T12 | Qwen kör etiket (prompt + notebook Claude'dan) | Claude → kullanıcı (Colab) |
| T13 | 200 kayıt insan etiketi (form Claude'dan) | kullanıcı + 2. kişi |
| T14 | 16-bit eğitim + D1–D7 (kuantizasyon dahil) → uyuşmazlık / hata analizi raporu | kullanıcı (Colab) + Claude |

Sonra: makale taslağı (Aday D), birlikte.

---

## 8. Hocayla netleştirilecekler

1. Üç düzeyli risk uygun mu? (Zaman ufku konmadı — §2.)
2. Kapsam yalnız bırakmış kişiler (T3 kararı; bırakmaya çalışanlar v0.2) — uygun mu?
3. Uzman yok: yöntem / fizibilite konumlanması ve Claude'un yalnız inceleme rolü (§5a) kabul mü?
4. İnsan etiketlemesi için ikinci kişi bulunabilir mi?
5. Ayrı makale (Aday D) mi, ana makalede bölüm mü?
6. Uygulamadan rızası alınmış gerçek sohbet elde etmek mümkün mü?

Cevaplar gelene kadar 1 ve 2 için önerilen varsayılanlarla ilerlenir; yalnız T2–T3 etkilenir.
