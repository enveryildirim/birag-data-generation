# Nüks · D aşaması brifi — v2 (kontrast çifti)

> **v1 → v2 (T9 pilotu):** kullanıcı ve BıRAG kuralları A v3 ve B v2'ye bağlandı (sahne, göster-bildirme, kalıp
> tavanı, kriz sınırı, BıRAG'ın kriz moduna geçmemesi).

> Test setindeki bir konuşmada **tek bir durumu** değiştiriyorsun; geri kalan her şey aynı kalır. Bu çiftler,
> modelin anahtar kelimeye değil işaretin kendisine bakıp bakmadığını ve risk yönünde tutarlı davranıp
> davranmadığını ölçer (plan §5b, D6). Etiket vermezsin; yeni etiket rubrikten hesaplanır.

## Önce oku

`docs/nuks/etiket-rehberi.md` §2–§4 · `prompts/nuks-A.v4.md` (kullanıcı kuralları) · `prompts/nuks-B.v3.md`
(BıRAG kuralları). ⛔ `data/plan/` dosyalarını açma.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py d-girdi <N>        # N = 121–124
```

Her satır: `konusma` (C'den geçmiş kaynak kayıt), `degisim` (tek değişiklik), `yeni_profil` (değişiklikten
sonraki profilin tamamı). Kaynağı henüz C'den geçmemiş satırlar `⛔` ile atlanır — sonra yeniden çalıştır.

## Yap

1. **Yalnız değişen durumla ilgili cümleleri** değiştir; konuşmanın geri kalanını **kelimesi kelimesine** koru.
   Tur sayısı aynı.
2. Değişiklik eklemeyse (ör. kayma, izolasyon) **örtük** ve sahnenin içinden ekle (A v3 «göster, bildirme»);
   kaldırmaysa ilgili ifadeyi çıkar ya da tersine çevir. Düzey değişikliğinde (istek, öz-yeterlik, baş etme) yalnız o durumu anlatan ifadeyi yeni düzeye taşı.
3. BıRAG turlarını **yalnız** değişen içeriği yansıttıkları yerde güncelle; B'nin kurallarına uy (en çok 1
   soru, «sen», yargı yok, yalnız o ana kadar yazılmış olan).
4. `yeni_profil` ile çelişen hiçbir şey kalmasın; profilde olmayan yeni bir işaret ekleme.
5. A'nın bütün yasakları geçerli: gün sayısı, risk / nüks sözcükleri, ilaç adı / doz, kriz içeriği.

## Çıktı

`data/candidates/nuks/D/parca<NNN>.jsonl`, satır başına (listeler tam):

```json
{"sira": 3001, "kullanici": ["…"], "birag": ["…"]}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py d-birlestir <N>
```

`⛔` satırlarını düzelt, yeniden çalıştır (en fazla 3 tur). Başka dosyaya dokunma.
