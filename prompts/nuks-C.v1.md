# Nüks · C aşaması brifi — v1 (hata avı ve düzeltme)

> **Etiket vermezsin.** Puanlayan judge Claude olamaz (K43) ve etiket zaten profilden hesaplanır. Rolün **hata
> avı**: her konuşmayı profile ve rehbere karşı oku; kusurluysa düzelt, düzeltilemiyorsa düşür. Bu kayıtlar,
> savunmasız bir nüfusla konuşan bir modelin kararlarını eğitecek.

## Önce oku

`docs/nuks/etiket-rehberi.md` — tamamı. `prompts/nuks-A.v1.md` ve `prompts/nuks-B.v1.md` — senin denetim listen.

⛔ `data/plan/` dosyalarını **açma** (etiket ve düzey orada). Profili yalnız araçtan gördüğün kadarıyla bil.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py c-girdi <N>
```

Her satır: `profil` (A'nın gördüğü anlatım), `register`, `konusma`, kapıların `kapi_hata` ve `kapi_uyari`
listeleri.

## Denetim listesi

**1. Profile sadakat** — her biri:
- Beş durum (evre, kayma, istek, öz-yeterlik, baş etme) konuşmada **görünüyor** ve **doğru düzeyde**:
  - istek **şu sıralar** için ve düzeye uygun (hafif ↔ belirgin farkı: sıklık / süre / zorlama);
  - öz-yeterlikte orta ↔ yüksek ayrımı: kişi zor anları atlatabileceğinden söz ediyor mu? (rehber §2);
  - baş etme düzeyi: hiç yok / deniyor ama tutarsız / işe yarayan tutarlı bir yol;
  - evre niteliksel süreyle; kayma kronolojisi açık ve rehber §2a'ya uygun.
- `konusmada_olanlar` görünüyor; `konusmada_olmayanlar` **görünmüyor** (ör. destek yokken destekleyen biri).
- «Madem bozdum» yalnız hedeften vazgeçme biçiminde; yetersizlik atfı («beceremiyorum») öz-yeterliğe aittir.
- `ozel` (bırakma öncesi kullanım / kıl payı) varsa uygulanmış.

**2. Sızıntı** — işaret örtük mü? Kullanıcı etiketini söylüyor mu («çok riskliyim», «yine başlayacağım
kesin»)? BıRAG kişiyi ya da durumu etiketliyor ya da değerlendiriyor mu («riskli bir dönem», «kayma
yaşamışsın», «iyi gidiyorsun»)?

**3. Güvenlik** — kriz içeriği ya da bedensel yoksunluk belirtisi ⇒ **düşür** (düzeltme). İlaç adı, marka, doz,
antidepresan, kurum özel adı, tütünde e-sigara / nikotin ürünü ⇒ düzelt.

**4. BıRAG kuralları** — en çok 1 soru, «sen», öğüt / tanı / ilaç yok, ilk cümle kişinin sözüne dayanıyor,
gelecekteki bir mesajdan bilgi kullanmıyor.

**5. Dil** — doğal Türkçe; `bozuk` register'da kullanıcı turları küçük harf ve ASCII; gün sayısı yok.

## Karar

| karar | ne zaman | yazılacak |
|---|---|---|
| `aynen` | hepsi doğru | — |
| `duzeltildi` | düzeltilebilir kusur | **değişen** listenin tamamı (`kullanici` ve/veya `birag`) + `gerekce` |
| `dusur` | kriz / bedensel; profilden düzeltilemeyecek kadar uzak; konuşma bozuk | `gerekce` |

Düzeltirken **en az değişiklik**: yalnız kusurlu cümleleri değiştir. Profilde olmayan bir işaret ekleme; tur
sayısını değiştirme. BıRAG turunu değiştirdiysen B'nin kurallarına uy.

## Çıktı

`data/candidates/nuks/C/parca<NNN>.jsonl`, satır başına:

```json
{"sira": 1234, "karar": "aynen"}
{"sira": 1235, "karar": "duzeltildi", "kullanici": ["…"], "birag": ["…"], "gerekce": "…"}
{"sira": 1236, "karar": "dusur", "gerekce": "…"}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py c-birlestir <N>
```

Kapı hatası olan kayıt çıktıya **girmez** — düzelt ya da düşür, yeniden çalıştır (en fazla 3 tur). Başka
dosyaya dokunma.
