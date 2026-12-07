# BıRAG API'leri — mobil / backend ekibi için giriş

Uygulama BıRAG ile **yalnız koordinatör** üzerinden konuşur. Öteki dokümanlar ayrıntı ve sonuçların anlamı
içindir.

| Sıra | Doküman | Ne için |
|---|---|---|
| 1 | **[KOORDINATOR-API.md](KOORDINATOR-API.md)** | **Entegrasyon.** Uçlar, örnek kod, kriz seviyeleri, süreler, hatalar |
| 2 | [API.md](API.md) | Sohbet parametrelerinin ayrıntısı (`max_tokens`, `temperature`, stream). Adres olarak artık koordinatör kullanılır |
| 3 | [DUYGU-API.md](DUYGU-API.md) | Duygu etiketlerinin (`pozitif` · `notr` · `negatif`) anlamı; ruh hali takibi |
| 4 | [NUKS-API.md](NUKS-API.md) | Nüks sonucunun anlamı, ne zaman çağrılacağı ve nasıl kaydedileceği. Adres olarak artık koordinatörün `/v1/oturum-kapat` ucu kullanılır |

**Üç kural:**

1. API anahtarı **backend'de** durur, mobil uygulamaya gömülmez.
2. Sohbet modelini ve nüks servisini **doğrudan çağırmayın**; her şey koordinatörden geçer (kriz katmanı orada).
3. Nüks sonucu ve kriz kayıtları **kullanıcıya gösterilmez**; dahili kayda yazılır.

> ℹ️ Kapalı pilot testlerde kullanılabilir. Genel kullanıma açılış, kriz katmanının uzman onayından sonra.

Uçtan uca test: `uv run deploy/modal/uctan_uca_test.py` (anahtar `BIRAG_API_KEY` ortam değişkeninde).
