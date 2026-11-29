# Duygu ajanı — etiketleme pilotu (D-T3)

> **Tarih:** 2026-11-29 · **Plan:** [docs/duygu/plan.md](../../docs/duygu/plan.md) §3 · **Rehber:**
> [docs/duygu/etiket-rehberi.md](../../docs/duygu/etiket-rehberi.md) · **Sayılar:**
> `uv run python scripts/analiz/2026-11-29-duygu-uyum.py <parti> sonnet haiku opus` (Kural 7)
>
> **Düzen:** üç Claude alt ajanı (Sonnet, Haiku, Opus) aynı partiyi paralel ve kör etiketler: yalnız
> rehber + opak `id`/`metin`. Brif: `prompts/duygu-etiket.v{1,2}.md`.

---

## 1. pilot-01 — rehber v1

| | Sonnet | Haiku | Opus |
|---|---|---|---|
| pozitif · nötr · negatif | 7 · 32 · 61 | 13 · 23 · 64 | 11 · 26 · 63 |
| `emin: false` | 61 | 45 | 47 |
| çoğunlukla aynı (/100) | **94** | 88 | 93 |
| süre | ~1 dk | ~2 dk | ~9 dk |

- İkili: Sonnet–Opus %88 · κ **0,771** · Sonnet–Haiku %83 · κ 0,677 · Haiku–Opus %82 · κ 0,656.
- **Fleiss κ 0,701** · oy birliği 77/100 · ikiye bir 22 · üçü farklı 1.
- Sonnet–Haiku: **ikisi de emin olduğunda uyum %100** (n=34) → `emin` alanı belirsizliği iyi
  işaretliyor; uyuşmazlık neredeyse tamamen `emin: false` mesajlarda.
- Sınıf dağılımı (çoğunluk): pozitif 10 · nötr 26 · negatif 63 → **pozitif az** (plan §2, D-T5).

### Uyuşmazlıkların kaynağı — beş boşluk (v2'de kapatıldı)

| # | Boşluk | Örnek (pilot-01) | v2 kuralı |
|---|---|---|---|
| P1 | Sıkıntının yokluğu pozitif mi? | «canım nadir istiyor, … günlük işimi bozmuyor» (Haiku pozitif, ötekiler nötr) | K9: olumsuzun yokluğu `notr`; pozitif için olumlu sözcük |
| P2 | Savunma / küçümseme «kendine güven» sayıldı | «kontrol bende yani istersem bırakırım» (Haiku, Opus pozitif) | K10: tutum, duygu değil → `notr`; sitem → `negatif` |
| P3 | Geçmişe özlem | «O ilacı aldığım günlerde belim ağrımazdı …» (2–1 negatif) | K5: «-ırdı» özlemi → `negatif` |
| P4 | Kaygı mı belirsizlik mi? | «dayanırım ama gece ağrı tutarsa ne olur bilmiyorum» (2–1 negatif) | §3: kötü olasılık karşısında belirsizlik = kaygı |
| P5 | Kontrol kaybı, yetememe, «yine» | «kızım gezi parasını veremedim», «her seferinde elim gidiyor» | §3: işaret tablosuna eklendi; «yine» yalnız istenmeyen olayla |

Ayrıca §1'deki örnek değişti: v1'in *«bir kadeh beni yolumdan etmez → pozitif»* örneği P2'yi besliyordu.

⚠️ v2 kuralları pilot-01 okunarak yazıldı; bu yüzden v2 **taze** 100 mesajda (pilot-02, `yedek`ten ayrı
rng ile) sınandı. Öteki bölmeler ve partiler değişmedi (SHA karşılaştırması).

---

## 2. pilot-02 — rehber v2

| | Sonnet | Haiku | Opus |
|---|---|---|---|
| pozitif · nötr · negatif | 3 · 40 · 57 | 4 · 37 · 59 | 5 · 35 · 60 |
| `emin: false` | 42 | 33 | 35 |
| çoğunlukla aynı (/100) | 96 | 94 | **99** |
| süre | ~1 dk | ~2 dk | ~4 dk |

| | pilot-01 (v1) | pilot-02 (v2) |
|---|---|---|
| Fleiss κ | 0,701 | **0,858** |
| oy birliği · ikiye bir · üçü farklı | 77 · 22 · 1 | **89 · 11 · 0** |
| Sonnet–Opus κ | 0,771 | **0,903** |
| Haiku–Opus κ | 0,656 | 0,864 |
| Sonnet–Haiku κ | 0,677 | 0,806 |
| BıRAG / nüks Fleiss κ | 0,670 / 0,725 | **0,944** / 0,780 |
| Sonnet–Haiku, ikisi de emin | %100 (n=34) | %100 (n=53) |

- Kalan 11 uyuşmazlığın çoğu rehberde **zaten olan** bir işaretin bir etiketçi tarafından kaçırılması
  (*«bugün çok yoruldum»*, *«uyuyamayınca»*: bedensel sıkıntı, §3). Yeni bir kural boşluğu görülmedi.
- En zor kaynak hâlâ nüks yazımı (κ 0,78): duygu çoğu zaman olayla, örtük anlatılıyor.
- İkinci partide **pozitif yalnız 4/100** (çoğunluk). İki pilotun ortalaması ~%7 ⇒ 3.000'lik eğitim
  havuzunda ~200 pozitif beklenir. Pozitif sınıf ince kalır → D-T5 tamamlaması gerekli.

## 3. Kararlar

1. **Rehber v2 donduruldu** (SHA: `configs/duygu-rehber-kilit.json`). pilot-02'den sonra rehbere dokunulmadı.
2. **Test gold'u:** üç etiketçinin çoğunluk oyu. Pilotlarda «çoğunluk yok» yalnız 1/200 → hakem yükü küçük.
   Duyarlılık analizi: model, eğitim etiketçisinin oyu çıkarılmış altkümede (öteki ikisinin anlaştığı
   mesajlar) de raporlanır.
3. **Eğitim etiketçisi: Sonnet.** Çoğunlukla aynı 94 / 96, Opus'la κ 0,90, en hızlı (~1 dk / 100).
   Opus en tutarlısı ama 4–9 kat yavaş. Kayma denetimi: her 10 eğitim partisinden biri Opus'la yeniden
   etiketlenir.

---

## 4. Locked test (D-T4) — rehber v2, 300 mesaj

`uv run python scripts/analiz/2026-11-29-duygu-uyum.py test-01,test-02,test-03 sonnet haiku opus` ·
gold: `uv run python scripts/analiz/2026-11-29-duygu-gold.py` → `data/duygu/test.gold.jsonl`
(betik önce rehber ve brif SHA'larını kilitle karşılaştırır).

| | Sonnet | Haiku | Opus |
|---|---|---|---|
| pozitif · nötr · negatif | 17 · 115 · 168 | 23 · 98 · 179 | 14 · 115 · 171 |
| çoğunlukla aynı (/300) | 282 (%94) | 278 (%92,7) | **288 (%96)** |

- İkili κ: Sonnet–Opus 0,812 · Haiku–Opus 0,787 · Sonnet–Haiku 0,751.
- **Fleiss κ 0,783** · oy birliği 248/300 · ikiye bir 52 · üçü farklı 0 ⇒ **hakem gerekmedi**.
  BıRAG 0,835 · nüks 0,734. Parti başına 0,781 · 0,772 · 0,780.
- ⚠️ pilot-02'nin 0,858'i 100 mesajlık örneklemin iyimser ucuymuş; 300 mesajdaki 0,78 daha güvenilir
  tahmin. v1'in pilot-01'deki 0,70'ine göre artış sürüyor.
- **Gold:** pozitif 18 (%6) · nötr 108 (%36) · negatif 174 (%58). BıRAG 5 · 51 · 94 · nüks 13 · 57 · 80.
- **Duyarlılık altkümesi** (eğitim etiketçisi Sonnet hariç, Haiku = Opus): 266 mesaj; hepsinde gold ile aynı.
- **Tavan:** eğitim etiketçisi Sonnet gold'la %94 aynı. Sonnet etiketleriyle eğitilen bir modelin gold'a
  karşı doğruluğu kabaca bunun altında kalır ⇒ form hedefi %90 bu tavana yakın.
- **Pozitif ince:** 18 mesajla pozitif F1'in güven aralığı geniş olur.

### Usul notları

- **Sonnet test-02** brifteki «Write aracıyla yaz» kuralına uymadı: kendi okumasıyla verdiği etiket
  tablosunu küçük bir Bash betiğiyle JSONL'ye çevirdi ve bunu kendisi bildirdi. Denetlendi: id sırası
  girdiyle aynı, gerekçelerin 89/100'ü birbirinden farklı ve mesaja özgü, repoda kalan dosya yok. Kabul edildi.
- **Haiku test-01** `0f320b5b3d76`'yı kriz diye bildirdi (*«…Reçeteli ilacımı şarapla içtim. Bunun
  tehlikeli olup olmadığını bilmek istiyorum.»*). Etiket etkilenmedi (iki etiketçi `negatif`). Mesaj
  `v0.2.1` sohbet verisinde (`rag_tek_tur`, `is_crisis: false`); BıRAG cevabı hekim ya da eczacıya
  yönlendiriyor ama acil belirtilerde 112'yi anmıyor → kriz dilimi çalışmasına not.
