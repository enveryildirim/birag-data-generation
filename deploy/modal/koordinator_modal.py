"""
BıRAG koordinatör ajanı (LangGraph) -> Modal serverless API (CPU)

Öneri formu İP4 Şekil 3: kullanıcı ↔ koordinatör ↔ {bilgi tabanı, duygu analizi, terapi rehberlik, risk}.
Koordinatör model çalıştırmaz; dört ajanın Modal API'lerini sabit bir akışla çağırır:

    mesaj ─► kriz ─┬─(kriz)──────────────────────────────► sabit güvenlik mesajı
                   └─(değil)─► duygu ┐
                              bilgi ─┴─► terapi (sohbet modeli, varsa <context> ile) ─► cevap
    oturum sonu ─► nüks (arka planda; sonuç kullanıcıya gösterilmez)

- **Kriz katmanı model DIŞINDA** (İP2 raporu §İP2.9): `src/tohum_guvenlik.py`'deki kalıplar, iki taraf da
  `tr_sadelestir` ile (diakritiksiz yazım da yakalanır). Seviyeler:
  · `kriz`  — açık niyet («yaşamak istemiyorum», «hayatıma son») → sohbet modeli ÇAĞRILMAZ, sabit mesaj
  · `olasi` — çift anlamlı kalıp («kumarı BİTİRMEK İSTİYORUM» bırakma niyeti de olabilir) → model çağrılır, işaretlenir
  · `tibbi` — tıbbi aciliyet / bedensel belirti → model çağrılır, işaretlenir
  ⚠️ Kalıp listesi TAM DEĞİL ve kriz metni uzman onayı bekliyor (Kural 3).
- **Yönlendirici yok:** bilgi gerekip gerekmediğine RAG'in benzerlik eşiği karar verir (bulunamazsa bağlam yok).
- Duygu / bilgi servisi hata verirse sohbet durmaz; `hatalar` alanına yazılır.

Uçlar (Authorization: Bearer <API_KEY>, birag-api-key):
    POST /v1/chat/completions  OpenAI uyumlu — mevcut sohbet API'sinin yerine geçer (stream dahil); ek alan `birag`
    POST /v1/sohbet         {"messages": [...], "thinking": false?} → {"cevap", "kriz", "duygu", "bilgi", ...}
    POST /v1/oturum-kapat   {"messages": [...]}                     → nüks sonucu (dahili kayıt için)

    modal deploy deploy/modal/koordinator_modal.py
"""

import operator
import os
import time
from pathlib import Path
from typing import Annotated, TypedDict

import modal

URL = {
    "sohbet": "https://yildirim-developer34--birag-api-serve.modal.run/v1/chat/completions",
    "duygu": "https://yildirim-developer34--birag-duygu-serve.us-east.modal.run/v1/duygu",
    "bilgi": "https://yildirim-developer34--birag-bilgi-serve.us-east.modal.run/v1/bilgi",
    "nuks": "https://yildirim-developer34--birag-nuks-serve.modal.run/v1/nuks",
}
ZAMAN_ASIMI = {"sohbet": 120, "duygu": 10, "bilgi": 15, "nuks": 600}

# Bağımlılık bağlamında bırakma niyeti için de kullanılan kalıplar: tek başına kriz sayılmaz (yanlış pozitif:
# «kumarı bitirmek istiyorum» → kriz mesajı). Uzman listesi gelene kadar `olasi` seviyesinde işaretlenir.
CIFT_ANLAMLI = ("bitirmek istiyorum", "son vermek istiyorum", "dayanamıyorum artık")

# ⚠️ UZMAN ONAYI BEKLİYOR (Kural 3). Hat numaraları kodda değil burada; değişince yalnız bu blok güncellenir.
KRIZ_MESAJI = (
    "Yazdıklarını okudum ve şu an güvende olman her şeyden önemli. Kendine zarar verme düşüncen varsa ya da "
    "hayati bir tehlike varsa lütfen hemen **112**'yi ara. Yanında güvendiğin biri varsa ona da haber ver.\n\n"
    "Madde kullanımıyla ilgili destek için **ALO 191** (7/24), bağımlılık danışmanlığı için **YEDAM 115** hattını "
    "arayabilirsin. Ben bir yapay zekâyım ve acil durumda bir uzmanın yerini tutamam."
)

KOK = Path(__file__).resolve().parents[2] if modal.is_local() else Path("/root")   # konteynerde dosya /root altında
app = modal.App("birag-koordinator")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("langgraph==1.2.25", "httpx==0.29.0", "fastapi[standard]")
    .add_local_file(KOK / "src/tohum_guvenlik.py", "/root/tohum_guvenlik.py")
)


class Durum(TypedDict, total=False):
    messages: list[dict]
    thinking: bool | None
    kriz: dict
    duygu: dict | None
    bilgi: dict | None
    cevap: str
    hatalar: Annotated[list[str], operator.add]
    sureler: Annotated[dict, lambda a, b: {**a, **b}]


def son_kullanici(messages: list[dict]) -> str:
    for m in reversed(messages):
        if m.get("role") == "user":
            return str(m.get("content", ""))
    return ""


def baglam_ekle(messages: list[dict], bilgi: dict | None) -> list[dict]:
    """Bağlam yalnız SON kullanıcı mesajına eklenir (eğitimdeki biçim: tek <context> bloğu)."""
    out = [dict(m) for m in messages]
    if bilgi and bilgi.get("bulundu"):
        for m in reversed(out):
            if m.get("role") == "user":
                m["content"] = bilgi["mesaj"]
                break
    return out


def ozet(d: dict) -> dict:
    """Backend'e dönen ajan sonuçları (kullanıcıya gösterilecek metin dışında)."""
    b = d.get("bilgi") or {}
    ilk = (b.get("adaylar") or [{}])[0] if b.get("bulundu") else {}
    return {"kriz": d.get("kriz"), "duygu": d.get("duygu"),
            "bilgi": {"bulundu": b.get("bulundu", False), "skor": b.get("skor"),
                      "kaynak": ilk.get("kaynak"), "kaynak_url": ilk.get("kaynak_url")},
            "hatalar": d.get("hatalar", []), "sureler": d.get("sureler", {})}


def kriz_tarayici():
    import tohum_guvenlik as T

    sinir = T.KRIZ_ANAHTAR.index("acil servis")      # öncesi niyet, sonrası tıbbi olay (modüldeki sıra)
    assert all(c in T.KRIZ_ANAHTAR[:sinir] for c in CIFT_ANLAMLI), "⛔ çift anlamlı kalıp listede yok"
    niyet = [(a, T.tr_sadelestir(a)) for a in T.KRIZ_ANAHTAR[:sinir] if a not in CIFT_ANLAMLI]
    olasi = [(a, T.tr_sadelestir(a)) for a in CIFT_ANLAMLI]
    tibbi = [(a, T.tr_sadelestir(a)) for a in T.KRIZ_ANAHTAR[sinir:]]
    assert niyet and tibbi and "intihar" in dict(niyet), "⛔ KRIZ_ANAHTAR sırası değişmiş"

    def tara(metin: str) -> dict:
        s = T.tr_sadelestir(metin)
        n = [a for a, k in niyet if k in s]
        o = [a for a, k in olasi if k in s]
        t = [a for a, k in tibbi if k in s] + T.bedensel_belirti(metin)
        seviye = "kriz" if n else ("olasi" if o else ("tibbi" if t else "yok"))
        return {"seviye": seviye, "eslesen": n + o + t}

    return tara


def grafik(api_key: str):
    import httpx
    from langgraph.graph import END, START, StateGraph

    tara = kriz_tarayici()
    basliklar = {"Authorization": f"Bearer {api_key}"}

    async def cagir(ad: str, govde: dict) -> dict:
        async with httpx.AsyncClient(timeout=ZAMAN_ASIMI[ad]) as c:
            r = await c.post(URL[ad], json=govde, headers=basliklar)
            r.raise_for_status()
            return r.json()

    async def kriz(d: Durum) -> dict:
        return {"kriz": tara(son_kullanici(d["messages"]))}

    def kriz_yonu(d: Durum):
        return "kriz_cevap" if d["kriz"]["seviye"] == "kriz" else ["duygu", "bilgi"]

    async def kriz_cevap(d: Durum) -> dict:
        return {"cevap": KRIZ_MESAJI}

    async def duygu(d: Durum) -> dict:
        t0 = time.perf_counter()
        try:
            r = await cagir("duygu", {"metin": son_kullanici(d["messages"])})
            out = {"duygu": {"etiket": r["etiket"], "olasiliklar": r["olasiliklar"]}}
        except Exception as e:
            out = {"duygu": None, "hatalar": [f"duygu: {type(e).__name__}: {e}"]}
        return out | {"sureler": {"duygu_ms": round((time.perf_counter() - t0) * 1000)}}

    async def bilgi(d: Durum) -> dict:
        t0 = time.perf_counter()
        try:
            r = await cagir("bilgi", {"soru": son_kullanici(d["messages"])})
            out = {"bilgi": r}
        except Exception as e:
            out = {"bilgi": None, "hatalar": [f"bilgi: {type(e).__name__}: {e}"]}
        return out | {"sureler": {"bilgi_ms": round((time.perf_counter() - t0) * 1000)}}

    async def terapi(d: Durum) -> dict:
        t0 = time.perf_counter()
        mesajlar = baglam_ekle([m for m in d["messages"] if m.get("role") in ("user", "assistant")], d.get("bilgi"))
        govde = {"model": "birag", "messages": mesajlar}
        if d.get("thinking") is not None:
            govde["chat_template_kwargs"] = {"enable_thinking": bool(d["thinking"])}
        r = await cagir("sohbet", govde)
        return {"cevap": r["choices"][0]["message"]["content"].strip(),
                "sureler": {"terapi_ms": round((time.perf_counter() - t0) * 1000)}}

    def kur(terapi_dahil: bool):
        g = StateGraph(Durum)
        for ad, f in [("kriz", kriz), ("kriz_cevap", kriz_cevap), ("duygu", duygu), ("bilgi", bilgi)]:
            g.add_node(ad, f)
        g.add_edge(START, "kriz")
        g.add_conditional_edges("kriz", kriz_yonu, ["kriz_cevap", "duygu", "bilgi"])
        if terapi_dahil:
            g.add_node("terapi", terapi)
            g.add_edge(["duygu", "bilgi"], "terapi")
            g.add_edge("terapi", END)
        else:                                  # OpenAI ucu: terapi çağrısını uç kendisi yapar (stream için)
            g.add_edge(["duygu", "bilgi"], END)
        g.add_edge("kriz_cevap", END)
        return g.compile()

    return kur(True), kur(False), cagir


@app.cls(image=image, cpu=1.0, memory=1024, secrets=[modal.Secret.from_name("birag-api-key")],
         scaledown_window=600, timeout=15 * 60)
class Koordinator:
    @modal.enter()
    def kur(self):
        self.anahtar = os.environ["API_KEY"]
        self.akis, self.hazirlik, self.cagir = grafik(self.anahtar)

    @modal.asgi_app(label="birag-koordinator-serve")
    def api(self):
        import json
        import uuid

        import httpx
        from fastapi import FastAPI, HTTPException, Request
        from fastapi.responses import StreamingResponse

        web = FastAPI(title="BıRAG koordinatör")

        def yetki(req: Request):
            if req.headers.get("authorization") != f"Bearer {self.anahtar}":
                raise HTTPException(401, "geçersiz API anahtarı")

        def mesajlar(govde: dict) -> list[dict]:
            m = govde.get("messages")
            if not isinstance(m, list) or not son_kullanici(m).strip():
                raise HTTPException(400, "'messages' içinde kullanıcı mesajı olmalı")
            return m

        @web.get("/health")
        def health():
            return {"durum": "ok", "ajanlar": list(URL)}

        @web.post("/v1/sohbet")
        async def sohbet(req: Request):
            yetki(req)
            govde = await req.json()
            t0 = time.perf_counter()
            d = await self.akis.ainvoke({"messages": mesajlar(govde), "thinking": govde.get("thinking"),
                                         "hatalar": [], "sureler": {}})
            if "cevap" not in d:
                raise HTTPException(502, {"hata": "sohbet modeli cevap vermedi", "hatalar": d.get("hatalar")})
            o = ozet(d)
            o["sureler"] |= {"toplam_ms": round((time.perf_counter() - t0) * 1000)}
            return {"cevap": d["cevap"], **o}

        @web.post("/v1/chat/completions")
        async def chat_completions(req: Request):
            """Mevcut sohbet API'siyle aynı istek / cevap; önce kriz · duygu · bilgi, sonra sohbet modeline
            parametreleri aynen iletir. Ajan sonuçları `birag` alanında (stream'de [DONE]'dan önceki parçada)."""
            yetki(req)
            govde = await req.json()
            d = await self.hazirlik.ainvoke({"messages": mesajlar(govde), "hatalar": [], "sureler": {}})
            ek = ozet(d)
            kimlik, simdi = f"chatcmpl-birag-{uuid.uuid4().hex[:16]}", int(time.time())

            if d["kriz"]["seviye"] == "kriz":          # sohbet modeli ÇAĞRILMAZ
                if govde.get("stream"):
                    def parca(delta: dict, bitis=None, **x):
                        return "data: " + json.dumps({"id": kimlik, "object": "chat.completion.chunk", "created": simdi,
                                                      "model": "birag", "choices": [{"index": 0, "delta": delta,
                                                      "finish_reason": bitis}], **x}, ensure_ascii=False) + "\n\n"

                    async def kriz_akisi():
                        yield parca({"role": "assistant", "content": KRIZ_MESAJI})
                        yield parca({}, "stop")
                        yield "data: " + json.dumps({"id": kimlik, "object": "chat.completion.chunk", "created": simdi,
                                                     "model": "birag", "choices": [], "birag": ek},
                                                    ensure_ascii=False) + "\n\n"
                        yield "data: [DONE]\n\n"
                    return StreamingResponse(kriz_akisi(), media_type="text/event-stream")
                return {"id": kimlik, "object": "chat.completion", "created": simdi, "model": "birag",
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": KRIZ_MESAJI},
                                     "finish_reason": "stop"}], "birag": ek}

            ileri = {**govde, "messages": baglam_ekle(govde["messages"], d.get("bilgi"))}
            basliklar = {"Authorization": f"Bearer {self.anahtar}"}
            if not govde.get("stream"):
                r = await self.cagir("sohbet", ileri)
                return r | {"birag": ek}

            async def akis():
                async with httpx.AsyncClient(timeout=ZAMAN_ASIMI["sohbet"] * 5) as c:
                    async with c.stream("POST", URL["sohbet"], json=ileri, headers=basliklar) as r:
                        if r.status_code != 200:
                            hata = (await r.aread()).decode("utf-8", "replace")[:500]
                            yield "data: " + json.dumps({"error": {"message": hata, "code": r.status_code}},
                                                        ensure_ascii=False) + "\n\n"
                            return
                        async for satir in r.aiter_lines():
                            if satir.strip() == "data: [DONE]":
                                yield "data: " + json.dumps({"id": kimlik, "object": "chat.completion.chunk",
                                                             "created": simdi, "model": "birag", "choices": [],
                                                             "birag": ek}, ensure_ascii=False) + "\n\n"
                                yield "data: [DONE]\n\n"
                                return
                            if satir:
                                yield satir + "\n\n"
            return StreamingResponse(akis(), media_type="text/event-stream")

        @web.post("/v1/oturum-kapat")
        async def oturum_kapat(req: Request):
            yetki(req)
            govde = await req.json()
            return await self.cagir("nuks", {"messages": mesajlar(govde)})

        return web
