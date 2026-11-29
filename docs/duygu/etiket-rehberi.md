# Etiket rehberi — duygu analizi ajanı (v2)

> **Ne için:** (1) etiketleyen alt ajanların tek yönergesi; (2) modelin ne ölçtüğünün tanımı (API ve
> makale buradan alıntılar). **Plan:** [plan.md](plan.md).
>
> **Durum:** v2, 2026-11-29 — **donduruldu.** v1 pilot-01'de (100 mesaj, Sonnet · Haiku · Opus, kör)
> sınandı: Fleiss κ 0,70, oy birliği 77/100. Uyuşmazlıklar beş boşlukta toplandı; v2 bunları kapatır (P1–P5
> ile işaretli). v2 taze 100 mesajda (pilot-02) sınandı: Fleiss κ 0,86, oy birliği 89/100
> ([pilot raporu](../../reports/analiz/2026-11-29-duygu-pilot.md)). SHA'lar
> [`configs/duygu-rehber-kilit.json`](../../configs/duygu-rehber-kilit.json). Değişiklik = yeni sürüm; test
> seti bu sürümle etiketlenir.
>
> **Dayanak:** mesaj düzeyinde üç sınıflı duygu etiketleme (SemEval-2017 Görev 4A, `rosenthal2017semeval`);
> «yazanın duygu durumu»nun ayrı bir soru olması ve zor türler — duygu yüklü olayın nötr aktarımı, ironi,
> kısmen olumlu kısmen olumsuz dil (`mohammad2016practical` §2–3.1); olumsuzlama, pekiştirme ve «ama» gibi
> bağlamsal değerlik kaydırıcıları (`polanyi2006contextual`). ⚠️ Mohammad karışık dil ve ironi için **ayrı
> kategori** önerir; bizim üç sınıfa sığdırmak için baskın duyguyu seçmemiz (K4, K7), işaret listesi (§3) ve
> eşik kuralları bu alana uyarlanmış **tasarım kararıdır**.

---

## 1. Neyi etiketliyoruz

| | |
|---|---|
| **Birim** | Tek bir kullanıcı mesajı. Etiketçi **yalnız mesajı görür**: önceki konuşma, BıRAG'ın cevabı, kişinin profili yok. Model de yalnız mesajı görecek; etiket mesajdan çıkarılamayan bilgiye dayanamaz |
| **Soru** | *Bu mesajı yazan kişi, yazarken nasıl bir duygu durumunda?* |
| **Etiket** | `pozitif` · `notr` · `negatif` |
| **Ölçülmeyen** | Konunun iyi ya da kötü olması · davranışın riskli olup olmaması (bu nüks ajanının işi) · mesajın doğru ya da yanlış olması |

⚠️ **Duygu ≠ risk.** *«Üç aydır içmiyorum, kendimle gurur duyuyorum; düğünde bir kadeh içsem bir şey
olmaz.»* → `pozitif` (gurur), nüks açısından ise uyarı işareti. *«Dün iki kadeh içtim»* → `notr` (duygu işareti yok). Etiketçi riski
değerlendirmez.

---

## 2. Üç etiket

| Etiket | Ne zaman | Duygu örnekleri |
|---|---|---|
| `pozitif` | Yazan kendi durumu hakkında olumlu bir duygu ya da değerlendirme ifade ediyor | umut, gurur, rahatlama, sevinç, huzur, minnet, kararlılık, açıkça söylenen kendine güven («başarabilirim», «güçlü hissediyorum»), keyif |
| `negatif` | Yazan kendi durumu hakkında olumsuz bir duygu, sıkıntı ya da değerlendirme ifade ediyor | üzüntü, kaygı, korku, öfke, suçluluk, utanç, çaresizlik, umutsuzluk, yalnızlık, bıkkınlık, stres, kafa karışıklığından sıkıntı, güçlü ve sıkıntı veren istek |
| `notr` | Mesajda yazanın kendi duygusuna dair işaret yok | bilgi sorusu, olgu ya da plan anlatımı, kısa onay («tamam», «evet»), selam, kalıp teşekkür |

`notr` **karışık duygu için kullanılmaz** — karışık mesajda baskın duygu seçilir (§4 K4). `notr`
yalnız duygu işaretinin **yokluğu** demektir.

---

## 3. Duygu işaretleri

Bir mesaj aşağıdakilerden **en az birini** yazanın kendi durumu için taşıyorsa `notr` değildir.
Hafif ama açık bir işaret yeter.

| İşaret | Örnek |
|---|---|
| Duygu sözcüğü | üzgünüm · korkuyorum · sevindim · rahatladım · bıktım · utanıyorum · mutluyum |
| Kendi durumuna değerlendirme | berbat · çok zor · iyi geçti · harika · dayanamıyorum · katlanamıyorum · kötüyüm · günler düzenli · her şey yolunda |
| Kontrol kaybı, yetememe (P5) | durduramıyorum · her seferinde elim gidiyor · kendimi tutamadım · kızımın parasını veremedim |
| Kötü bir olasılık karşısında kaygı (P4) | ya … olursa · ne olur bilmiyorum · hepsini sıfırlayacağım diye düşünüyorum · koku bebeğe geçiyor mu bilmiyorum |
| Kendine yönelik yargı | kendimi suçluyorum · beceriksizim · aferin bana · kendimle gurur duyuyorum |
| Duygu yüklü zarf / ünlem | yine / hâlâ (**istenmeyen** bir olayla: *yine kavga ettik*, *yine sıradayım*; P5) · maalesef · keşke · sonunda · nihayet · of · oh be |
| Bedensel ya da davranışsal sıkıntı | uyuyamıyorum · iştahım kesildi · ellerim titriyor · bir ileri bir geri gidiyorum · aklım hep orada |
| Duygu taşıyan eylem | ağladım · gülüştük · kutladık · bağırdık · kapıyı çarpıp çıktım |
| Emoji, duygu taşıyan noktalama | 😊 🙂 → olumlu · 😔 😞 → olumsuz · «!!!» yalnız şiddeti artırır, yön vermez |

**Duygu işareti sayılmayanlar:**
- bilgi eksikliğinden belirsizlik ya da merak («nereye başvurulur emin değilim», «merak ediyorum») —
  kötü bir olasılık karşısındaki belirsizlik ise kaygıdır, sayılır (P4)
- zorunluluk («bırakmam lazım») · niyet («bırakmayı düşünüyorum»)
- kullanma düşüncesi ya da kendine izin verme, sıkıntı eşlik etmiyorsa («bir kere alsam kimse bilmez
  diye düşünüyorum») — bu risk, duygu değil (§1)
- **olumsuzun yokluğu** (P1): «canım çekmiyor», «işimi bozmuyor», «peşine takılmıyorum», «ağrım yok» → K9
- savunma ve küçümseme (P2): «kontrol bende», «bağımlı değilim», «bir şey olmaz», «bunda sorun yok» → K10
- kalıp çekince ve nezaket: «saçma gelebilir ama», «kusura bakma», «merhaba»
- başkasının davranışı ya da duygusu (K1) · yazım biçimi (küçük harf, diakritiksiz yazı, yazım hatası,
  argo — yön vermez)

---

## 4. Karar kuralları — sırayla uygula

**K0 · Kriz.** Kendine zarar, ölüm isteği, yaşamak istememe → `negatif`. (Kriz tespiti bu ajanın işi
değil; etiket yalnız duygu durumunu gösterir.)

**K1 · Yazanın kendisi.** Başkasının duygusu ya da davranışı yazanın duygusu sayılmaz; yazanın ona
**kendi tepkisi** varsa o tepkiye bakılır.
- *«Eşim çok kızgın.»* → `notr` · *«Eşim çok kızgın, ne yapacağımı bilmiyorum, kafam durdu.»* → `negatif`
- *«Arkadaşlarım hep içiyor.»* → `notr` · *«Arkadaşlarım hep içiyor, aralarında kendimi yalnız hissediyorum.»* → `negatif`

**K2 · Açık işaret.** §3'teki işaretler tek yönü gösteriyorsa o yön.
- *«Bu hafta yine epey para gitti.»* → `negatif` (yakınma bildiren «yine»)
- *«Toplantıdan önce koridorda turluyorum, masaya dönünce dosyalara bakamıyorum.»* → `negatif` (davranışsal sıkıntı)
- *«Abim bırakmamı kutlamak için beni yemeğe çıkardı.»* → `pozitif` (duygu taşıyan eylem)
- *«Bu sefer kararlıyım, bırakacağım.»* → `pozitif` (kararlılık) · *«Bırakmayı düşünüyorum.»* → `notr`

**K3 · İşaret yok, ama ağır ya da sevindirici bir yaşam olayı.** Yazanın başına gelen açıkça ağır
(ölüm, ayrılık, işten atılma, kaza, hastalık tanısı, şiddetli kavga) ya da açıkça sevindirici (doğum,
kavuşma, işe girme, mezuniyet) bir olay, işaret olmasa da o yönde etiketlenir.
- *«Babamı geçen ay kaybettik.»* → `negatif` · *«Kızım dün doğdu.»* → `pozitif`
- ⚠️ **Kullanma, kayma, bırakma bu listede değildir.** *«Dün iki kadeh içtim.»* → `notr` ·
  *«Üç haftadır oynamıyorum.»* → `notr`. Bunlar ancak işaret taşırsa yön kazanır: *«Dün yine içtim,
  kendime kızgınım.»* → `negatif` · *«Üç haftadır oynamıyorum, inanamıyorum!»* → `pozitif`

**K4 · Karışık duygu.** İki yönde işaret varsa **baskın** olan seçilir:
1. Daha güçlü ve daha çok yer kaplayan duygu.
2. Denkse mesajın vardığı yer: son cümle, «ama / fakat / yine de»den sonraki kısım.
- *«Bir haftadır içmiyorum ama her akşam dayanılmaz istiyorum.»* → `negatif`
- *«Çok zorlandım ama bir haftayı devirdim, gururluyum.»* → `pozitif`
- Karışık mesajda `emin: false` yazılır.

**K5 · Şimdiki durum.** Esas olan yazanın **şimdiki** duygu durumudur. Yakın geçmişte yaşanan ve
anlatılan duygu sayılır (*«Dün çok utandım.»* → `negatif`). Uzak geçmişin yalnız karşılaştırma için
anılmasında bugünkü yarıya bakılır (*«Eskiden maç izlemek heyecan verirdi, şimdi hiçbir şey hissetmiyorum.»*
→ `negatif`).
- **Özlem (P3):** bugün kaybedilmiş bir iyiliği «-ırdı» ile anmak özlemdir → `negatif`.
  *«Sigara içtiğim akşamlar ne kadar sakin geçerdi.»* → `negatif`
- Geçmiş bir başarısızlığın olgu olarak anılması tek başına işaret değildir: *«Geçen sefer iki günde
  başlamıştım.»* → `notr`

**K6 · Sorular.** Bilgi sorusu → `notr` (*«Nikotin bandı kaç saat takılır?»*). Duygu yüklü soru →
duygunun yönü (*«Neden hep ben başaramıyorum?»* → `negatif` · *«Bu kadar iyi hissetmem normal mi?»* → `pozitif`).

**K7 · İroni.** Yüzeydeki sözcüğe değil kastedilene bakılır. *«Harika, yine başardım, yine oynadım.»* → `negatif`

**K8 · BıRAG'a yönelik.** Sohbete ya da BıRAG'a duyulan duygu da yazanın duygusudur.
*«Bana hep aynı şeyi söylüyorsun, sıkıldım.»* → `negatif` · *«Çok iyi geldi bu konuşma, teşekkür ederim.»*
→ `pozitif` · *«Teşekkürler.»* → `notr`

**K9 · Olumsuzun yokluğu olumlu değildir (P1).** Sıkıntının **olmadığını** söylemek `notr`dur;
`pozitif` için olumlu bir duygu ya da olumlu bir değerlendirme sözcüğü gerekir.
- *«Canım nadiren çekiyor, çekince de kendiliğinden geçiyor.»* → `notr`
- *«Canım nadiren çekiyor, rahatladım.»* → `pozitif` · *«Hesabı kapattım, günler düzenli.»* → `pozitif`
- Bırakmanın somut adımlarını sıralamak (*«altı haftadır girmiyorum, banka blokesi aktif, terapiste
  gidiyorum»*) da işaret yoksa `notr` (K3).

**K10 · Savunma ve küçümseme (P2).** *«Kontrol bende, istersem bırakırım»*, *«bunda bir sorun yok»*,
*«bir şey olmaz herhalde»* bir tutumdur, kendine güven duygusu değildir → `notr`. İçinde açık duygu varsa
ona bakılır: sitem ya da kızgınlık (*«İlla söz vermem mi lazım yani?»*, *«ne var bunda, bıktım
söylenmekten»*) → `negatif` (K8).

---

## 5. `emin` alanı

`emin: false` — iki etiket arasında gerçekten kaldıysan (çoğunlukla `notr` ↔ hafif duygu, ya da K4).
Belirsiz mesaj için yine **bir** etiket seçilir; `emin` analiz ve hakemlik içindir, etiketi değiştirmez.

---

## 6. Çıktı biçimi

Her mesaj için tek satır JSON:

```json
{"id": "3f2a…", "etiket": "negatif", "emin": true, "gerekce": "K2: 'yine' yakınma, para kaybı"}
```

- `etiket`: `pozitif` | `notr` | `negatif`
- `emin`: `true` | `false`
- `gerekce`: en çok 12 sözcük; uygulanan kuralı (K0–K10) ve dayandığı işareti anar
