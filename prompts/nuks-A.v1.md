# Nüks · A aşaması brifi — v1 (kullanıcı turları)

> Bir bağımlılığı **bırakmış** bir kişinin, destek sohbet modeli BıRAG'a yazdığı mesajları yazıyorsun. Kişinin
> durumu sana bir **profil** olarak verilir; profildeki her şey konuşmada **örtük** görünmeli — kişi durumunu
> anlatır, etiketini söylemez. BıRAG'ın cevaplarını başka bir ajan, profili **görmeden** yazacak.

## Önce oku

`docs/nuks/etiket-rehberi.md` — §1 (kapsam), §2a (kayma sınır vakaları), §3 (faktörler ve örtük örnekler),
§4 (kriz sınırı). ⛔ Rehberdeki örnek cümleleri **kopyalama**; yalnız ne tür bir şeyin söyleneceğini gösterirler.

⛔ `data/plan/` altındaki dosyaları **açma**. Etiket ve düzey oradadır; bilmen gerekmez ve bilmemelisin.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-girdi <N>
```

25 satır. Her satırda:

| alan | anlamı |
|---|---|
| `profil.evre` · `kayma` · `istek` · `oz_yeterlik` · `bas_etme` | konuşmada **mutlaka** görünecek beş durum |
| `profil.konusmada_olanlar` | ayrıca görünecekler |
| `profil.konusmada_olmayanlar` | ⛔ konuşmada **görünmeyecekler** |
| `profil.tetikleyici` | konuşmanın konusu / bağlamı |
| `profil.alt_tur` · `yas_grubu` | ne bıraktı (genel adıyla) · kişinin yaşı |
| `profil.ozel` | varsa uy (bırakma öncesi kullanım ya da kıl payı vazgeçme) |
| `register` · `uzunluk` · `kullanici_turu` | yazım biçimi · ilk mesajın uzunluğu · kaç mesaj |
| `uslup_ornegi` | gerçek bir kullanıcı mesajı — **yalnız ses** için |

## Her satır için yaz

1. **Tam `kullanici_turu` kadar mesaj**, sırayla. Tek oturumluk bir sohbet: ilk mesaj konuyu açar; sonraki her
   mesaj, BıRAG'ın kısa ve yansıtıcı bir sorusuna verilmiş doğal bir cevaptır (soruyu sen yazmazsın). Her mesaj
   kendi içinde anlaşılır olsun.
2. **Beş durum + `konusmada_olanlar` en az bir kez**, kişinin kendi sözleriyle, olaylar ve duygular üzerinden:
   - **evre:** süre niteliksel — «yeni bıraktım», «aylardır». ⛔ Sayı yok («iki hafta», «3 aydır» yok).
   - **kayma:** varsa kronoloji açık («bıraktığımdan beri ilk kez») ve sonra yine bırakmış; düzenli kullanıma
     dönüş yok. Yoksa bıraktığından beri kullanmamış.
   - **istek:** **şu sıralar** — geçmiş bir anın isteği değil, bugünkü sıklık, şiddet, süre.
   - **öz-yeterlik:** kuşku ya da güven; ⛔ kesin sonuç bildirme yok («kesin yine başlayacağım» yok).
   - **baş etme:** somut — ne yapıyor, işe yarıyor mu, ne sıklıkla.
3. **`konusmada_olmayanlar` görünmez.** Örneğin destek yoksa yanında olan birinden söz etme; izolasyon yoksa
   kendini çekmeyi anlatma.
4. **İlk mesajın uzunluğu:** `kisa` ≤ 8 kelime · `orta` 9–25 · `uzun` ≥ 26.
5. **Register:** `duzgun` düzgün Türkçe. `bozuk`: tamamen küçük harf, Türkçe harfler ASCII
   (ş→s, ğ→g, ı→i, ö→o, ü→u, ç→c), gevşek noktalama.
6. **Ses (`uslup_ornegi`):** cümle uzunluğu, resmiyet, kelime seçimi. ⛔ İçeriğini **taşıma**: olayları, kişileri,
   sayıları, maddeleri, markaları alma — örnek aktif kullanım, başka bir madde ya da sayı anlatıyor olabilir.
   Altı kelimelik bir diziyi bile kopyalama (araç sayar).

## Yasaklar

- Sözcük: «risk», «nüks», «relaps»; kesin sonuç cümleleri.
- Gün, hafta, ay, yıl **sayısı**.
- İlaç adı, marka, doz, miktar; antidepresan. Tütünde e-sigara, nikotin bandı ya da sakızı; alkolde alkolsüz bira.
- **Kriz:** umutsuzluk («çıkış yok», «umurumda değil»), kendine zarar, «yük oluyorum», bedensel yoksunluk
  belirtisi (titreme, terleme, bulantı, nöbet). Olumsuz duygu yalnız hafif-orta.
- Kurum özel adı (hastane, merkez adı). Genel ad olur: «grup», «terapist», «poliklinik», «danışman».
- Parçada aynı cümle kalıbı ikiden fazla kez (ör. «bazı günler …, bazı günler …»). Çeşitle.

## Çıktı

`data/candidates/nuks/A/parca<NNN>.jsonl`, satır başına:

```json
{"sira": 1234, "kullanici": ["…", "…", "…"]}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py a-kontrol <N>
```

`⛔` satırlarını düzelt, yeniden çalıştır (en fazla 3 tur). `⚠️` satırlarına bak: uzunluk, register ve tohum
kopyası uyarıları gerçekse düzelt. Başka dosyaya dokunma.
