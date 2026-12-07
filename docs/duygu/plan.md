# Duygu analizi ajanı — plan (v0.1)

> **Amaç:** BıRAG kullanıcısının her mesajını `pozitif` · `notr` · `negatif` olarak sınıflayan, olasılık
> veren, hızlı bir model. Ruh hali takibinin (mood tracking) girdisi. Çoklu ajan yapısındaki **duygu
> analizi ajanı** (öneri formu İP4, s.12–13, Şekil 3).
>
> **Tarih:** 2026-11-29 · **Etiket tanımı:** [etiket-rehberi.md](etiket-rehberi.md) · **Aynı düzendeki
> ajanlar:** sohbet [API.md](../../deploy/modal/API.md), nüks [NUKS-API.md](../../deploy/modal/NUKS-API.md)

---

## 0. Özet

| | |
|---|---|
| **Ne yapar** | Tek kullanıcı mesajı → etiket + üç sınıfın olasılığı |
| **Kullanım** | Koordinatör her kullanıcı mesajında çağırır. Ruh hali eğilimi (oturum giriş/çıkış, günlük, haftalık) backend'de bu sonuçların toplanmasıyla çıkar; model ayrıca bir şey yapmaz |
| **Model** | BERTurk ince ayar (`dbmdz/bert-base-turkish-cased`, `schweter2020berturk`), 3 sınıflı sınıflandırma başlığı |
| **Veri** | BıRAG sohbet verisi + nüks sohbetlerindeki kullanıcı mesajları (sentetik). Etiketleri Claude alt ajanları verir |
| **Form hedefleri** | ruh hali modülü doğruluğu ≥ %90 · ajan yanıtı < 1 sn · modül hata oranı < %5 (form s.3) |
| **Eğitim** | Colab (bu makine yalnız veri üretir) |

---

## 1. Kararlar (2026-11-29, kullanıcı)

| # | Karar | Gerekçe / sonuç |
|---|---|---|
| DK1 | **BERTurk ince ayarı** (LLM değil) | Ajan canlı akışta, her mesajda çalışır; < 1 sn hedefi. Form «BERT tabanlı modeller» diyor. ~110M parametre, CPU'da mesaj başına onlarca ms |
| DK2 | **Girdi yalnız kullanıcı mesajı** | BıRAG'ın cevabı ve geçmiş verilmez. Etiketçi de yalnız mesajı görür. Sınırlılık: «evet», «aynen» gibi bağlama bağlı kısa cevaplar `notr` kalır |
| DK3 | **Etiketleri Claude alt ajanları verir** | ⚠️ Nüks planı §5a'dan bilinçli sapma: orada Claude etiketlemez, çünkü veriyi Claude üretti. Aynı kaygı burada da geçerli (metinler Claude üretimi). Güvenceler §3'te. Makalede etiketler **LLM etiketli (silver)** diye beyan edilir; %90 hedefi «Claude etiketleriyle uyum» olarak raporlanır |

---

## 2. Veri

Betik: [`scripts/analiz/2026-11-29-duygu-havuz.py`](../../scripts/analiz/2026-11-29-duygu-havuz.py) ·
çıktı `data/duygu/` (`havuz.jsonl`, `manifest.json`, `etiket/girdi/*.jsonl`).

| Kaynak | Ham | Havuz | Yazım |
|---|---|---|---|
| `datasets/v0.2.1` kullanıcı turları | 7.013 | 6.865 | düzgün; RAG dilimleri bilgi sorusu ağırlıklı |
| nüks sohbetleri, parça 1–72 | 6.339 | 6.330 | çoğu diakritiksiz, gündelik; duyguyu söylemeden olayla anlatır |
| **Toplam** | 13.352 | **13.195** | tekrarlar ayıklandı (diakritiksiz, küçük harf anahtar) |

- RAG dilimlerinde mesaja gömülü `<context>` pasajı çıkarıldı (1.288 mesaj): uygulamada ajana yalnız
  kullanıcının yazdığı metin gider.
- **Bölmeler sohbet düzeyinde** (aynı sohbetin mesajları aynı bölmede), her bölmede iki kaynak yarı yarıya:

| Bölme | Mesaj | Ne için |
|---|---|---|
| `test` | 300 | locked; rehber dondurulmadan etiketlenmez |
| `pilot` | 100 | rehberin sınanması (D-T3) |
| `egitim` | 3.000 | eğitim + dev (30 parti × 100) |
| `yedek` | 9.795 | gerekirse eğitim havuzu buradan büyür |

- `pilot2` (100): rehber v2'nin taze sınaması; ana bölmeden sonra `yedek`ten ayrı rng ile alındı.
- **Sınıf dengesi:** iki pilotta pozitif (çoğunluk) 10 ve 4 / 100 ⇒ ~%7. Eğitim havuzunda ~200 pozitif
  beklenir; tamamlama D-T5'te.

---

## 3. Etiketleme akışı ve güvenceler

Brif: [`prompts/duygu-etiket.v1.md`](../../prompts/duygu-etiket.v1.md) · uyum:
[`scripts/analiz/2026-11-29-duygu-uyum.py`](../../scripts/analiz/2026-11-29-duygu-uyum.py).

1. **Pilot (D-T3, ✅):** üç bağımsız etiketçi (Sonnet, Haiku, Opus). pilot-01 (v1) → uyuşmazlık
   okuması → v2 → taze pilot-02 → **donduruldu**. Fleiss κ 0,70 → 0,86.
2. **Test (D-T4):** 300 mesaj, aynı üç etiketçi bağımsız; **gold = çoğunluk oyu**, çoğunluk yoksa hakem.
   Eğitim etiketçisi tek başına test gold'unu belirleyemez. Fleiss κ raporlanır; duyarlılık için model
   eğitim etiketçisinin oyu çıkarılmış altkümede de ölçülür.
3. **Eğitim havuzu (D-T5):** 30 parti, **Sonnet**. Kayma denetimi: her 10 partiden biri Opus'la yeniden
   etiketlenir, uyum izlenir.
4. **Kör etiketleme:** etiketçi yalnız opak `id` + `metin` görür; kaynak, senaryo, bağımlılık türü yok.
   Etiketçiler paralel koşar, birbirinin çıktısını görmez.
5. **Claude dışı referans:** Qwen zero-shot locked test'te (Colab, D-T6) → Claude ↔ Qwen uyumu makalede.
6. **İnsan denetimi (isteğe bağlı):** ekipten biri 100 test mesajını etiketlerse insan ↔ gold uyumu
   raporlanır; yapılmazsa sınırlılık olarak yazılır.

---

## 4. Eğitim ve değerlendirme (Colab, D-T6)

- `dbmdz/bert-base-turkish-cased` + 3 sınıflı başlık; `max_length` Colab'da token istatistiğinden
  (havuzda medyan 140, p95 ~410 karakter). Eğitim/dev sohbet düzeyinde %90/%10.
- **Baz çizgiler:** çoğunluk sınıfı · hazır bir Türkçe sentiment modeli (alan dışı) · Qwen zero-shot.
- **Ölçütler:** accuracy, macro-F1, sınıf başına F1, kaynak kırılımı (düzgün / gündelik yazım), ECE
  (olasılıklar takip ekranında kullanılacak), CPU gecikmesi p50/p95.
- Defter: `notebooks/duygu-berturk-egitim.ipynb` — sade, tek akış.

---

## 5. Servis ve koordinatör (D-T7)

- Modal'da CPU uç noktası `POST /v1/duygu`, **aynı `BIRAG_API_KEY`**. Girdi `{"metin": …}` ya da sohbet
  API'siyle aynı `{"messages": […]}` (son kullanıcı mesajı sınıflanır).
- Çıktı: `{"etiket", "olasiliklar": {"pozitif", "notr", "negatif"}, "model"}`.
- LangGraph'ta LLM'in «çağırayım mı» diye seçtiği bir tool değil, **her kullanıcı mesajında koşan sabit
  bir düğüm**. Sonuç oturum kaydına yazılır.
- Kriz bu ajana bırakılmaz (etiket yalnız duygu durumu); BıRAG'ın kural tabanlı kriz yolu ayrı kalır.
- Doküman: `deploy/modal/DUYGU-API.md`.

---

## 6. Görevler

| # | İş | Durum |
|---|---|---|
| D-T1 | Etiket rehberi | ✅ v2 donduruldu (`configs/duygu-rehber-kilit.json`) |
| D-T2 | Havuz + bölmeler | ✅ 13.195 mesaj |
| D-T3 | Pilot (3 etiketçi) → rehber dondurma, etiketçi modeli seçimi | ✅ Fleiss κ 0,70 → 0,86; eğitim etiketçisi Sonnet ([rapor](../../reports/analiz/2026-11-29-duygu-pilot.md)) |
| D-T4 | Locked test etiketleme (Sonnet · Haiku · Opus, çoğunluk oyu) | ✅ Fleiss κ 0,78 · gold 18 / 108 / 174 · hakem 0 |
| D-T5 | Eğitim havuzu etiketleme + pozitif tamamlama | ✅ 3.000 doğal (Sonnet) + 978/1.000 üretim; `datasets/duygu-v0.1.0` ([rapor](../../reports/analiz/2026-11-30-duygu-egitim-ve-uretim.md)) |
| D-T6 | Colab defteri: BERTurk + baz çizgiler | ✅ v0.1.1: test acc **0,897** · macro-F1 0,887 [0,83–0,93] · ECE 0,034 · CPU p50 81 ms (v0.1.0: 0,82). Qwen zero-shot baz çizgisi açık |
| D-T7 | Modal servisi + DUYGU-API.md + LangGraph düğüm örneği | ◐ yayında (2026-12-07): `yildirim34/birag-duygu-berturk`, CPU; /health 200, soğuk açılış ~29 sn (ilk indirme), sıcak istek ~0,5 sn (Türkiye→us-east). Anahtarlı uç denemesi ve LangGraph örneği açık |

---

## 7. Sınırlılıklar

- Metinler sentetik; gerçek kullanıcı dili farklı olabilir (nüks yazımı bunu kısmen yaklaştırır).
- Etiketler LLM etiketi; insan gold yok (§3.6 yapılmazsa).
- Üretici ile etiketçi aynı model ailesi (DK3).
- Tek mesaj: bağlama bağlı kısa cevaplar.
- Ruh hali etiketi klinik bir ölçek değildir; depresyon ya da kaygı taraması yerine geçmez.
