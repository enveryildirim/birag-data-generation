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
