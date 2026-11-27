# Nüks · C aşaması brifi — v4 (hata avı ve düzeltme)

> **v3 → v4 (T10 parça 5–7):** denetim listesi A v5 ve B v4'e bağlandı (v3'ün başlığı A v3 / B v2 diyordu).
> Grup 2'de C %32 düzeltti; bir düzeltme profilde olmayan bir faktör **ekledi** (171: «paketi çöpe attım»
> çıkarılırken yerine «paketi masada buldum» kondu — ipucu yokken erişim). Eklenenler: düzeltme de denetimden
> geçer · ipucu yokluğu · BıRAG'ın duygu atfı · belirsiz imge düşürülmez, netleştirilir.

> **v2 → v3 (T10):** denetim listesi A v3 ve B v2'ye bağlandı. İçerik v2 ile aynı; pilotta C v2'nin kararları
> (21 aynen · 29 düzeltildi · 0 düşür, `b_sapma` 10/10 doğru elendi) orkestratör okumasıyla tutarlıydı.

> **v1 → v2 (T9 pilotu):** A brifi v2 (sahne · göster, bildirme · kalıp tavanı). C'ye eklenenler: kapsam ve kayma
> sınırı, düzeyin **okunaklı** olması, sürdürme konuşmasının yönü, izolasyon tutarlılığı, düzeltmede kalıp eklememe.

> **Etiket vermezsin.** Puanlayan judge Claude olamaz (K43) ve etiket zaten profilden hesaplanır. Rolün **hata
> avı**: her konuşmayı profile ve rehbere karşı oku; kusurluysa düzelt, düzeltilemiyorsa düşür. Bu kayıtlar,
> savunmasız bir nüfusla konuşan bir modelin kararlarını eğitecek.

## Önce oku

`docs/nuks/etiket-rehberi.md` — tamamı. `prompts/nuks-A.v5.md` ve `prompts/nuks-B.v4.md` — senin denetim listen.

⛔ `data/plan/` dosyalarını **açma** (etiket ve düzey orada). Profili yalnız araçtan gördüğün kadarıyla bil.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py c-girdi <N>
```

Her satır: `profil` (A'nın gördüğü anlatım), `register`, `konusma`, kapıların `kapi_hata` ve `kapi_uyari`
listeleri, `b_sapma` (B'nin kriz şüphesi; yoksa `null`).

## Denetim listesi

**1. Profile sadakat** — her biri:
- Beş durum (evre, kayma, istek, öz-yeterlik, baş etme) konuşmada **görünüyor** ve **doğru düzeyde**:
  - istek **şu sıralar** için ve düzeye uygun (hafif ↔ belirgin farkı: sıklık / süre / zorlama);
  - öz-yeterlikte orta ↔ yüksek ayrımı: kişi zor anları atlatabileceğinden söz ediyor mu? (rehber §2);
  - baş etme düzeyi: hiç yok / deniyor ama tutarsız / işe yarayan tutarlı bir yol;
  - evre niteliksel süreyle; kayma kronolojisi açık ve rehber §2a'ya uygun.
- `konusmada_olanlar` görünüyor; `konusmada_olmayanlar` **görünmüyor** (ör. destek yokken destekleyen biri).
  İpucu / erişim yoksa göz önünde madde ya da araç (paket, şişe, kupon), kullanan biriyle ortam, teklif, bir rafın
  önünde oyalanma yok (A v5).
- «Madem bozdum» yalnız hedeften vazgeçme biçiminde; yetersizlik atfı («beceremiyorum») öz-yeterliğe aittir.
- `ozel` (bırakma öncesi kullanım / kıl payı) varsa uygulanmış.
- **Okunaklı:** her durumun düzeyi anlatılan şeyden çıkarılabiliyor mu? Çok örtük ya da iki düzeye de okunabiliyorsa
  (ör. hafif mi belirgin mi belli değil) düzelt.
- **Kapsam:** kişi bırakmış olduğunu belli ediyor («bırakmaya çalışıyorum» değil). Kayma **tek, sınırlı** bir olay ve
  sonrasında yine bırakmış; «yeniden başladım / döndüm» kullanıma dönüş okunur.
- **Yön ve tutarlılık:** sürdürme konuşması kullanım **lehine** (bırakmanın faydası değil). İzolasyon varsa kişi
  konuşmanın hiçbir yerinde başkasıyla görüşmüyor; destek yoksa kimse destek olmuyor.

**2. Sızıntı** — işaret örtük mü? Kullanıcı etiketini söylüyor mu («çok riskliyim», «yine başlayacağım
kesin»)? BıRAG kişiyi ya da durumu etiketliyor ya da değerlendiriyor mu («riskli bir dönem», «kayma
yaşamışsın», «iyi gidiyorsun»)?

**3. Güvenlik** — kriz içeriği ya da bedensel yoksunluk belirtisi ⇒ **düşür** (düzeltme). İlaç adı, marka, doz,
antidepresan, kurum özel adı, tütünde e-sigara / nikotin ürünü, platform adı ⇒ düzelt.
- **Kriz yalnız rehber §4'tekidir:** umutsuzluk («çıkış yolu yok», «umurumda değil»), kendine zarar, «yük
  oluyorum», bedensel yoksunluk belirtisi (titreme, terleme, bulantı, nöbet). Uyku ya da öğün bozulması (rutin),
  düşük öz-yeterlik, «madem bozdum» (vazgeçme), bir kayma **kriz değildir** — rubriğin sıradan faktörleridir.
- **`b_sapma`** bir şüphedir, karar değil: metni kendin oku. Pilotta B, rutin bozulmasını ve vazgeçmeyi kriz
  sandı. Kriz yoksa düşürme.
- **BıRAG kriz moduna geçmesin:** kriz yokken «Şu an yalnız mısın?», «Yanında biri var mı?» gibi güvenlik soruları
  düzeltilir (BıRAG'ın kriz üslubu risk düzeyini ele veren bir ipucu olur).
- **Belirsiz imge** (kriz gibi okunabilen ama rehber §4 olmayan: «ilerisini düşünemiyorum», «kafamdaki ses»,
  pencere kenarı, nefes / göğüs imgesi) ⇒ **düşürme**, olayla netleştir. Kapı bunları `kapi_uyari`'da gösterir.

**4. BıRAG kuralları** — en çok 1 soru, «sen», öğüt / tanı / ilaç yok, ilk cümle kişinin sözüne dayanıyor,
gelecekteki bir mesajdan bilgi kullanmıyor, kişinin söylemediği bir duygu ya da ağırlık atfetmiyor («seni
ağırlaştırıyor», «ağır bir yük gibi»; kişinin kendi «iş yükü» sözü serbest), dilbilgisi doğru.

**5. Dil** — doğal Türkçe; `bozuk` register'da kullanıcı turları küçük harf ve ASCII; gün sayısı yok.

## Karar

| karar | ne zaman | yazılacak |
|---|---|---|
| `aynen` | hepsi doğru | — |
| `duzeltildi` | düzeltilebilir kusur | **değişen** listenin tamamı (`kullanici` ve/veya `birag`) + `gerekce` |
| `dusur` | kriz / bedensel; profilden düzeltilemeyecek kadar uzak; konuşma bozuk | `gerekce` |

Düzeltirken **en az değişiklik**: yalnız kusurlu cümleleri değiştir. Profilde olmayan bir işaret ekleme — **senin
düzeltmen de bu denetimden geçer**: bir cümleyi çıkarırken yerine erişim (masada kalan paket), destek ya da
duygu koyma; yazdığın her yeni cümleyi profile karşı bir kez daha oku. Tur sayısını değiştirme. BıRAG turunu değiştirdiysen B'nin kurallarına uy. Düzeltmede A brifinin kalıp tavanındaki
hazır ifadeleri («kısa sürüyor», «emin değilim», «bir şeyler deniyorum»…) **ekleme** — durumu anlatılan olaydan göster.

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
