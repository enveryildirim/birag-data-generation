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
