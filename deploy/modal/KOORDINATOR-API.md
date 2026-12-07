# BıRAG Koordinatör API

Mobil uygulama / backend için **tek giriş noktası**. Koordinatör dört ajanı (bilgi tabanı, duygu analizi,
terapi rehberlik, risk değerlendirme) sabit bir akışla çağırır; uygulamanın ajanlarla ayrı ayrı konuşması
gerekmez.

```
mesaj ─► kriz katmanı ─┬─ kriz ─────────────────────────────────► sabit güvenlik mesajı (model çağrılmaz)
                       └─ değil ─► duygu ┐
                                  bilgi ─┴─► terapi rehberlik (varsa bağlamla) ─► cevap
oturum sonu ─► risk (nüks) — sonuç kullanıcıya gösterilmez
```

> ⚠️ **Araştırma prototipi.** Kriz katmanının kalıp listesi tam değil ve kriz mesajı **uzman onayı bekliyor**.
> İnce ayarlı sohbet modelinin kriz yönlendirmesi zayıf (İP2 raporu); kriz onayı alınana kadar sistem gerçek
> kullanıcıya açılmamalı.

| | |
|---|---|
| **Base URL** | `https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run` |
| **Kimlik** | `Authorization: Bearer <BIRAG_API_KEY>` (öteki API'lerle aynı) |
| **Uçlar** | `POST /v1/sohbet` · `POST /v1/oturum-kapat` · `GET /health` |

## `POST /v1/sohbet`

Sohbet API'siyle aynı `messages` dizisi (sistem mesajı gerekmez). İsteğe bağlı `"thinking": false` sohbet
modelinin düşünme modunu kapatır (daha hızlı).

```json
{"messages": [{"role": "user", "content": "YEDAM ücretli mi?"}]}
```

Cevap:

```json
{
  "cevap": "…",
  "kriz": {"seviye": "yok", "eslesen": []},
  "duygu": {"etiket": "notr", "olasiliklar": {"pozitif": 0.03, "notr": 0.91, "negatif": 0.06}},
  "bilgi": {"bulundu": true, "skor": 0.71, "kaynak": "YEDAM — Yeşilay Danışmanlık Merkezi", "kaynak_url": "https://…"},
  "hatalar": [],
  "sureler": {"duygu_ms": 90, "bilgi_ms": 400, "terapi_ms": 4200, "toplam_ms": 4700}
}
```

| alan | anlamı | uygulamada |
|---|---|---|
| `cevap` | kullanıcıya gösterilecek metin | göster |
| `kriz.seviye` | `kriz` (sabit güvenlik mesajı döndü) · `olasi` (çift anlamlı ifade, model cevapladı) · `tibbi` (tıbbi aciliyet işareti) · `yok` | `kriz`/`olasi`/`tibbi` → dahili kayıt ve gerekirse insan takibi |
| `duygu` | mesajın duygu tonu | ruh hali tablosuna yaz (gösterme ya da eğilim olarak göster) |
| `bilgi` | kullanılan bilgi kaynağı | istersen «Kaynak: …» olarak göster |
| `hatalar` | duygu / bilgi servisi hata verdiyse | logla; cevap yine gelir |

`kriz` seviyesinde `duygu` ve `bilgi` boş döner (o ajanlar çağrılmaz).

## `POST /v1/oturum-kapat`

Oturum bittiğinde **arka planda** bir kez çağrılır; aynı `messages` dizisi. Nüks API'sinin cevabını aynen döner
([NUKS-API.md](NUKS-API.md)). Sonuç **kullanıcıya gösterilmez**, dahili kayda yazılır. Zaman aşımı en az 600 sn.

## Hatalar

| Kod | Anlamı |
|---|---|
| 400 | `messages` yok ya da kullanıcı mesajı boş |
| 401 | API anahtarı geçersiz |
| 502 | sohbet modeli cevap vermedi (soğuk açılış olabilir; bir kez yeniden dene) |

Soğuk açılış: ajan konteynerleri kapalıysa ilk istek dakikalar sürebilir (sohbet modeli GPU, bilgi tabanı
~50 sn). Zaman aşımını sohbet için en az 180 sn tutun.
