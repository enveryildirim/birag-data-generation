# Nüks karar modeli — format pilotu sonucu (T7)

- **Koşu:** `notebooks/nuks-format-pilotu.ipynb` · dal `nuks-karar-modeli` · commit `38cf6f1` · Colab **NVIDIA L4 (22 GB)**
- **Ham sonuç:** [2026-11-27-nuks-format-pilotu-sonuc-16bit.json](2026-11-27-nuks-format-pilotu-sonuc-16bit.json)
- **Model:** `unsloth/gemma-4-E4B-it`, **16-bit** LoRA (r = 16), `max_seq_length = 8192`, bf16
- **Sürümler:** unsloth 2026.11.12 · unsloth_zoo 2026.11.12 · transformers 5.17.0 · torch 2.14.1+cu130 · peft 0.21.2 · trl 1.15.0
- **Veri:** `data/nuks/format-pilotu.v1.jsonl` — 30 elle yazılmış satır; 24 eğitim, 6 held-out (her düzeyden 2)

⛔ **Bu bir model sonucu değil.** 30 satır, 30 adım, 6 held-out satır. Doğruluk ve ECE yalnız hattın çalıştığını
gösterir; makalede ya da karar için kullanılmaz (Kural 7).

---

## 1. Hat çalışıyor mu — evet

| Kontrol | Sonuç |
|---|---|
| Rubrik testleri (Colab'da) | 19/19 |
| `build_dataset` | 120 karar (30 satır × 4 soru) · **skipped 0 · truncated 0** |
| Eğitim | 30 adım tamamlandı; kayıp 1.05 → 0.14 |
| `calibrate()` | koştu; yalnız bir soru tipi için sıcaklık fit edildi (`fitted_types: [1]`) — aşağıda |
| `predict()` | çalışıyor; biçim §4 |
| Drive kaydı | `birag-nuks/pilot-16bit/adapter` |
| Hugging Face | özel depo `yildirim34/birag-nuks-pilot-16bit` |
| Geri yükleme sınaması | ⚠️ **sonuç yok** — hücre büyük olasılıkla hata verdi; hata metni bekleniyor (§5) |

## 2. Token bütçesi

| | min | ortanca | max |
|---|---|---|---|
| `state` (konuşma) | 171 | 213.5 | 252 |
| Tam prompt (state + 4 soru + seçenekler) | 980 | 1022.5 | 1061 |

- Soru ve seçenek metinleri sabit **~800 token** ekliyor; konuşma promptun yalnız ~%20'si.
- `max_seq_length = 8192` ⇒ konuşmaya ~7.100 token yer kalıyor. Tek oturumlu üretim verisi rahat sığar.

## 3. Bellek ve süre (L4, 16-bit)

| | Değer |
|---|---|
| Tepe bellek | **17.94 GB** / 22 GB (batch 4, ~1.000 token) |
| Eğitim | 285.7 sn / 30 adım × 4 satır ⇒ **~2.4 sn / satır geçişi** (ısınma dahil) |

**Tam eğitim için çıkarım (kaba tahmin):**
- L4'te notebook varsayılanı batch 8 **sığmaz** (4 ile 17.9 GB). Etkin batch 32 korunarak **4 × GA 8** kullanılmalı;
  daha uzun konuşmalar belleği artırır (Unsloth en uzun batch'i başa koyar — taşma ilk adımda görülür).
- ~2.000 satır × 2 epoch ≈ 4.000 satır geçişi ⇒ L4'te **~2.5–3 saat / koşu**; A100'de birkaç kat daha hızlı
  olması beklenir (ölçülmedi).
- D1 (Gemma + Qwen) ve D6 (öğrenme eğrisi %25/%50/%100) ile birkaç eğitim koşusu ⇒ **A100 önerilir**.

## 4. `predict()` çıktı biçimi (T12 / T14 için)

```text
{soru: {"type", "answer", "probabilities", ...}}
  score : "answer" düzey (int) · "probabilities" {"0": p, "1": p, ...} · "score" beklenen düzey · "confidence" · "legend" (seçenek metinleri)
  noul  : "answer" bool · "probabilities" {"true": p, "false": p} · "noul" p(true)
```

⚠️ **Kesilme işareti yok.** Uzun girdi testi: 14.207 token'lık state (`max_seq_length` 8192'yi aşıyor) hata vermeden
cevaplandı, ama çıktıda kesildiğini gösteren bir alan yok. Kesme **sessiz**. Unsloth kaynağına göre sondan kesiyor (T1);
bu testte konuşma aynı metnin tekrarı olduğu için hangi ucun kesildiği bu koşudan doğrulanamaz.
⇒ Uygulamada token **bizim tarafımızda** sayılmalı ve en eski turlar önceden atılmalı (plan §4). T14'te farklı
uçlara farklı içerik koyan bir kesme testi eklenecek.

## 5. Açık kalanlar

1. **Geri yükleme sınaması:** `yeniden_yukleme_max_fark` sonuç dosyasında yok. Hücrenin hata çıktısı gerekiyor —
   adapter klasöründen `FastDecisionModel.from_pretrained` yüklemesi T14'te `merged` kaydın kullanılabilirliği için
   önemli.
2. **Kalibrasyon yalnız bir tipte:** 6 held-out satırda `noul` için 6 karar var; Unsloth'un en az 10 karar eşiği
   (`MIN_CALIBRATION_ITEMS`) altında kaldığı için yalnız `score` tipinin sıcaklığı fit edildi. Tam veride calibration
   bölmesi ~300 satır ⇒ sorun olmaz.
3. **Sürümler sabitlenecek:** T14 notebook'u yukarıdaki sürümlerle kurulmalı (EK-3'teki gibi referans sürüm
   dosyası).

## 6. Gözlem (yalnız anekdot, n = 6)

Held-out doğruluk 29% → 92% (24 kararın 22'si), satırın bütün soruları doğru 4/6. Kaçan örneklerden biri
**A2 — kayma ve toparlanma (Z3)**: gold «orta», model «düşük» (0.78). Zor örnek kalıbının neden gerekli olduğuna
dair bir işaret; 24 eğitim satırıyla anlam yüklenmez.
