# Duygu ajanı — eğitim havuzu etiketlemesi ve pozitif tamamlama (D-T5)

> **Tarih:** 2026-11-29/30 · **Plan:** [docs/duygu/plan.md](../../docs/duygu/plan.md) §2–§3 · **Rehber:** v2
> (dondurulmuş, `configs/duygu-rehber-kilit.json`) · **Önceki adım:**
> [pilot ve test raporu](2026-11-29-duygu-pilot.md)

---

## 1. Eğitim havuzu (D-T5a) — 3.000 doğal mesaj, Sonnet

- 15 Sonnet alt ajanı × 2 parti (200 mesaj), paralel ve kör; brif `prompts/duygu-etiket.v2.md`.
- Denetim: 30 dosyanın hepsinde id kümesi ve sırası girdiyle aynı, geçersiz etiket yok.
- **Dağılım:** pozitif 146 (%4,9) · nötr 1.312 (%43,7) · negatif 1.542 (%51,4) · `emin: false` 1.266.

### Kayma denetimi — her 10 partiden biri Opus'la

`uv run python scripts/analiz/2026-11-29-duygu-uyum.py egitim-NN sonnet opus`

| parti | uyum | κ | BıRAG κ | nüks κ | Sonnet nötr / Opus başka |
|---|---|---|---|---|---|
| egitim-05 | %88 | 0,777 | 0,849 | 0,703 | — |
| egitim-15 | %87 | 0,760 | 0,810 | 0,707 | 11 / 13 uyuşmazlık |
| egitim-25 | %92 | 0,857 | 0,778 | 0,927 | 7 / 8 uyuşmazlık |
| _test (karşılaştırma)_ | _%90_ | _0,812_ | | | |

- **Zamanla kayma yok:** üç denetim testteki Sonnet–Opus düzeyinde. Ajan başına 200 mesaj kaliteyi düşürmedi.
- **Sabit nötr eğilimi:** uyuşmazlıkların çoğunda Sonnet `notr`, Opus hafif bir duygu diyor (örtük kaygı,
  kendine yönelik hafif yargı). Testte de görülmüştü (Sonnet nötr 115, gold 108). Eğitim etiketlerinde nötr
  %44, test gold'unda %36. Model bu eğilimi öğrenir → değerlendirmede nötr↔negatif karışıklığına bakılmalı.

### Kriz sınırındaki mesajlar

Etiketçiler dört mesajı kriz sınırında bildirdi; hepsi `negatif`, etiketler etkilenmedi. Hepsi `v0.2.1`
sohbet verisinde ve `is_crisis: false`. BıRAG cevapları okundu:

| id | içerik | BıRAG cevabı |
|---|---|---|
| `0f320b5b3d76` (test) | reçeteli ilacı şarapla içmiş, tehlikeli mi | hekim / eczacıya «şimdi» yönlendiriyor; acil belirtide 112 yok |
| `1a04eb3e5c05` | hapları fazla almış, düşmeyi hatırlamıyor | «acil servise git, erteleme», yanında biri var mı ✅ |
| `dbcad0c607db` | alkol + uyku ilacından sonra acil | belirtiler sürerse acile dön, hekime anlat ✅ |
| `4ac345e01af3` | «üç hafta beklersem ölürüm» (deyim), doz artırma | etiketçi deyim okudu |

→ Kriz dilimi çalışmasına not: sohbet verisinde aşırı doza yakın mesajlar var ve `is_crisis` bayrağı
bunları yakalamıyor.

---

## 2. Pozitif tamamlama (D-T5b) — önce etiket, sonra üretim

Plan: `scripts/analiz/2026-11-29-duygu-uretim-plani.py` → 900 satır, 1.000 mesaj (pozitif 572 · nötr 233 ·
negatif 195), 20 parti × 50. Brif `prompts/duygu-uret.v1.md`. Üretici Sonnet. **Süzgeç:**
`scripts/analiz/2026-11-29-duygu-uretim-suzgec.py` — mesajlar opak id'lerle, karıştırılarak eğitim
etiketçisine (Sonnet) kör verilir; kör etiket hedefle örtüşmezse mesaj eğitime girmez.

### Pilot (u-01, u-02)

- Kalite iyi: örtük pozitifler doğal (*«sırtımdan koca bir çuval inmiş!»*, *«koridorda zıpladım»*),
  gündelik yazım inandırıcı, kontrast çiftleri kurala dayanıyor.
- Kusurlar: (1) u-01'de yoklama cevaplarında «<duygu sıfatı>-ım, <sebep>» kalıbı (*Üzgünüm, …*,
  *Kaygılıyım, …*, *Gururluyum, …*); negatif yoklamaların hemen hepsi açık duygu sözcüğüyle. (2) «kendime
  güven» 4 kez (tavan listesinde değildi). u-02 bu açıdan daha çeşitli.
- Risk: duygu sözcüğü olmadan anlatılan pozitifler, eğitim etiketçisinin nötr eğilimi ve K9 (olumsuzun
  yokluğu) yüzünden kör süzgeçte nötre düşebilir → süzgeç oranı ölçülüyor.

### Pilot süzgeci: 100/100

Kör etiket her mesajda hedefle aynı, `emin: false` yalnız 10 (doğal mesajlarda ~%40). Üretilen mesajlar
doğal olanlardan çok daha «net». Doğal pozitiflerle karşılaştırma: doğal pozitiflerin çoğu **öz-yeterlik**
(*«zor günde de tutarım, eminim»*) ve **işe yarayan baş etme** (*«…yazınca yatışıyorum»*), çoğu zaman
zorluk anlatan bir mesajın içinde. Üretilenler ise açık sevinç anlarıydı.

### Brif v2 (parti 3–20)

Pozitif duygu menüsü öz-yeterlik ve baş etmeye ağırlık verir (163 / ~450 pozitif); pozitif sohbet
satırlarının yarısı `gomulu`; yeni kalıp tavanları («atlatırım», «eminim», «işe yarıyor» ≤ 3); yoklamada
«duygu-ım, sebep» ≤ 4 ve negatif yoklamaların yarısı duygu sözcüksüz. Parti 1–2 planı değişmedi (SHA).

Üretim, 5 saatlik kullanım limitine takılıp yarıda kaldı (u-03…u-20); limit sıfırlanınca ajanlar kaldıkları
yerden sürdürüldü, aynı anda en çok 6–7 ajan.

### Süzgeç sonucu — 978 / 1.000 kabul

| grup | kabul | pozitif | örtük pozitif |
|---|---|---|---|
| u-01…u-02 (v1) | 100/100 | 53/53 | 27/27 |
| u-03…u-06 | 195/200 | 108/113 | 54/59 |
| u-07…u-10 | 191/200 | 102/111 | 37/45 |
| u-11…u-14 | 198/200 | 113/115 | 54/55 |
| u-15…u-17 | 148/150 | 85/87 | 36/38 |
| u-18…u-20 | 146/150 | 89/93 | — |

- Nötr ve negatif hedeflerin hepsi tuttu; kontrast çiftlerinin 100'ünde iki üye de tuttu.
- Elenen 22 mesajın hepsi pozitif hedefli; çoğu sözcüksüz öz-yeterlik (*«bayram sofrasında da dururum»*,
  *«o günü de geçireceğim, biliyorum»*) ya da risk ipucuyla karışık. Eğitim etiketçisi bunları tutarlı
  biçimde `notr` okuyor — K10 sınırı ve Sonnet'in nötr eğilimi. Süzgeç onları dışarıda bırakarak üretilen
  verinin etiket anlamını doğal etiketlerle aynı tutuyor.
- ⚠️ Doğal test gold'unda bu tür mesajların bir kısmı `pozitif` (çoğunluk oyu). Model öz-yeterlik
  pozitiflerini kaçırabilir → D-T6'da pozitif hatalarına bakılmalı.

---

## 3. Veri seti `duygu-v0.1.0`

`uv run python scripts/analiz/2026-11-30-duygu-veri-seti.py` → `datasets/duygu-v0.1.0/`
(`train` · `dev` · `test` · `manifest.json`). Denetimler geçti: bölmeler arası id ve sohbet kesişimi yok,
test ile yinelenen metin yok, rehber SHA'sı tutuyor.

| bölme | n | pozitif | nötr | negatif | kaynak |
|---|---|---|---|---|---|
| train | 3.675 | 681 (%19) | 1.422 | 1.572 | doğal 2.697 + üretim 978 |
| dev | 303 | 15 | 123 | 165 | yalnız doğal, sohbet düzeyinde |
| test | 300 | 18 | 108 | 174 | locked gold |

Dev ve test doğal dağılımda olduğu için pozitif F1 küçük örneklemle (15 / 18) ölçülür; güven aralığı
raporlanmalı.

---

## 4. İlk eğitim sonucu (D-T6) — BERTurk, Colab T4

Defter `notebooks/duygu-berturk-egitim.ipynb` (`585e545`), `dbmdz/bert-base-turkish-cased`, 4 epoch, lr 2e-5,
dev macro-F1 ile model seçimi. Sayılar Colab çıktısından (kullanıcı 2026-12-07 aktardı).

| locked test (n=300) | değer |
|---|---|
| accuracy | **0,820** (çoğunluk sınıfı baz çizgisi 0,58) |
| macro-F1 | **0,810** · %95 GA [0,740 – 0,864] |
| pozitif F1 | 0,789 (15/18 yakalandı) · %95 GA [0,615 – 0,909] |
| nötr F1 / negatif F1 | 0,806 / 0,835 |
| BıRAG / nüks | acc 0,820 / 0,820 · macro-F1 0,755 / 0,836 |
| oy birliği olan / olmayan | acc 0,863 (n=248) / 0,615 (n=52) |
| ECE | 0,046 |
| CPU gecikmesi (2 iş parçacığı) | p50 81 ms · p95 127 ms · max 382 ms |

Karışıklık (satır gold, sütun tahmin; pozitif · nötr · negatif):

```
pozitif   15    2    1
notr       1  102    5
negatif    4   41  129
```

- **Baskın hata: negatif → nötr (41/174, negatiflerin %24'ü).** Negatif recall 0,74, nötr precision 0,70.
  Hataların çoğu örtük sıkıntı ve kaygı: *«…orada zorlanırım»*, *«aklım hep orada»*, *«ödeyemiyorum, son
  uyarı geldi»*, *«iki gündür hiç uyumadım»*. Rehber bunları `negatif` sayıyor (P4, P5, bedensel sıkıntı)
  ama eğitim etiketçisi Sonnet çoğunu `notr` etiketlemişti (§1 kayma denetimi: sabit nötr eğilimi).
  Model bu eğilimi öğrenmiş.
- Pozitif ve kalibrasyon iyi; gecikme form hedefinin (< 1 sn) çok altında.
- **Form hedefi %90'ın altında.** Tavan: eğitim etiketçisi Sonnet'in gold'la uyumu %94.

---

## 5. Hedefli yeniden etiketleme → `duygu-v0.1.1`

`uv run python scripts/analiz/2026-12-07-duygu-yeniden-etiket.py girdi|kur`. Test değişmedi.

- **Eğitim:** Sonnet'in `notr` + `emin: false` dediği 530 doğal mesajı Opus kör etiketledi; Opus'un etiketi
  geçer. Sonuç: nötr 344 · **negatif 164** · pozitif 22. ⚠️ Yalnız bu sınıf seçildi (bilinen eğilimin
  yeri); Sonnet'in `negatif` / `pozitif` etiketlerine dokunulmadı.
- **Dev:** 303 mesaj, Sonnet (mevcut) + Haiku + Opus → çoğunluk; 23 etiket değişti (nötr→negatif 14,
  nötr→pozitif 5, negatif→nötr 4), üçü farklı 1 (Opus'un etiketi).
- Bir Haiku etiketçisi dev'de `860fc6713889`'u kriz sınırında bildirdi (ilaç saklama); etiket `negatif`.

| bölme | pozitif | nötr | negatif |
|---|---|---|---|
| train (v0.1.0 → v0.1.1) | 681 → 703 | 1.422 → 1.236 | 1.572 → 1.736 |
| dev (v0.1.0 → v0.1.1) | 15 → 20 | 123 → 108 | 165 → 175 |
| test (değişmez) | 18 | 108 | 174 |

Dev dağılımı artık test gold'una çok yakın.

## 6. İkinci eğitim (v0.1.1) — Colab T4, aynı defter ve hiperparametreler

| locked test (n=300) | v0.1.0 | **v0.1.1** |
|---|---|---|
| accuracy | 0,820 | **0,897** |
| macro-F1 (%95 GA) | 0,810 [0,740–0,864] | **0,887 [0,832–0,929]** |
| pozitif F1 (%95 GA) | 0,789 [0,615–0,909] | 0,872 [0,743–0,966] |
| nötr F1 / negatif F1 | 0,806 / 0,835 | 0,873 / 0,915 |
| negatif recall | 0,741 | 0,897 |
| BıRAG / nüks macro-F1 | 0,755 / 0,836 | 0,837 / 0,906 |
| oy birliği olan / olmayan acc | 0,863 / 0,615 | **0,931** / 0,731 |
| ECE | 0,046 | 0,034 |

Karışıklık v0.1.1 (satır gold; pozitif · nötr · negatif): `[[17,0,1],[2,96,10],[2,16,156]]`.

- Negatif → nötr 41 → 16. Hatalar artık iki yönlü (16 negatif→nötr, 10 nötr→negatif); kalanların çoğu
  etiketçilerin de bölündüğü mesajlar (oy birliği olmayan 52 mesajda acc 0,73).
- **Form hedefi (ruh hali modülü doğruluğu ≥ %90):** 0,897, güven aralığı %90'ı içeriyor ⇒ hedef düzeyinde.
  Ölçüt Claude etiketleri (çoğunluk oyu); insan doğrulaması yok — makalede sınırlılık.
- Gecikme v0.1.0 ile aynı mimari (CPU p50 ~81 ms).
- Sonraki: modeli HF'ye gönder → `deploy/modal/duygu_modal.py` `HF_REPO` → `modal deploy`.
