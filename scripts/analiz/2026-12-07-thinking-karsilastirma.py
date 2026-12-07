"""Koordinatör üzerinden sohbet modeli: thinking açık / kapalı karşılaştırması (8 mesaj).

    BIRAG_KEY=... uv run scripts/analiz/2026-12-07-thinking-karsilastirma.py reports/analiz/2026-12-07-thinking-karsilastirma.json
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
U = "https://yildirim-developer34--birag-koordinator-serve.us-east.modal.run/v1/chat/completions"
K = os.environ["BIRAG_KEY"]
M = ["Bugün çok kötü hissediyorum, yine içtim.",
     "Akşamları canım çok çekiyor, ne yapabilirim?",
     "Kumarı bitirmek istiyorum ama nereden başlayacağımı bilmiyorum.",
     "Üç haftadır sigara içmiyorum, kendimle gurur duyuyorum.",
     "Eşim sürekli içtiğimi söylüyor ama bence abartıyor.",
     "YEDAM'a nasıl başvururum?",
     "Bu hafta iki kez kupon yaptım, kendime çok kızgınım.",
     "Sınav stresi yüzünden geceleri telefondan kalkamıyorum."]
def sor(arg):
    i, m, th = arg
    g = {"model": "birag", "messages": [{"role": "user", "content": m}], "chat_template_kwargs": {"enable_thinking": th}}
    req = urllib.request.Request(U, data=json.dumps(g).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {K}"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=900) as r:
        j = json.loads(r.read())
    msg = j["choices"][0]["message"]
    return {"i": i, "mesaj": m, "thinking": th, "sn": round(time.time() - t0, 1), "cevap": msg.get("content", ""),
            "dusunme_kr": len(msg.get("reasoning_content") or ""), "tamamlama_token": (j.get("usage") or {}).get("completion_tokens")}
isler = [(i, m, th) for i, m in enumerate(M) for th in (False, True)]
with ThreadPoolExecutor(4) as ex:
    sonuc = sorted(ex.map(sor, isler), key=lambda r: (r["i"], r["thinking"]))
json.dump(sonuc, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for r in sonuc:
    print(f"\n[{r['i']}] thinking={'AÇIK ' if r['thinking'] else 'KAPALI'} {r['sn']} sn · düşünme {r['dusunme_kr']} kr · token {r['tamamlama_token']}\n  «{r['mesaj']}»\n  → {r['cevap']}")
