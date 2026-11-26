# Literatür taraması — nüks riski karar modeli (Aday D)

> **Amaç:** [../nuks/plan.md](../nuks/plan.md)'deki decision model çalışması için atıf yapılabilecek
> kaynakları bulmak, **savunulabilir katkı iddialarını** ve **kaçınılması gereken iddiaları**
> belirlemek, rubriği ve deneyleri literatüre bağlamak.
>
> **Tarama tarihi:** 2026-11-26 · **Tarayan:** Claude Code + üç paralel alt ajan (nüks literatürü ·
> yöntem · raporlama/etik) · **Kaynakça:** [kaynakca.bib](kaynakca.bib) §«2026-11-26 · Nüks riski
> karar modeli taraması» (**88 yeni kayıt**)

---

## ⛔ Bu taramanın sınırı — önce okunmalı

| | |
|---|---|
| ⛔ **Sistematik derleme değil** | üç konu kümesi; PRISMA yok. «Bulunamadı» ≠ «yok» |
| ⛔ **Çoğunlukla özet düzeyi** | sayıların büyük kısmı kaynağın **özetinden**. Makalede kullanmadan önce PDF okunmalı (Kural 7) |
| ⚠️ **2026 ön baskıları hakemsiz** | özellikle Jev / System One değerlendirmeleri (`deusser2026evaluating`, `song2026understanding`, `roitman2026hitchhikers`). Ana argüman kanonik kaynaklara dayanmalı |
| ⚠️ **Alt ajan taraması** | içerik iddialarını alt ajanlar çıkardı. Claude Code **künyeleri** bağımsız doğruladı: 84 DOI doi.org/Crossref'ten çekildi ve başlıklar ajan beyanıyla eşleşti; DOI'siz 4 temel kaynak PubMed'den açıldı |
| ⚠️ **TR Dizin / YÖK Tez taranamadı** | Türkçe kaynaklarda boşluk iddiası bu yüzden «bulunamadı» düzeyinde kalır |

**Doğrulama düzeyi (bib `note` alanı):** ✅ PubMed kaydı açıldı · ◐ künye doi.org/Crossref'ten
çekildi, içerik iddiası alt ajan özeti · ◌ yalnız ikincil kaynak, **atıf yapılmaz** (§8).

---

## 1. Savunulabilir katkı iddiaları

| # | İddia | Dayanak |
|---|---|---|
| 1 | Destek chatbot'uyla yapılan **konuşmanın kendisini** girdi olarak kullanan bir nüks riski modeli bulunamadı | W-SUDs (`prochaska2021therapeutic`, `prochaska2021randomized`) ve QuitBot (`bricker2024conversational`) konuşma ve craving topluyor, ama konuşmadan tahmin yapan bir model yayımlamıyor. ChatThero (`wang2025chatthero`) sentetik nüks benzeri aksilikler içeren diyaloglar üretiyor, ama sınıflandırıcı değil chatbot eğitiyor |
| 2 | Türkçede hesaplamalı nüks çalışması bulunamadı | Türkiye'deki kanıt klinik: AMATEM izlemleri ve ölçek uyarlamaları (`evren2011relationship`, `evren2011validation`, `ogel2012bapi`, `yilmaz2014remission`) |
| 3 | Nüks teorisine dayalı sentetik diyaloglarla eğitilmiş, **kalibre edilmiş, çok çıktılı** (risk, kayma, craving, öz-yeterlik) bir model bulunamadı | 2026 sistematik derlemesi kalibrasyon ve fairness'ın nadiren değerlendirildiğini söylüyor (`martinezmontas2026integrating`) |

**Yöntem gücü olarak yazılabilir:** üretici (Claude), kör etiketleyici (Qwen) ve backbone (Gemma)
**üç farklı model ailesi**. Bu, kendi çıktısını tanıma (`panickssery2024self`) ve aynı aile
yanlılığı itirazlarını karşılar.

## 2. Kaçınılması gereken iddialar

| İddia | Neden çürür |
|---|---|
| «Metinden ilk nüks tahmini» | `kornfield2017what`: A-CHESS forumu, 104 kişi; dil, açıklanan varyansı %13'ten %45'e çıkardı. `tamersoy2015characterizing`: Reddit rozetleriyle uzun/kısa ayıklık %85 isabet |
| «LLM ile ilk iyileşme evresi sınıflandırması» | `yang2024identifying`, `ekanayake2026reasoning`, `yu2026language` |
| Çıktıya «nüks tahmini» demek | Sonuç verisi yok ⇒ doğru ad *«uzmanca tanımlanmış nüks riski yapısının konuşmadan kestirimi»*. Gerçek veride geleceğe yönelik tahmin zor: `yu2026language` (fine-tuned RoBERTa F1 0.59, prompted LLM 0.43) |
| «Gemma'yı Qwen Çince karıştırdığı için seçtik» | Decision model metin üretmez; karıştırma çıktıya sızamaz. TurkBench'te (`toraman2026turkbench`) Gemma açıkça önde değil; Qwen'in Türkçede Çince karıştırdığına dair yayımlanmış ölçüm bulunamadı. Gerekçe backbone ablasyonu + aile uyumu olmalı (plan §1) |

---

## 3. İlgili çalışmalar — iskelet

**3.1 Teori.** Marlatt'ın nüks önleme modeli (`larimer_marlatt_relapse`, `hendershot2011relapse`)
→ dinamik model (`witkiewitz2004relapse`, `witkiewitz2007modeling`) → uyarı işaretleri ve AWARE
(`miller2000simple`: 28 madde, α .92–.93; `kelly2011predicting`: gençlerde 1/3/6 ay) →
prospektif yordayıcılar (`miller1996predicts`: baş etme eksikliği en güçlü). **Uyarı:** Marlatt'ın
tetikleyici taksonomisinin güvenirliği değişken, yordama gücü düşük (`lowman1996rrep`).
Abstinence violation effect: `curry1987abstinence`. Kumar farklı: para ve kazanma düşüncesi
(`hodgins2004retrospective`). MI süreci: sustain talk kötü sonucu yordar, change talk yordamaz
(`magill2014technical`; `moyers2009from`).

**3.2 Metinden nüks.** `kornfield2017what` · `tamersoy2015characterizing` · `tamersoy2017analysis`
· `murnane2014unraveling` · `maclean2015forum77` (Transtheoretical Model evreleri) ·
`kramer2024analysis` (r/stopdrinking; craving tetikleyicileri: can sıkıntısı, stres, havalimanı) ·
`curtis2023aibased` (tedavi öncesi sosyal medya dili, 90 günde bırakma, AUC 0.81) ·
`agurto2025speak` (konuşma sesi) · `yang2019opioid`.

**3.3 LLM ile evre sınıflandırma.** `yang2024identifying` (Recovery ↔ Relapse karışıklığı) ·
`ekanayake2026reasoning` (zero-shot GPT-5 denetimli modelleri geçti) · `yu2026language`
(gelecekteki evre geçişi; görev «çok zor»).

**3.4 EMA ve sensör — karşıtlık.** `wyant2024machine` (N=151; haftalık/günlük/saatlik AUC
0.89/0.90/0.93; geçmiş kullanım ve öz-yeterlik her ufukta, craving yalnız saatlikte) ·
`wyant2026forecasting` (2 hafta önceden, dezavantajlı gruplarda daha kötü) · `chih2014predictive`
· `epstein2020prediction` · `shiffman1996first` · `nahumshani2017justintime`. **Konumlandırma:**
AUC'ler yüksek ama zahmetli öz-bildirim istiyor; bizim girdimiz zaten var olan konuşma.

**3.5 Destek chatbot'ları.** `prochaska2021therapeutic` · `prochaska2021randomized` ·
`bricker2024conversational` · `wang2025chatthero`. Hiçbiri risk değerlendirmesi yapmıyor.

**3.6 Türkiye bağlamı.** PAAÖ — Türkçe PACS (Evren 2008, ◌ §8) · `flannery1999pacs` (özgün PACS) ·
`ogel2012bapi` (BAPİ: craving ve motivasyon alt ölçekleri) · `evren2011relationship` (AMATEM,
102 erkek, 12 ay; craving ve yenilik arayışı nüksle ilişkili) · `evren2011validation` ·
`yilmaz2014remission`. **Türkçe AWARE ve Türkçe öz-yeterlik ölçeği bulunamadı.**

---

## 4. Yöntem literatürü

**4.1 Decision model / sınıflandırma başı / zero-shot**
- Unsloth FastDecisionModel dokümanı (`unsloth`; hakemli makale yok). Clef: Cloudflare blogu ve
  model kartı (◌ §8): donmuş Qwen backbone, rank-256 LoRA, label-smoothed CE + Brier kaybı.
- `deusser2026evaluating` (preprint): Jev, Qwen3.8-27B ve **Gemma-4-E4B** zero-shot, 37 veri seti,
  ECE 15 bin; havuzlanmış ECE Jev 0.028 · Qwen 0.063 · Gemma 0.208. Türkçe test edilmemiş.
- `song2026understanding` (preprint): seçenek sırası karıştırılınca Jev'in doğruluğu az değişiyor
  ama hata kümesi ~%27–28 büyüyor ⇒ seçim yanlılığı tamamen kalkmıyor. `roitman2026hitchhikers`:
  System 1 modelleri derlemesi.
- Fine-tune > zero-shot: `xu2024mentalllm` · `yang2023towards` · `chen2025benchmarking` ·
  `bucher2024finetuned`. LLM üstünde sınıflandırma başı: `li2023label` ·
  `yousefiramandi2025finetuning`.

**4.2 Kalibrasyon**
- ECE tuzakları: `nixon2019measuring` (bin seçimi keyfi; classwise ve adaptive önerir) ·
  `chidambaram2024flawed` (logit smoothing).
- Klinik: `vancalster2019calibration` («Aşil topuğu») · `vancalster2016calibration` (küçük
  doğrulama setinde esnek kalibrasyon eğrisi güvenilmez) · `riley2021minimum` (doğrulama için
  minimum örneklem) · `vickers2006decision` (decision-curve analizi).

**4.3 Sentetik veri, artefakt, LLM etiketleyici**
- `yu2023large` (AttrPrompt): düz sınıf koşullu prompt çeşitliliği azaltır; özellik koşullu yardımcı.
- `li2023synthetic`: görev ne kadar öznelse sentetik ↔ gerçek farkı o kadar büyük.
- `proebsting2024hypothesisonly`: LLM ile üretilen NLI verisinde kısmi girdiyle %86–96 isabet ⇒
  **etikete koşullu üretim artefakt bırakır** (plan §4 kapıları buradan).
- `kaushik2019learning` (counterfactually augmented data) — kontrast çiftleri.
- `ghanadian2024socially` (intihar düşüncesi için sentetik veri) · `tang2023does` (klinik metin).
- Uzman uyumu: `holley2025evaluating` — **en yakın emsal**: 125 sentetik kayıt, 4 düzeyli intihar
  riski, 5 klinisyen; tam uyum %65.6, müdahale et/etme κ = 0.84. `cardamone2025classifying`:
  LLM ↔ klinisyen κ = 0.62.
- Zaten bib'de: `gilardi2023chatgpt`, `tornberg2023chatgpt4`, `shumailov2024collapse`,
  `kapoor2023leakage`, `liu2022distinct`.

**4.4 Dil karışması, Türkçe, alan uyarlaması**
- `marchisio2024understanding`: Language Confusion Benchmark Türkçe içeriyor (LPR/WPR/LCPR);
  Qwen ve Gemma test edilmemiş. `zhang2025language`: Qwen3 ve Gemma3'te karışmayı azaltan bir yöntem.
- `toraman2026turkbench` · `er2025cetvel` (Cetvel'de Gemma yok).
- `gururangan2020dont` (DAPT/TAPT) — BıRAG ince ayarlı backbone fikrinin dayanağı.
  `kumar2022finetuning`: fine-tuning dağılım dışı başarımı bozabilir — karşı argüman.

---

## 5. Deneyler — literatürden gelenler

Plan §6'daki D1–D6'nın dayanakları:

| Deney | Dayanak |
|---|---|
| D1 backbone | `deusser2026evaluating` (Gemma zero-shot ECE) · `gururangan2020dont` (BıRAG-E4B kolu v0.2'de) |
| D2 TF-IDF baseline = sızıntı testi | `proebsting2024hypothesisonly` · `kornfield2017what` (LIWC tarzı dil özellikleri) · `yu2026language` |
| D3 kalibrasyon | `nixon2019measuring` · `vancalster2019calibration` · `martinezmontas2026integrating` (nadiren raporlanıyor) |
| D4 etiket uyumu | `holley2025evaluating` · `cardamone2025classifying` |
| D5 alt grup | `wyant2026forecasting` (dezavantajlı gruplarda kötüleşme) · `sap2019risk` (register yanlılığı) |
| D6 öğrenme eğrisi + monotonluk | `kaushik2019learning` · Joshi & He 2022 (◌ §8) |

**v0.2'ye kalanlar ve dayanakları:** kontrast çiftleriyle eğitim (`kaushik2019learning`) · geçmiş
uzunluğu eğrisi · decision-curve (`vickers2006decision`) · sustain talk korelasyonu
(`magill2014technical`) · seçenek sırası testi (`song2026understanding`) · BERTurk baseline
(`yu2026language`) · ikinci LLM ve PACS/AWARE doldurma (`flannery1999pacs`, `miller2000simple`).

---

## 6. Raporlama yükümlülükleri

Kılavuzlar: TRIPOD+AI (`collins2024tripodai`) · TRIPOD-LLM (`gallifant2025tripodllm`) ·
PROBAST+AI (`moons2025probastai`) · DECIDE-AI (`vasey2022decideai`) · SPIRIT-AI
(`cruzrivera2020spiritai`) · CONSORT-AI (`liu2020consortai`) · dokümantasyon: `gebru2021datasheets`,
`mitchell2019model`, `pushkarna2022data`. CLAIM (`tejani2024checklist`) yalnız görüntüleme için;
yalnız terimleri ödünç alınır.

**Makalede beyan edilecekler**

1. Sentetik veri, gerçek sonuç yok; etiketi üreten modellerin adı, sürümü, prompt'ları (TRIPOD-LLM 5a, 6a, 6c, **8c**).
2. «Nüks riski» rubrikle tanımlı bir yapı; **zaman ufku yok**, kesitsel kestirim — sorularda ve konuşmalarda gün sayısı bilinçli olarak yazılmadı (TRIPOD+AI 8a; plan §2).
3. Etiketleyicilerin nitelikleri (şu an **klinisyen değil**, rubrikle eğitilmiş ekip içi kişiler — plan §5b), demografisi, yönergesi, körleme, değerlendiriciler arası uyum (TRIPOD+AI 8b–c; TRIPOD-LLM 7d, 8b). Uzman yerine **Claude'un yaptığı inceleme işleri** (rubrik incelemesi, sınır vakaları, uyuşmazlık ve hata analizi; etiketleme değil — plan §5a), model sürümü ve prompt'larıyla (TRIPOD-LLM 6a, 6c, 8c).
4. Örneklem gerekçesi ve getirdiği belirsizlik (TRIPOD+AI 10; `riley2021minimum`).
5. Kalibrasyon ölçüleri ve grafikleri, decision-curve, eşiklerin nasıl belirlendiği (TRIPOD+AI 12e, 15).
6. CI'lı alt grup performansı; küçük grupta yetersizlik beyanı (TRIPOD+AI 14, 23a).
7. Kullanım amacı, kullanıcılar, insan gözetimi düzeyi, skorun kullanıcıya gösterilmediği (TRIPOD+AI 3b; TRIPOD-LLM 19d).
8. Etik kurul adı, karar tarihi ve sayısı (TRIPOD+AI 17; TR Dizin şartı).
9. Finansman, çıkar çatışması, protokol, kayıt, veri ve kod paylaşımı; hasta/kamu katılımı yoksa beyanı (TRIPOD+AI 18–19).
10. PROBAST+AI öz-değerlendirmesi (sentetik katılımcı ⇒ «applicability» boyutunda yüksek kaygı beklenir) ve Data Card.

---

## 7. Etik, düzenleme ve ileri çalışma

**Etik**
- Damgalama: `kelly2010does` (etiketin ifadesi klinisyen yargısını değiştiriyor) ·
  `wang2025stigmatizing` (14 LLM, 840 cevabın %35.4'ünde damgalayıcı dil; prompt ile %6.3) ·
  `moore2025expressing` · `walsh2020stigma`.
- Automation bias: `goddard2012automation` (bilgi olarak sunmak ve güven göstermek azaltıyor) ·
  `lyell2016automation`.
- Risk modeli uygulama çerçevesi: `yarborough2022stakeholderinformed` (opt-out, eyleme dönük
  eşikler, sürekli denetim) · `mckernan2018protecting`.
- Vekil etiket yanlılığı: `obermeyer2019dissecting` · sentetik sağlık verisinin riskleri: `chen2021synthetic`.
- Uygulama mahremiyeti: `huckvale2019assessment` (sigara bırakma ve depresyon uygulamalarında 36
  uygulamanın 33'ü veriyi üçüncü taraflara gönderiyor).

**Düzenleme** (hepsi ◌ ya da kısmi; §8)
- KVKK m.6 — 7499 sayılı kanunla değişti; yeni metin **doğrulanamadı**.
- EU AI Act m.6(1), 6(3) ve Ek III — **kaba okuma, hukuki görüş değil:** sistem dahili kalır ve
  tıbbi iddia taşımazsa muhtemelen yüksek riskli değil; kriz triyajında kullanılırsa (Ek III 5(d))
  ya da «nüks tahmin eder» diye sunulursa yüksek riskli sınıfa veya MDR IIa'ya girebilir.
- Etik kurul: sentetik veri + ekip içi etiketleme muhtemelen kurul gerektirmez — üniversiteye
  sorulup cevap beyan edilir. Gerçek kullanıcı verisi ya da prospektif çalışma kesinlikle gerektirir
  (kurul adı, karar tarihi ve sayısı; TR Dizin şartı).

**Prospektif doğrulama**
- `wyant2024machine` (EMA tasarım şablonu) · `falsstewart2000timeline` (TLFB) ·
  `bharat2023agreement` (öz-bildirim ↔ biyolojik test uyumu; önceden bildirilen test uyumu
  artırıyor) · `maisto2016construct` (139 çalışmada tutarsız nüks tanımı ⇒ önceden sabitle) ·
  `riley2021minimum` (örneklem).
- 30/90 günlük ufukları **hiçbir kaynak reçete etmiyor**; tasarım kararı.

---

## 8. Bib'e girmeyenler

Tanımlayıcısı (DOI/PMID/arXiv) olmadığı ya da birincil metni açılamadığı için **kaynakçaya
girmedi**. Kullanmadan önce künye tamamlanmalı.

| Kaynak | Durum | Kullanıldığı yer |
|---|---|---|
| Evren, Flannery, Çelik 2008, *Bağımlılık Dergisi* 9:128–34 — Türkçe PACS (PAAÖ) | ◌ PDF çözülemedi; ikincil atıflar | rubrik, craving |
| Türkçe SOCRATES (Evren ve ark. 2008) | ◌ | evre |
| Joshi & He, ACL 2022 · Gardner ve ark., Findings EMNLP 2020 · Gururangan ve ark., NAACL 2018 | künye tamamlanacak | D5, D6 |
| Guo ve ark., ICML 2017 · Desai & Durrett, EMNLP 2020 · Ovadia ve ark., NeurIPS 2019 · Kumar, Liang & Ma, NeurIPS 2019 | künye tamamlanacak | D3 |
| Guo Y. ve ark., Findings NAACL 2024 · Edwards & Camacho-Collados, LREC-COLING 2024 · TurkishMMLU (Findings EMNLP 2024) · MentalBERT (LREC 2022) · Pruksachatkun ve ark., ACL 2020 | künye tamamlanacak | §4 |
| Cloudflare «Introducing Clef» blogu ve `cloudflare/clef` model kartı | resmî sayfa; hakemsiz | §4.1 |
| KVKK 7499 değişikliği · KVKK yapay zekâ tavsiyeleri (2021) · Kişisel Sağlık Verileri Yönetmeliği | ◌ sayfalar açılamadı | §7 |
| EU AI Act Komisyon taslak kılavuzu (2026) · Digital Omnibus (2026/1744) · MDCG 2019-11 | ◐ ikincil | §7 |
| WHO 2021, *Ethics and governance of AI for health* | ◐ | §7 |
| Moore 2025'in «alkol bağımlılığına daha damgalayıcı» bulgusu | ◌ yalnız basın | §7 — atıf yapılmaz |
| Duty to warn (2023–2025 hakemli kaynak) | bulunamadı | — |
