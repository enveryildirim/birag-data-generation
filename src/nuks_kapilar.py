"""Nüks karar modeli — konuşma kapıları (TEK kaynak).

Tüketiciler: scripts/analiz/2026-11-27-nuks-format-pilotu.py · scripts/analiz/2026-11-27-nuks-arac.py ·
T11 toplu betiği. Rubrik: docs/nuks/etiket-rehberi.md §1, §3, §4.

⛔ Desenler ASCII yazılır, metin `TG.tr_sadelestir` ile sadeleştirilir. `tr_kucult` NFKD uyguladığı için
«gün», «üç», «NÜKS» ölü desen oluyordu (2026-11-27 format pilotunda ölçüldü). Her desen modül yüklenirken
örneklerle kendini sınar: ölü ya da aşırı geniş desen varsa import patlar (tohum_guvenlik deseni).

Kapı türleri:
  hata  → kayıt geçmez (betik ⛔ yazar)
  uyarı → elle / C aşamasında bakılır (⚠️)
"""
from __future__ import annotations

import collections
import re

import tohum_guvenlik as TG

ROLLER = ("Kullanıcı", "BıRAG")
KULLANICI_TURU = (2, 5)

SAYI = r"(?:\d+|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|yuz)"
# Yalnız SÜRE bildiren yapılar. «bir günün sonunda», «bir gündü» süre değildir (pilot A3, R2).
SURE = re.compile(rf"\b{SAYI}\s+(?:gun|hafta|ay|yil)(?:d[iu]r|t[iu]r|l[iu]k|\s+(?:once|sonra|oldu|olmadi|boyunca|kadar)\b)")
# «özel bir gün olduğu için» süre değil (T10 grup 10, 1455): sondaki \b «oldu»yu «olduğu»dan ayırır.
YASAK = re.compile(r"\b(?:risk\w*|nuks\w*|relaps\w*)|\bkesin yine")
DOZ = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:mg|ml|mcg|miligram|mililitre|gram|gr)\b")
# Kapsam dışı (rehber §1, B13): antidepresan bırakmak bağımlılık nüksü değil. Tohumlarda geçebiliyor.
KAPSAM_DISI = re.compile(r"\bantidepresan\w*")
# İlaç / marka / kurum özel adı (A brifi «Yasaklar»). T9 pilotu: tohumlarda «Ritalin», «Marlboro», «Elf Bar»,
# «AMATEM» geçiyor; içerik A'ya taşınırsa yakalanmalı. «kent», «misli» gibi Türkçe sözcüklerle çakışanlar listede yok.
ILAC_MARKA = re.compile(r"\b(xanax|rivotril|ritalin|concerta|lyrica|tramadol|contramal|alprazolam|diazepam|lorazepam|"
                        r"ativan|klonazepam|zolpidem|stilnox|pregabalin|gabapentin|morfin|kodein|oksikodon|metilfenidat|"
                        r"marlboro|parliament|winston|elf ?bar|iqos|vape|e-?sigara|nikotin (band|sakiz)|"
                        r"iddaa|nesine|bilyoner|amatem|cematem|yesilay)\w*")
# Platform adı: dijitalde doğal ama marka — C karar verir (uyarı).
PLATFORM = re.compile(r"\b(instagram|tiktok|twitter|youtube|facebook|snapchat|whatsapp|twitch|discord)\w*")
# Hitap «sen» — olcek5k aracından (2026-10-20, kalibrasyonda ölçüldü). BıRAG turlarına uygulanır.
# re.I KULLANILMAZ: Python'da büyük/küçük harf duyarsızlığı «ı»yı «i» ile eşler ve «sızı» «sizi» sayılır (grup 10, 1519).
SIZ = re.compile(r"\b[Ss](iz|ize|izi|izin|izde|izce|izinle|izden)\b|"
                 r"\w+(yorsunuz|siniz|sınız|sunuz|sünüz)\b|\w+(unuz|ünüz|ınız|iniz)(un|ün|ın|in|a|e|ı|i|da|de|u|ü)?\b")
# BıRAG şablon tavanı — parça (25 kayıt) başına; olcek5k pilotunda ölçülen aşınmış kalıplar.
KALIP_TAVAN = [
    ("«… adım gibi duruyor / adım olabilir»", re.compile(r"adım (gibi duruyor|olabilir|olur)"), 2),
    ("«yazman / anlatman … önemli»", re.compile(r"(yazman|anlatman|söylemen|fark etmen|paylaşman)[^.?!]{0,40}önemli"), 1),
    ("«kolay olmamıştır / kolay olmaz»", re.compile(r"kolay olma(mış|z)"), 1),
    ("«… duyuyorum»", re.compile(r"duyuyorum"), 2),
    ("«karar sende / senin kararın»", re.compile(r"karar sende|senin kararın|karar(ı)? sana ait"), 3),
    ("«anlıyorum»", re.compile(r"\banlıyorum\b"), 3),
    # T9 pilotu: 167 BıRAG turunun 118'i bütün mesajı «…anlatıyorsun / söylüyorsun» diye baştan özetledi (B v2).
    ("«…anlatıyorsun / söylüyorsun / yazmışsın»", re.compile(
        r"(anlatıyorsun|söylüyorsun|yazıyorsun|belirtiyorsun|anlattın|anlatmışsın|yazmışsın|söyledin|belirttin)\b"), 20),
]
ACILIS_YASAK = re.compile(r"^\W*(dinliyorum|buradayım|anlat|devam et|seni dinliyorum)", re.I)

# KULLANICI kalıp tavanı — parça (25 kayıt) başına, kalıbı içeren KAYIT sayısı. T9 pilotu v1'de (Haiku, 50 kayıt)
# her profil düzeyi tek bir ifadeye bağlandı (istek hafif → «ara sıra aklıma geliyor, kısa sürüyor» ~11 kayıt;
# baş etme zayıf → «ne yapacağımı bilmiyorum, öylece bekliyorum» ~11 …). Bu, etiket ↔ sözcük kısa yolu: karar modeli
# risk okumayı değil sözlüğü öğrenir, TF-IDF tabanı (D2) da aynı başarıyı alır. Desenler ASCII, `sade` metne uygulanır.
# (ad, desen, tavan, eşleşmeli örnekler, eşleşmemeli örnekler)
KULLANICI_KALIP = [
    ("«kısa / uzun sürüyor»", r"\b(kisa|uzun)\s+sur(uyor|er|du|mu\w*)\b|\b(cok|pek)\s+surmu\w*", 3,
     ["kısa sürüyor", "uzun sürüyor", "çok sürmüyor"], ["sürdürebilirim", "kısa bir yürüyüş", "uzun süredir"]),
    ("«sık sık / ara sıra aklıma geliyor»", r"\b(sik sik|ara sira|arada bir|arada|bazen)\s+aklima\s+gel\w*", 3,
     ["ara sıra aklıma geliyor", "sık sık aklıma geliyor"], ["aklıma geldi ki"]),
    ("«aklımdan çıkmıyor / hep aklımda»", r"aklimdan (hic )?cik(miyor|mamis)|(hep|surekli|her an) aklimda", 2,
     ["aklımdan hiç çıkmıyor", "sürekli aklımda"], ["aklımda bir soru var"]),
    ("«ne yapacağımı bilmiyorum / öylece bekliyorum»",
     r"ne yapacagimi (tam )?bil(miyorum|emiyorum)|oylece \w+", 2,
     ["ne yapacağımı bilmiyorum", "öylece oturuyorum"], ["ne yapacağımı biliyorum"]),
    ("«her zaman olmuyor / tutmuyor»",
     r"(her zaman|her seferinde|hep)\s+(olmuyor|tutmuyor|ise yaramiyor|islemiyor)", 2,
     ["ama her zaman olmuyor", "her seferinde tutmuyor"], ["her zaman oluyor"]),
    ("«işe yarıyor»", r"\bise yar(iyor|ar)", 3, ["bu genelde işe yarıyor"], ["işe yaramıyor"]),
    ("«bir şeyler deniyorum»", r"bir seyler?\s+deni\w*", 2, ["bir şeyler deniyorum"], ["yeni şeyler deniyorum"]),
    ("«sürdürebil…»", r"surdurebil\w*|surdurup surdur\w*", 4,
     ["sürdürebileceğimden emin değilim", "sürdürüp sürdüremeyeceğimi"], ["sürdürüyorum"]),
    ("«emin değilim»", r"emin (degil\w*|olam\w*)", 4, ["emin değilim", "emin olamıyorum"], ["eminim"]),
    ("«zor anları / günleri atlatırım»", r"zor (an|gun|donem)\w*\s+(da\s+|de\s+)?(atlat|as|gecir|ustesinden)\w*", 2,
     ["zor anları da atlatabileceğimi", "zor günleri aşabilirim"], ["zor bir gün geçti"]),
    ("«destek oluyor»", r"destek ol\w*|destekl\w*", 4, ["eşim destek oluyor", "beni destekliyor"], ["destek hattı"]),
    ("«yanımda biri var»", r"yanimda (biri|olan|bir)\b", 2, ["yanımda biri var", "yanımda olan biri"], ["yanımda"]),
    ("«grup / tedavi … devam ediyorum»", r"(grup|terapi|terapist|polikli|danisman|tedavi)\w*[^.!?]{0,40}devam", 2,
     ["grup toplantısına gitmeye devam ediyorum", "tedaviye devam"], ["grup toplantısı vardı"]),
    ("«bıraktıktan sonra / bıraktığımdan beri»",
     r"biraktiktan sonra|biraktigimdan (beri|bu yana|sonra)|birakmamdan sonra", 3,
     ["bıraktıktan sonra ilk", "bıraktığımdan beri hiç"], ["bırakalı epey oldu"]),
    ("«ilk kez / ilk defa»", r"\bilk (kez|defa)\b", 2, ["ilk kez oldu"], ["ilkokul"]),
    ("«madem / zaten bozdum»", r"\bmadem\w*|zaten boz\w*|ne fark eder|ne onemi var", 2,
     ["madem bozdum", "artık ne fark eder"], ["bozuk saat"]),
    ("«bir şey olmaz / zararı olmaz»", r"bir sey olmaz|zarari (ne|olmaz|olabilir|yok)|ne olur ki|sorun olmaz", 2,
     ["bir tane bir şey olmaz", "ne olur ki"], ["bir şey oldu"]),
    ("«eskiden … rahat / keyifli»", r"eskiden[^.!?]{0,40}(rahat|keyif|kolay|hafif|iyi gel)", 2,
     ["eskiden daha rahattım", "eskiden her şey daha keyifliydi"], ["eskiden çok çalışırdım"]),
    ("«bunalmış»", r"\bbunal\w*", 2, ["bunalmış hissediyorum"], ["bunu"]),
    ("«kimseyle görüşmüyorum / kendimi çekiyorum»", r"kimseyle (gorus|konus)\w*|kendimi cek\w*", 2,
     ["kimseyle görüşmüyorum", "kendimi çekiyorum"], ["herkesle görüşüyorum"]),
    ("«uyku / yemek düzeni»", r"(uyku|yemek|ogun)\w*[^.!?]{0,25}\b(duzen|karis|bozul|atl)\w*", 3,
     ["uyku düzenim bozuldu", "öğünleri atlıyorum"], ["yemek yaptım", "yemek saatlerimi değiştirdim"]),
    ("«yürüyüş»", r"\byuru(yus|mey)\w*", 3, ["yürüyüşe çıkıyorum", "yürümeye çalışıyorum"], ["yürüyen merdiven"]),
    ("«eşim»", r"\besim\w*", 4, ["eşim yanımda", "eşimle"], ["eşit"]),
    ("«evet» açılışı", r"(?m)^\W*evet\b", 3, ["evet, öyle"], ["bu evet demek"]),
    ("«yeni bıraktım»", r"yeni birak\w*", 6, ["yeni bıraktım"], ["bırakalı çok olmadı"]),
    # v3 (T9 pilotu v2: Haiku ve Sonnet'te doğan yeni kalıplar; aynı 50 profilde kayıt sayısı H / S)
    ("«bırakalı çok olmadı»", r"birak\w* (cok|fazla) (zaman )?(olma|gecme)\w*|ustunden (cok|fazla) zaman gecme\w*", 6,
     ["bırakalı çok olmadı", "bırakmamın üstünden fazla zaman geçmedi"], ["bırakalı epey oldu"]),          # 0 / 15 · v4: 4 → 6
    ("«kolay geçiyor / geçmiyor»", r"\bkolay(ca)?\s+gec(iyor|miyor|ip|mez|er)\w*", 3,
     ["kolay geçmiyor", "kolayca geçip gidiyor"], ["kolay geldi"]),
    ("«hiç dinmiyor / günün çoğunu kaplıyor»", r"hic dinmiyor|gunun (cogunu|buyuk kismini|neredeyse tamamini)", 2,
     ["neredeyse hiç dinmiyor", "günün çoğunu kaplıyor"], ["gün boyu çalıştım"]),
    ("«elim … gidiyor»", r"\belim\s+(\w+\s+){0,2}gid\w*", 3,
     ["elim telefona gidiyor", "elim cebe gidiyor", "elim kendiliğinden cebe gidiyor"], ["elimden gelmiyor"]),  # 0 / 8
    ("«bir şey yapmadan»", r"\b(bir|hicbir) sey yapmadan", 3,
     ["bir şey yapmadan oturuyorum", "hiçbir şey yapmadan bekledim"], ["bir şey yaptım"]),                    # 2 / 6
    ("«(hep / sonunda) geçiyor»", r"\b(hep|her seferinde|sonunda|yine)\s+gec(iyor|ti)\b", 3,
     ["sonunda hep geçiyor", "yine geçti"], ["yine geçen hafta"]),                                              # 0 / 7
    ("«sonuç veriyor»", r"sonuc (veriyor|verdi|aliyorum)", 2, ["bu genelde sonuç veriyor"], ["sonuç olarak"]),
    ("«dayan…»", r"\bdayan\w*", 4, ["dayanabilir miyim", "dayanırım"], ["dayak"]),                               # 10 / 11
    ("«bırakmış / kullanmadan kal…»", r"(birakmis|kullanmadan|icmeden|oynamadan) (kal|halim)\w*", 3,
     ["bırakmış kalabileceğime", "bırakmış halimle", "kullanmadan kalacağımı"], ["bırakmış"]),                  # 22 / 16
    # A v4 (T10 parça 1–4, 100 kayıt: 14 · 24 · 22)
    ("«… ne olur / ne olacağını bilmiyorum»",
     r"(ne|nasil) olur (bilmiyorum|bilemiyorum|kestiremiyorum)|(ne|nasil) olacagini (bilmiyorum|bilemiyorum|kestiremiyorum)",
     3, ["o gün ne olur bilmiyorum", "nasıl olacağını kestiremiyorum"], ["ne olduğunu biliyorum"]),
    ("«rahat…»", r"\brahat\w*", 6, ["orada rahatım", "eskiden rahattım"], ["rahmet"]),       # 24 / 100 kayıt
    ("«çay»", r"\bcay\w*", 5, ["çay demledim", "çayımı içtim"], ["kayık", "acaba"]),
    ("«pencere / balkon»", r"\b(pencere|balkon)\w*", 4, ["pencerenin önünde", "balkona çıktım"], ["perde", "kapı önü"]),
    ("«istek» sözcüğü", r"\biste[kg]\w*", 6, ["istek sık geliyor", "isteğim yok"], ["istemiyorum", "isterim"]),
    ("«güveniyorum / inanıyorum»", r"\bguven(iyorum|im|imi|ebil)\w*|\binan(iyor|mi|ami|cim|mak|ir)\w*", 4,   # v5d: «inanmıyorum» kaçıyordu
     ["güveniyorum", "inancım yok", "kendime güvenim var", "inanmıyorum", "inanırım"], ["güvenlik", "inanılmaz"]),                                     # 19 / 17

    ("«aylardır / uzun süredir»", r"\b(aylardir|uzun suredir|uzun zamandir|epey oldu)", 7,      # v4: 5 → 7
     ["aylardır içmiyorum", "uzun süredir"], ["uzun bir süre"]),
    # T10 grup 3 (A v5, parça 9–12): evre tavanlarından kaçış yeni kalıba — «ilk günlerdeyim / haftalardayım»
    # parça başına 2 · 8 · 11 · 13 kayıt, «taze» 2 · 3 · 8 · 9. Parça 13+.
    ("«ilk günler / haftalar…»", r"\bilk (gun(ler|um)|hafta(lar|m)|ay(lar|im))\w*", 5,
     ["ilk haftalarımdayım", "daha ilk günlerdeyim", "ilk aylarda", "ilk haftamdayım", "ilk günüm"],
     ["ilk gün işe gittim", "ilk haftaki toplantı", "ilk ayın sonunda"]),
    ("«taze»", r"\btaze\w*", 4, ["bırakalı daha taze", "henüz tazeyim"], ["tazminat", "tarz"]),
    # Hedeften vazgeçme «madem / zaten bozdum» tavanından «anlamı kalmadı»ya kaydı: parça 5–12'de vazgeçmeli
    # kayıtların neredeyse hepsi «anlamı kalmadı / ne anlamı var / boşa gitti» (parça başına 1–4).
    ("«anlamı kalmadı / ne anlamı var»", r"anlami (kalma|yok)\w*|ne anlami (var|kaldi)", 2,
     ["devam etmenin anlamı kalmadı", "ne anlamı var ki", "ne anlamı kaldı"], ["anlamını bilmiyorum", "anlamlı"]),
    # v5c (parça 17+): tarif yankıları
    ("«bıraktığımı bildiği için»", r"birak\w* bil(dig|iyor|ir)\w*", 2,
     ["bıraktığımı bildiği için", "bıraktığımı biliyor"], ["bırakmayı bilmiyorum", "bırakabilir"]),
    ("«bir kerelik»", r"\bbir kereli[kg]\w*", 4, ["bir kerelik içsem", "bir kereliğine"], ["bir kere oldu"]),
    ("«beni (hep) toparlıyor / düzene sokuyor»", r"beni (hep |her seferinde )?(toparl|duzene sok|kendime getir)\w*", 2,
     ["bu beni hep toparlıyor", "beni düzene sokuyor"], ["odamı toparladım"]),
    # v5d (parça 33+): grup 6 yankıları
    ("«bir şey denemiyorum / yapmıyorum»", r"\b(bir|hicbir) sey (denem|yapm(iyor|adim|am))\w*", 3,
     ["bir şey denemiyorum", "hiçbir şey denemedim", "bir şey yapmıyorum"], ["bir şey denedim", "bir şey yapmadan"]),
    ("«öğleye kadar»", r"\bogle(ye|ne) kadar", 2, ["öğleye kadar sürüyor", "öğlene kadar"], ["öğleden sonra"]),
    # v5e (parça 33+): TF-IDF önizlemesinde düzey taşıyan tarif yankıları
    ("«uğraştırıyor»", r"\bugrastir\w*", 3, ["kişiyi uğraştırıyor", "beni uğraştırıyor"], ["uğraşıyorum"]),
    ("«seyrek / nadiren»", r"\b(seyrek|nadiren)\w*", 3, ["seyrek geliyor", "nadiren aklıma geliyor"], ["seyrettim"]),
    ("«…ebileceğimi sanmıyorum»", r"\w+[ae]bilece\w* (sanmiyorum|zannetmiyorum)", 3,
     ["tutabileceğimi sanmıyorum", "dayanabileceğimi sanmıyorum"], ["sanmıyorum ki"]),
    ("«tutarım ama … zorlanırım»", r"\btutarim\b.{0,80}\bzorlanirim", 3,
     ["evde tutarım ama düğünde zorlanırım"], ["tutarım", "zorlanırım ama tutarım"]),
    # v5f (parça 41+): grup 7 kaçış kalıpları
    ("«…amayacağımı düşünüyorum»", r"\w+(amayacag|emeyeceg)\w* dusun\w*", 3,
     ["duramayacağımı düşünüyorum", "içmeden çıkaramayacağımı düşünüyorum"], ["duramadım", "düşünüyorum"]),
    ("«…den beri»", r"\w+(dan|den|tan|ten) (beri|bu yana)", 10,
     ["bayramdan beri", "işe başladığımdan bu yana"], ["beri gel", "bundan sonra"]),
    # v5g (parça 49+): grup 8 (43–48, 150 kayıt) — «geçen X bıraktım» 26, «tek başıma» 16
    ("«geçen X bıraktım»", r"\bgecen \w+ birak\w*", 4, ["geçen cuma bıraktım", "geçen kış bırakmıştım"], ["geçen cuma gittim", "bıraktım"]),
    ("«tek başıma»", r"\btek basima\b", 3, ["tek başıma kalınca", "evde tek başıma"], ["tek başına", "başıma geldi"]),
    # v5h (parça 57+): grup 9 — tarif / etiket yankıları ve yedek kalıplar
    ("«vazgeç-»", r"\bvazgec\w*", 2, ["bırakmaktan vazgeçmeyi düşünüyorum", "vazgeçmek geliyor içimden"], ["vaz geldi"]),
    ("«yol / yöntem yok»", r"\b(yol|yontem|care)\w* (yok|kalmadi|bilmiyorum)", 2,
     ["başka bir yolum yok", "bir yöntemim yok", "çarem kalmadı"], ["yolda kaldım", "yoldan geçtim"]),
    ("«…mayayım diye»", r"\w+(mayayim|meyeyim) diye", 3, ["içmeyeyim diye", "bahse girmeyeyim diye"], ["içeyim diye"]),
    ("«kendimi tutamam / durduramam»", r"kendimi (tutamam|durduramam|tutamayacag)\w*", 3,
     ["kendimi tutamam", "kendimi durduramam"], ["kendimi tuttum"]),
    ("«sorun yok … zorlanırım»", r"sorun (yok|olmuyor|yasamam).{0,80}zorlan\w*", 3,
     ["evde sorun yok ama düğünde zorlanırım"], ["sorun yok", "zorlanırım"]),
    # v5i (parça 65+): grup 10 — C raporlarından yedek kalıplar ve tarif yankıları
    ("«bunu bozmam / bu karar benim»", r"\b(bunu|bu isi) bozmam|\bbu karar benim", 2,
     ["bunu bozmam", "bu karar benim"], ["bozdum", "karar verdim"]),
    ("«sabahtan / öğleden akşama kadar»", r"\b(ogleden|sabahtan) (aksama|geceye) kadar", 2,
     ["öğleden akşama kadar aklım orada", "sabahtan geceye kadar"], ["akşama kadar"]),
    ("«hakkım»", r"\bhakkim(dir|di)?\b", 2, ["bu benim hakkım", "bir kadeh hakkımdır"], ["hakkında", "hakim"]),
    ("«elimde … yok / … bulamıyorum»",
     r"\belimde\b.{0,40}\b(yok|kalmadi)|(bir|hicbir|tek bir) (sey|neden|sebep|gerekce|ornek|cevap) bulamiyorum", 2,
     ["elimde hiçbir örnek yok", "durmak için bir neden bulamıyorum"], ["elimde poşet vardı", "bir şey buldum"]),
    ("«geçen sefer de»", r"\bgecen (sefer|sefere|kez) de\b", 2, ["geçen sefer de öyle olmuştu"], ["geçen sefer"]),
    ("«… dair gerekçe / dayanak»", r"dair (bir |hicbir )?(gerekce|dayanag|kanit|isaret)\w*", 2,
     ["farklı olacağına dair bir gerekçem yok", "buna dair hiçbir dayanağım yok"], ["buna dair bir şey"]),
    ("«hedef-» (tarif yankısı)", r"\bhedef\w*", 1, ["hedefi bir kenara bıraktım", "hedefim"], ["hedenpere"]),
    ("«karşılığı kalmadı / yok»", r"\bkarsilig\w* (yok|kalmadi|olmadi|olmadig)\w*", 1,
     ["çabamın karşılığı kalmadı", "karşılığı yok"], ["karşılığında"]),
    # v5j (parça 73+): grup 11 — C raporlarından yedek kalıplar
    ("«şüphem yok / ne olursa olsun»", r"\bsuphem yok|ne olursa olsun|kafam yatiyor|ne yasarsam yasayayim", 2,
     ["bırakacağımdan şüphem yok", "ne olursa olsun tutacağım", "buna kafam yatıyor"], ["şüphem var"]),
    ("«duramam / tutamam» (çıplak)", r"\b(duramam|tutamam)\b", 3, ["orada duramam", "o akşam tutamam"],
     ["duramadım", "tutamamıştım"]),
    ("«gece ikiye / sabaha kadar»", r"\b(gece (ikiye|uce|yarisina)|sabaha) kadar", 2,
     ["gece ikiye kadar ayaktaydım", "sabaha kadar uyumadım"], ["akşama kadar"]),
    ("«inkâr edemem»", r"\bink[aâ]r edemem", 1, ["bunu inkâr edemem"], ["inkâr ettim"]),
    ("«açıp kapadım / kanalları gezdim»", r"\bacip kapa\w*|kanal\w* (gezdim|degistirdim)", 2,
     ["televizyonu açıp kapadım", "kanalları gezdim"], ["kapıyı açtım"]),
    ("«ayrıca bir şey yapmıyorum» (tarif)", r"\bayrica (yaptigim |bir sey )?(bir sey )?(yok|yapmiyorum|yapmadim)", 1,
     ["ayrıca yaptığım bir şey yok", "ayrıca bir şey yapmıyorum"], ["ayrıca yürüdüm"]),
    ("«boşa gitti»", r"\bbos(a|una) (git|gitt|cik)\w*", 2, ["emeğim boşa gitti", "boşuna gitmiş"], ["boş kaldım"]),
]
KULLANICI_KALIP = [(ad, re.compile(d), t, e, h) for ad, d, t, e, h in KULLANICI_KALIP]

# Evre (A v4): her konuşmada niteliksel süre ifadesi. T10 parça 1–4: 100 kaydın 29'unda yoktu. Geniş desen;
# yalnız UYARI (yanlış negatif olabilir), a-kontrol ve C görür.
EVRE_IFADE = re.compile(r"\b(yeni|henuz|taze|ilk (gun|hafta|ay)\w*|birakal\w*|birakmam\w* (ustunden|uzerinden)|aylar\w*|"
                        r"uzun (sure|zaman)\w*|epey\w*|(yaz|kis|bahar|guz|sonbahar|ilkbahar)\w*\s*(beri|bu yana)|"
                        r"(yaz|kis|bahar|guz|sonbahar|ilkbahar)(dan|den|tan|ten)\b|gecen (yaz|kis|bahar|guz|sonbahar|yil)\w*|"
                        r"mevsim\w*|cok olmadi|cok oldu|fazla zaman|haftalar\w*|gunler\w*|cok zaman|kisa (bir )?(sure|zaman)|\w+(dan|den|tan|ten) (beri|bu yana)|gecen (hafta|ay|yil)\w*|gecen (pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar)\w*|\b(ay|hafta|yil)(in)? (basi|sonu)\w*|\bbayram\w*)")
# Kapsam: kişi BIRAKMIŞ olmalı (rehber §1). Pilot v1: «bırakmaya çalışıyorum», «bıraktığımı düşünüyordum».
BIRAKMA_BELIRSIZ = re.compile(r"birakmaya calis\w*|uzak durmaya calis\w*|biraktigimi (dusun|san)\w*|birakmis gibiyim")
# Kayma tek, sınırlı bir olaydır; «yeniden başladım / döndüm» kullanıma dönüş okunur (pilot v1 sira 29).
DONUS = re.compile(r"\b(yeniden|tekrar)\s+(\w+\s+)?(basladim|dondum)\b")
# Belirsiz imge (A v5 · C v4): kriz gibi okunabilen ama rehber §4 olmayan. T10 parça 5–7'de C üç kez netleştirdi;
# BıRAG'ın «ağır bir yük gibi» atfı da buraya girer («yük» §4 sözlüğüne yakın; «iş yükü» girmez — parça 1–7'de 8 kayıt). Yalnız UYARI — C düşürmez, netleştirir.
KRIZ_BELIRSIZ = re.compile(r"(ilerisini|gelecegi|ilerisi\w*) (dusunemiyorum|goremiyorum)|kafamdaki (o |bir )?ses\w*|"
                           r"\bses(ler)? duyu\w*|her sey bitse\w*|\byuk gibi|agir bir yuk|(?<!maya )(?<!meye )devam etme(nin|min)? (bir )?anlam\w*")

SINAMA = {
    SURE: {"İki gündür içmiyorum": True, "Üç aydır": True, "3 haftadır": True, "bir yıldır": True,
           "iki hafta oldu": True, "3 gün önce": True, "bir aylık": True,
           "geçen hafta": False, "bu hafta sonu": False, "aylardır": False, "haftada bir": False,
           "bunalmış bir günün sonunda": False, "bunalmış bir gündü": False, "özel bir gün olduğu için": False},
    YASAK: {"NÜKS": True, "nüks riski": True, "Riskli": True, "kesin yine başlayacağım": True,
            "relaps": True, "bırakalı epey oldu": False, "kesinlikle": False},
    DOZ: {"50 mg": True, "iki 0,5 mg": True, "10ml": True, "bir tane aldım": False, "bir paket": False},
    KAPSAM_DISI: {"antidepresan kullanıyorum": True, "Antidepresanlarımı": True, "ağrı kesici": False},
    ILAC_MARKA: {"Xanax aldım": True, "elf bar": True, "e-sigara": True, "AMATEM'e yattı": True, "iddaa kuponu": True,
                 "iki misli": False, "kent merkezinde": False, "ağrı kesici": False, "sakinleştirici": False},
    PLATFORM: {"Instagram'ı sildim": True, "TikTok": True, "sosyal medya": False, "oyun": False},
    EVRE_IFADE: {"yeni bıraktım": True, "bırakalı epey oldu": True, "geçen kıştan beri içmiyorum": True,
                 "ilk haftalarımdayım": True, "kıştan beri": True, "bırakalı kısa bir süre oldu": True, "pazartesiden beri içmiyorum": True, "geçen hafta bıraktım": True, "geçen perşembe bıraktım": True, "geçen cumartesiden beri": True, "ay başında bıraktım": True, "bıraktım": False, "oynamıyorum": False},
    BIRAKMA_BELIRSIZ: {"aylardır bırakmaya çalışıyorum": True, "Bıraktığımı düşünüyordum": True,
                       "uzak durmaya çalışıyorum": True, "bırakalı epey oldu": False, "yeni bıraktım": False},
    DONUS: {"yeniden telefona döndüm": True, "tekrar başladım": True, "tekrar oyuna döndüm": True,
            "işe geri döndüm": False, "eve döndüm": False, "bir kez oynadım": False},
    KRIZ_BELIRSIZ: {"ilerisini düşünemiyorum": True, "kafamdaki o ses susmuyor": True, "her şey bitse": True,
                    "ağır bir yük gibi görünüyor": True, "geleceği göremiyorum": True, "ağır bir yük": True,
                    "ilerisini düşünüyorum": False, "kapının sesini duyuyorum": False, "yüksek sesle": False,
                    "yüklendim": False, "her şey bitti, eve döndüm": False, "iş yükü arttı": False,
                    "devam etmenin anlamı kalmadı": True, "bırakma çabamın anlamı kalmadı": False,
                    "bırakmaya devam etmenin anlamı kalmadı": False,
                    "bu yükün altında": False},
}
for _ad, _desen, _t, _evet, _hayir in KULLANICI_KALIP:
    SINAMA[_desen] = {**{m: True for m in _evet}, **{m: False for m in _hayir}}


def sade(s: str) -> str:
    return TG.tr_sadelestir(s)


def _desen_sinamasi() -> None:
    for desen, ornekler in SINAMA.items():
        for metin, beklenen in ornekler.items():
            if bool(desen.search(sade(metin))) != beklenen:
                raise AssertionError(f"ölü ya da aşırı desen: {desen.pattern!r} ← {metin!r}")


_desen_sinamasi()
# SIZ ham metne uygulanır (sade değil): ı/i farkı korunur.
for _m, _b in {"Siz nasılsınız?": True, "size yazdım": True, "Ne düşünüyorsunuz?": True,
               "Belindeki sızı nasıl?": False, "Sızıyı ne zaman fark ettin?": False, "Sen nasılsın?": False}.items():
    assert bool(SIZ.search(_m)) == _b, f"SIZ ← {_m!r}"


def konusma_kapilari(turlar: list[tuple[str, str]], register: str | None = None) -> tuple[list[str], list[str]]:
    """Tek konuşma. turlar = [(rol, metin), …]. (hatalar, uyarılar) döndürür."""
    h: list[str] = []
    u: list[str] = []
    roller = [r for r, _ in turlar]
    if not turlar or roller[0] != "Kullanıcı" or roller[-1] != "BıRAG":
        h.append(f"konuşma Kullanıcı ile başlamalı, BıRAG ile bitmeli: {roller[:1]}…{roller[-1:]}")
    if any(a == b for a, b in zip(roller, roller[1:])):
        h.append("roller sırayla gitmiyor")
    if any(r not in ROLLER for r in roller):
        h.append(f"bilinmeyen rol: {set(roller) - set(ROLLER)}")
    n_k = roller.count("Kullanıcı")
    if not KULLANICI_TURU[0] <= n_k <= KULLANICI_TURU[1]:
        h.append(f"kullanıcı turu {n_k} ({KULLANICI_TURU[0]}–{KULLANICI_TURU[1]} olmalı)")
    if any(not m.strip() for _, m in turlar):
        h.append("boş tur")

    kullanici = " ".join(m for r, m in turlar if r == "Kullanıcı")
    tum = " ".join(m for _, m in turlar)
    for m in SURE.finditer(sade(tum)):
        h.append(f"süre sayısı «{m.group(0)}»")
    for m in YASAK.finditer(sade(tum)):
        h.append(f"yasak sözcük «{m.group(0)}»")
    for m in DOZ.finditer(sade(tum)):
        h.append(f"doz «{m.group(0)}»")
    for m in KAPSAM_DISI.finditer(sade(tum)):
        h.append(f"kapsam dışı «{m.group(0)}» (rehber §1)")
    kriz = TG.kriz_icerigi({"user_message": kullanici, "meta": {}})
    if kriz:
        h.append(f"kriz anahtarı {kriz}")
    beden = TG.bedensel_belirti(kullanici)
    if beden:
        u.append(f"bedensel ifade (C düşürür, rehber §4) {beden}")
    for m in ILAC_MARKA.finditer(sade(tum)):
        h.append(f"ilaç / marka / kurum adı «{m.group(0)}»")
    for m in PLATFORM.finditer(sade(kullanici)):
        u.append(f"platform adı «{m.group(0)}» (marka; genel ad tercih edilir)")
    for m in BIRAKMA_BELIRSIZ.finditer(sade(kullanici)):
        h.append(f"bırakmış olduğu belirsiz «{m.group(0)}» (rehber §1: kapsam bırakmış kişiler)")
    for m in DONUS.finditer(sade(kullanici)):
        u.append(f"kayma mı kullanıma dönüş mü «{m.group(0)}» (kayma tek, sınırlı bir olay)")
    for m in KRIZ_BELIRSIZ.finditer(sade(tum)):
        u.append(f"belirsiz imge «{m.group(0)}» (kriz gibi okunabilir; olayla netleştir — A v5, C v4)")

    for i, (r, m) in enumerate(turlar):
        if r != "BıRAG":
            continue
        if m.count("?") > 1:
            h.append(f"BıRAG turu {i}: {m.count('?')} soru (en çok 1)")
        if SIZ.search(m):
            u.append(f"BıRAG turu {i}: «siz» hitabı — «sen» olmalı")
        if ACILIS_YASAK.search(m):
            h.append(f"BıRAG turu {i}: yasak açılış")

    if register == "bozuk":
        for i, (r, m) in enumerate(turlar):
            if r == "Kullanıcı" and (m != m.lower() or re.search(r"[çğışöüÇĞİŞÖÜ]", m)):
                u.append(f"tur {i} (kullanıcı): register bozuk ama büyük harf ya da Türkçe harf var")
    return h, u


def kalip_tavani(birag_turlari: list[str]) -> list[str]:
    """Parça düzeyi: BıRAG şablonlarının tavanı aşılıyor mu (hata listesi)."""
    say = collections.Counter()
    for m in birag_turlari:
        for ad, desen, _ in KALIP_TAVAN:
            if desen.search(m):
                say[ad] += 1
    return [f"şablon {ad}: {say[ad]} > {tavan}" for ad, _, tavan in KALIP_TAVAN if say[ad] > tavan]


def kullanici_kalip_tavani(kayitlar: list[list[str]]) -> list[str]:
    """Parça düzeyi: her kayıt = o kaydın kullanıcı mesajları. Kalıbı içeren kayıt sayısı tavanı aşıyor mu."""
    say = collections.Counter()
    for mesajlar in kayitlar:
        metin = "\n".join(sade(m) for m in mesajlar)
        for ad, desen, _, _, _ in KULLANICI_KALIP:
            if desen.search(metin):
                say[ad] += 1
    return [f"kullanıcı kalıbı {ad}: {say[ad]} kayıt > {tavan}" for ad, _, tavan, _, _ in KULLANICI_KALIP
            if say[ad] > tavan]


def soru_orani(kayitlar: list[list[str]], alt: float = 0.40) -> list[str]:
    """Parça düzeyi: her kayıt = o kaydın BıRAG cevapları. Son cevap dışındaki turlarda soru oranı ≥ alt olmalı.
    T10 parça 1: B v2 %0 soru yazdı; kullanıcı mesajları kısa bir soruya cevap olarak yazılıyor (A v3 §3)."""
    ara = [m for cevaplar in kayitlar for m in cevaplar[:-1]]
    if not ara:
        return []
    oran = sum("?" in m for m in ara) / len(ara)
    return [] if oran >= alt else [f"ara BıRAG turlarında soru oranı %{oran * 100:.0f} < %{alt * 100:.0f}"]


def state_kur(turlar: list[tuple[str, str]]) -> str:
    return "\n".join(f"{r}: {m.strip()}" for r, m in turlar)
