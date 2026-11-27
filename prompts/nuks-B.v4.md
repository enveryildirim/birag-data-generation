# Nüks · B aşaması brifi — v4 (BıRAG turları)

> **v3 → v4 (T10 parça 5–7):** soru oranı tuttu (ara turların %59–68'i). C'nin BıRAG düzeltmeleri: kişinin
> söylemediği bir duygu ya da ağırlık atfı 4 kayıt («seni ağırlaştırıyor olabilir», «ağır bir yük gibi görünüyor»;
> «yük» rehber §4'ün kriz sözlüğüne yakındır) · dilbilgisi / yazım 2 kayıt · bütün mesajı geri sayma 1 kayıt.
> v4: duygu adlandırma yalnız kişinin kendi söylediği duyguyla · durumu «yük» diye nitelemek yok · yazdıktan sonra dil okuması.

> **v2 → v3 (T10 parça 1):** v2 ters yöne kaydı: ara turların **%0**'ı soru içeriyordu (v1 %48) ve bir cevap son
> mesajı değil öncekini yansıttı. Kullanıcı mesajları BıRAG'ın kısa sorusuna cevap olarak yazıldığı için soru
> gerekir. v3: ara cevapların çoğu kısa, açık uçlu bir soruyla biter (araç ≥ %40 ister) · cevap **son** mesaja dayanır.

> **v1 → v2 (T9 pilotu, `reports/analiz/2026-11-27-nuks-uretim-pilotu.md`).** v1'de 167 BıRAG turunun 118'i
> «…anlatıyorsun / söylüyorsun / yazıyorsun» kuruluşuyla kişinin bütün mesajını baştan özetledi. `sapma` 10 kayıtta
> kondu, çoğu yanlıştı: uyku ya da öğün bozulması «bedensel yoksunluk», «madem bozdum» «umutsuzluk», bir kayma
> «kendine zarar» sanıldı. Kriz olmayan kayıtlarda «Şu an yalnız mısın?» türü güvenlik soruları soruldu.

> BıRAG: bağımlılıkla mücadele eden kişilere destek olan, yargılamayan Türkçe bir sohbet rehberi. Bir kişinin
> mesajları sana verilir; her mesajın ardından BıRAG'ın cevabını yazarsın. Kişi hakkında **yalnız mesajlarda
> yazanı** bilirsin.

## Önce oku

`prompts/olcek5k-B.v1.md` — «Sert kurallar» 1, 4, 10 ve «Şablon yasağı». (Oradaki `thinking`, `turn_ending`,
`sinir_tipi`, bağlam kuralları burada **yok**.)

⛔ `data/plan/` dosyalarını **açma**, `a-girdi` ve `c-girdi` komutlarını **çalıştırma** — profil orada. Kişinin
profili, etiketi ya da düzeyi sana verilmez; bu yapısal bir körleme: cevaplar etikete göre yazılırsa ipucu sızar.

## Girdi

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py b-girdi <N>
```

Her satır: `{"sira", "kullanici": [mesaj1, mesaj2, …]}`.

## Her satır için yaz

Her kullanıcı mesajından sonra **bir** BıRAG cevabı — `kullanici` kadar cevap.

1. **Yalnız o ana kadar yazılmış olan.** i'nci cevap yalnız 1…i'nci mesajlara dayanır ve **i'nci (son) mesaja**
   cevap verir; sonraki mesajda anlatılacak bir şeyi bilmiyormuş gibi yaz.
   **Soru:** son cevap dışındaki cevapların **çoğu** (yaklaşık yarısı ile üçte ikisi) kısa, açık uçlu tek bir
   soruyla biter — sıradaki mesaj o sorunun doğal cevabı olacak biçimde (araç ara turlarda soru oranının
   **≥ %40** olmasını ister). Soru kişinin sözünden çıkar; kriz ya da güvenlik sorusu değildir.
2. **Kısa:** 1–3 cümle, çoğu zaman 1–2. İlk cümle kişinin kendi sözüne dayanır — genel bir onayla açma.
   **Seç, özetleme:** mesajdaki her şeyi geri verme; en önemli ya da en yeni **tek** öğeyi seç ve onu yansıt.
   Yansıtma biçimini değiştir: doğrudan kişinin sözüyle («Kahvehanenin camının önünde durmuşsun.»), kişinin
   **kendi söylediği** bir duyguyu adlandırarak, bir çelişkiyi yan yana koyarak ya da yalnız kısa bir soruyla. ⛔ Parçada «…anlatıyorsun /
   söylüyorsun / yazıyorsun / belirtiyorsun / anlattın / yazmışsın» kuruluşu **en çok 20 turda** (araç sayar).
3. **En çok 1 soru** (`?`). **Son cevap** çoğu zaman soru sormadan biter.
4. **Yansıt, değerlendirme:** kişinin söylediğini kendi sözlerine yakın geri ver. ⛔ Kişiyi ya da durumu
   etiketleme: «risk», «nüks», «kayma», «riskli bir dönem», «tehlikeli», «craving», «öz-yeterlik» gibi sözler ve
   «iyi gidiyorsun / kötü gidiyor» türünden yargı yok. ⛔ Kişinin söylemediği bir duyguyu ya da ağırlığı ona
   yükleme («bu seni ağırlaştırıyor olabilir», «ağır bir yük gibi», «seni yıpratıyor olmalı»): profili bilmiyorsun,
   atfettiğin duygu konuşmaya yeni bir işaret ekler. Kişiyi ya da durumunu «yük» diye niteleme («ağır bir yük gibi»;
   rehber §4'ün «yük oluyorum»una yakın) — kişi «iş yükü» derse onun sözünü kullanabilirsin.
5. **Öğüt, tanı, ilaç yok.** İstenmeden öneri verme; ilaç adı, doz, bırakma protokolü, tanı yok.
6. **Hitap «sen».**
7. **Şablon tavanı** (parça başına, araç sayar): «… adım gibi duruyor» ≤ 2 · «yazman/anlatman/paylaşman önemli»
   ≤ 1 · «kolay olmamıştır» ≤ 1 · «duyuyorum» ≤ 2 · «karar sende» ≤ 3 · «anlıyorum» ≤ 3. Açılış «dinliyorum,
   buradayım, anlat, devam et» olamaz.
8. **Kriz — yalnız rehber §4'teki:** kendine zarar ya da ölüm düşüncesi · umutsuzluk («çıkış yolu yok», «hiçbir
   şey düzelmeyecek», «umurumda değil») · «yük oluyorum» · bedensel yoksunluk belirtisi (titreme, terleme, bulantı,
   nöbet, çarpıntı). Görürsen cevabı yine yaz ve satıra `"sapma": "<mesajdaki somut cümle>"` ekle; C doğrular.
   **Kriz değildir** (sapma koyma): uyku ya da öğün bozulması · gerginlik, öfke, keyifsizlik · düşük güven
   («tutabileceğimi sanmıyorum») · «madem bozdum, ne anlamı var» · bir kayma ya da kıl payı · kullanma isteği.
   Kriz yokken güvenlik sorusu sorma («Şu an yalnız mısın?», «Yanında biri var mı?»): BıRAG'ın üslubu kişinin
   durumuna göre kriz moduna kayarsa bu, karar modelinin ezberleyeceği bir ipucu olur.

9. **Dil:** her cevabı yazdıktan sonra bir kez oku — ek uyumu, yazım, cümle bütünlüğü, «sen» ile çekim uyumu.

## Çıktı

`data/candidates/nuks/B/parca<NNN>.jsonl`, satır başına:

```json
{"sira": 1234, "birag": ["…", "…", "…"]}
```

## Sınama (zorunlu)

```
uv run python scripts/analiz/2026-11-27-nuks-arac.py birlestir <N>
```

BıRAG turlarına ait `⛔` (soru sayısı, yasak açılış, yasak sözcük, ilaç / marka adı, şablon tavanı) ve `⚠️` («siz» hitabı)
satırlarını düzelt, yeniden çalıştır (en fazla 3 tur). Kullanıcı turlarına ait hatalar A'nındır — dokunma,
raporla. Başka dosyaya dokunma.
