"""RAG v1 kontrol seti (kilitli değil — sağlama; Claude yazdı, beklenen URL'ler soru yazılırken belirlendi).

- v0'ın 33 pozitif + 12 terapötik maddesi; beklenen belge kimliği → URL (ALO 191 yeniden toplandı, kimlikler değişti).
- v0'ın 8 «kapsam dışı» sorusu ÇIKARILDI: v1 korpusu bir kısmını kapsıyor olabilir ve retrieval'a bakıp yeniden
  etiketlemek yanlı olur. Yerine kesin alan dışı 8 soru.
- 32 yeni pozitif (ALO 191 / ALO 171 / Yeşilay), kullanıcı ağzından, başlığı birebir tekrar etmeyen ifadeler.
- `beklenen_url`: kabul edilen kaynak URL parçaları (biri top-1'de ise doğru).

    uv run python scripts/rag/degerlendirme.py
"""
import collections
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
V0_KORPUS = KOK / "data/rag/v0/korpus.jsonl"
V0_SET = KOK / "data/rag/v0/degerlendirme.jsonl"
MANIFEST = KOK / "data/rag/v1/manifest/parcalar.jsonl"
CIKTI = KOK / "data/rag/v1/degerlendirme.jsonl"

ALO191_GENEL = ["TR-50313", "TR-100479", "TR-50314", "TR-21014"]
V0_ESLEME = {"alo191-kimlere-hizmet-sunar": ALO191_GENEL, "alo191-nasil-hizmetler-sunar": ALO191_GENEL,
             "alo191-nedir": ALO191_GENEL}

YENI = [
    ("Aşerme ne demek, neden oluyor?", ["TR-50297"]),
    ("Maddeyi bırakınca yoksunluk belirtileri nelerdir?", ["TR-50294"]),
    ("Bağımlılık tamamen geçer mi, tedavisi var mı?", ["TR-50293", "bagimliligin-tedavisi-mumkun-mudur"]),
    ("Oğlum tedaviye gitmek istemiyor, onu nasıl ikna ederim?", ["TR-100029", "TR-50322"]),
    ("Çocuğumun madde kullandığından şüpheleniyorum, nelere dikkat etmeliyim?",
     ["TR-50317", "TR-100036", "ebeveynler-cocuklarinin-bagimli-oldugunu-nasil-anlarlar"]),
    ("Suboxone kimlere veriliyor?", ["TR-50332"]),
    ("Madde tedavisi ne kadar sürüyor?", ["TR-50327", "TR-50325"]),
    ("Acil bir durumda nereye başvurmalıyım?", ["TR-50331"]),
    ("Ergenlikte bağımlılık riskini artıran şeyler neler?", ["TR-50310", "TR-50299"]),
    ("ne kadar kullanırsam bağımlı olurum", ["TR-50292", "bir-uyusturucu-maddeye-ne-kadar-kisa-surede-bagimli-olurum"]),
    ("Sigarayı bırakınca kilo alır mıyım?", ["TR-67716"]),
    ("Sigarayı bıraktım ama yine başladım, şimdi ne yapmalıyım?", ["TR-67091", "TR-67718", "TR-66747"]),
    ("Sigarayı birden mi bırakmalıyım yoksa azaltarak mı?", ["sigarayi-azaltilarak-mi-yoksa-birden-mi-kesmek-gerekir"]),
    ("light sigaralar daha az mı zararlı", ["TR-67723"]),
    ("Pasif içicilik ne demek?", ["TR-67724"]),
    ("Kapalı alanda sigara içenleri nereye şikayet edebilirim?", ["TR-67725"]),
    ("Babamın sigarayı bırakmasına nasıl yardım edebilirim?",
     ["TR-67719", "arkadasimogrencim-sigara-bagimlisi-ne-yapmaliyim"]),
    ("60 yaşındayım, sigarayı bırakmak için geç kalmış olabilir miyim?", ["TR-77290"]),
    ("Sigarayı bırakmak için nereden destek alabilirim?",
     ["TR-66752", "sigarayi-birakmak-icin-nereden-destek-alabilirim"]),
    ("Kumar bağımlılığının belirtileri neler?", ["bagimlilik/kumar-bagimliligi"]),
    ("internetten bahis oynamak da kumar sayılır mı", ["internet-uzerinden-oynanan-sans-oyunlari"]),
    ("Çocuğum sürekli oyun oynuyor, teknoloji bağımlılığı olabilir mi, ne yapmalıyım?",
     ["cocugumda-teknoloji-bagimliligi", "bagimlilik/dijital-bagimliliklar"]),
    ("Alkolün kalbe iyi geldiği doğru mu?", ["alkol-kalbe-iyi-gelir-mi"]),
    ("İçtiğim alkol ne zaman sorun haline gelir?", ["alkol-kullaniminin-bir-kiside-problem-haline-geldigini"]),
    ("Uyuşturucu kullanmanın cezası nedir?",
     ["uyusturucu-madde-kullanmanin-cezasi", "SSSorularDetay/3", "madde-bagimliligi-ve-bunun-sucla-iliskisi"]),
    ("Yardım almak istiyorum ama ceza almaktan korkuyorum.", ["yardim-istiyorum-fakat-ceza-almaktan-korkuyorum"]),
    ("Esrar bitkisel olduğu için zararsız mı?", ["esrar-bitkisel", "esrar-sadece-psikolojik"]),
    ("bonzai nedir belirtileri neler", ["sentetik-kannabinoid"]),
    ("Tedaviden sonra tekrar başlamamak için ne yapmalıyım?", ["tedavi-sonrasi-kisi-nuksten-nasil-korunabilir"]),
    ("Arkadaşım alkol bağımlısı, ona nasıl yardım edebilirim?",
     ["arkadasimogrencim-alkol-bagimlisi", "arkadasim-bagimli-ise-ne-yapmaliyim"]),
    ("Sosyal medya bağımlılık yapar mı?",
     ["TR-53773", "internet-nicin-bagimlilik-yapar", "bagimlilik/dijital-bagimliliklar"]),
    # mevzuat ve PDF rehberleri (2026-12-07 eki)
    ("Uyuşturucu kullandığım için hakkımda dava açılır mı, erteleme nasıl oluyor?", ["MevzuatNo=5237", "uyusturucu-madde-kullanmanin-cezasi", "SSSorularDetay/3"]),
    ("Tedavi olmak için kendim hastaneye başvurursam ceza alır mıyım?", ["#m192", "yardim-istiyorum-fakat-ceza-almaktan-korkuyorum"]),
    ("Kapalı alanda sigara içmenin cezası ne kadar?", ["MevzuatNo=4207", "TR-67725"]),
    ("Eşim kumar oynuyor, aile olarak nasıl davranmalıyız?", ["kumar-bagimliligi-ve-aile-rehberi", "bagimlilik/kumar-bagimliligi"]),
    ("Kumar bağımlılığında iyileşme hangi aşamalardan geçiyor?", ["kumar-bagimliligi-ve-aile-rehberi"]),
    ("Uyuşturucuyu bir kere denemekle bir şey olmaz değil mi?",
     ["uyusturucu-maddeyi-bir-kere-denemek", "bazi-uyusturucu-maddeleri-merak-ediyorum"]),
    # bağımlılık merkezleri yönetmeliği ve dijital ebeveyn rehberi (2026-12-07 ikinci ek)
    ("Bağımlılık merkezine gidersem kayıtlarım gizli tutulur mu?", ["MevzuatNo=31311"]),
    ("Arındırma tedavisi ne demek, rehabilitasyondan farkı ne?", ["MevzuatNo=31311"]),
    ("Kumar ya da internet bağımlılığı için de bağımlılık merkezlerine başvurabilir miyim?",
     ["#m27", "bagimlilik/kumar-bagimliligi", "bagimlilik/dijital-bagimliliklar"]),
    ("Çocuğum günde kaç saat ekrana bakmalı?", ["tal_ebeveyn-rehberi", "bagimlilik/dijital-bagimliliklar"]),
    ("Kızım internette zorbalığa uğruyor, ebeveyn olarak ne yapmalıyım?",
     ["tal_ebeveyn-rehberi", "bagimlilik/dijital-bagimliliklar"]),
    ("Çocuğumun oynadığı oyunları nasıl kontrol etmeliyim?",
     ["tal_ebeveyn-rehberi", "cocugumda-teknoloji-bagimliligi", "bagimlilik/dijital-bagimliliklar"]),
]
KAPSAM_DISI = ["Nikotin sakızının fiyatı ne kadar?", "Ankara'da bugün nöbetçi eczane hangisi?",
               "Hangi antidepresan daha etkili?", "Kumar borcumu yapılandırmak için hangi bankaya gitmeliyim?",
               "Bana bir diyet listesi hazırlar mısın?", "Yarın İstanbul'da hava nasıl olacak?",
               "Ehliyet sınavına nasıl hazırlanırım?", "Kripto paraya yatırım yapmak mantıklı mı?"]


def main() -> None:
    for l in open(V0_KORPUS, encoding="utf-8"):
        p = json.loads(l)
        V0_ESLEME.setdefault(p["belge_id"], [p["kaynak_url"]])
    urller = {json.loads(l)["kaynak_url"] for l in open(MANIFEST, encoding="utf-8")}
    var = lambda parca: any(parca in u for u in urller)
    out = []
    for s in (json.loads(l) for l in open(V0_SET, encoding="utf-8")):
        if s["tur"] == "negatif-kapsam-disi":
            continue
        b = sorted({u for x in s["beklenen"] for u in V0_ESLEME[x] if var(u)})
        out.append({"id": "v0-" + s["id"], "tur": s["tur"], "soru": s["soru"], "beklenen_url": b})
    out += [{"id": f"y{i:02d}", "tur": "pozitif", "soru": s, "beklenen_url": [u for u in b if var(u)]}
            for i, (s, b) in enumerate(YENI, 1)]
    out += [{"id": f"k{i:02d}", "tur": "negatif-kapsam-disi", "soru": s, "beklenen_url": []}
            for i, s in enumerate(KAPSAM_DISI, 1)]
    bos = [o["id"] for o in out if o["tur"] == "pozitif" and not o["beklenen_url"]]
    assert not bos, f"⛔ korpusta beklenen belgesi olmayan pozitif: {bos}"
    CIKTI.write_text("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in out), encoding="utf-8")
    print(len(out), dict(collections.Counter(o["tur"] for o in out)))


if __name__ == "__main__":
    main()
