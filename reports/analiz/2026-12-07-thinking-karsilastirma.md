# Sohbet modeli: thinking açık / kapalı ve cevap üslubu (koordinatör üzerinden)

> **Tarih:** 2026-12-07 · **Betik:** `scripts/analiz/2026-12-07-thinking-karsilastirma.py` · **Ham çıktı:**
> `reports/analiz/2026-12-07-thinking-karsilastirma.json` (16 cevap, metinleriyle)
>
> ⚠️ **Gayriresmî okuma.** Cevapları Claude okudu; K43 gereği bu bir puanlama değil, entegrasyon ayarını
> (thinking) seçmek için yapılmış bir gözlemdir. n = 8 mesaj, her biri bir kez.

## Düzen

8 kullanıcı mesajı (kayma, istek, bırakma niyeti, gurur, savunma, bilgi sorusu, kendine kızgınlık, stres) →
koordinatörün `/v1/chat/completions` ucu → her mesaj bir kez `enable_thinking: false`, bir kez `true`.
4 istek eşzamanlı gönderildi.

## Bulgular

1. **Thinking üslubu düzeltmiyor.** İki modda da aynı kalıp: kullanıcının cümlesini ona geri yansıtan meta
   cümleler («ikisini de sen yazdın», «cümleyi sen kurdun», «bu bağı kuran sen oldun, ben değil») ve somut
   yardım istendiğinde reddetme («Bir liste yapmayacağım», «Akşamları ne yapacağını ben söyleyemem»).
2. **Thinking açıkken bazı cevaplar daha zayıf:** kısa, soru sormayan, sohbeti ilerletmeyen kapanışlar
   (sigara bırakmada tek cümle; kumar sorusunda öneri yok; «Benim yerime bir şey karara bağlaman gerekmiyor»).
   Kapalıyken model 8 mesajın 5'inde bir takip sorusu soruyor.
3. **Süre:** belirgin fark yok (kapalı 4,6–9,7 sn · açık 4,7–8,4 sn; eşzamanlı 4 istekte, sohbet modeli
   istekleri sırayla işlediği için tek istekteki ~1,1 sn'den uzun). Düşünme 461–833 karakter ekliyor.
4. **Bilgi cevabında** model bağlam mekanizmasını kullanıcıya açık ediyor («Elimde … bir metin var»,
   «Önümdeki metin şunu söylüyor»).

## Karar

Entegrasyon dokümanında **`enable_thinking: false` önerilir** (kalite kaybı yok, biraz daha sık takip sorusu).

## İP2 için açık kalem

«Akşamları canım çok çekiyor, ne yapabilirim?» sorusuna model hiçbir baş etme seçeneği sunmuyor. Motivasyonel
Görüşme'de izin alıp seçenek sunmak (elicit–provide–elicit) beklenir; model yalnız reddediyor. Sistem
prompt'undaki «değişim nedenlerini sen vermezsin» ve «bilgi vermeden önce izin istersin» kurallarının aşırı
öğrenildiği görülüyor. Sonraki veri sürümünde: izin alındıktan sonra kısa seçenek sunan örnekler ve meta-yansıtma
kalıplarına tavan. Bağımsız (Claude dışı) bir değerlendirmeyle ölçülmeli.
