"""Nüks karar modeli servisi — sohbet mesajlarından `state` kurma ve kırpma (saf, torch / modal gerektirmez).

Biçim eğitim verisiyle AYNI olmalı: `src/nuks_kapilar.state_kur` → «Kullanıcı: …\\nBıRAG: …» (tests/test_nuks_durum.py
bunu sınar). Unsloth `predict` uzun girdiyi **sondan** ve sessizce keser (T1/T7); bu yüzden en ESKİ turlar burada atılır.
"""
from __future__ import annotations

import re
from typing import Callable

ROL = {"user": "Kullanıcı", "assistant": "BıRAG"}


def turlar_kur(messages: list[dict]) -> list[tuple[str, str]]:
    """OpenAI biçimli mesajlar → (rol, metin). system atlanır; boş mesaj atlanır; bilinmeyen rol hata."""
    turlar = []
    for m in messages:
        rol = m.get("role")
        if rol == "system":
            continue
        if rol not in ROL:
            raise ValueError(f"desteklenmeyen rol: {rol!r} (user / assistant / system)")
        icerik = m.get("content")
        if isinstance(icerik, list):  # OpenAI içerik parçaları
            icerik = " ".join(p.get("text", "") for p in icerik if isinstance(p, dict))
        icerik = (icerik or "").strip()
        if icerik:
            turlar.append((ROL[rol], icerik))
    if not any(r == "Kullanıcı" for r, _ in turlar):
        raise ValueError("en az bir kullanıcı mesajı gerekli")
    return turlar


def state_coz(state: str) -> list[tuple[str, str]]:
    """Hazır state metni → turlar. Mesaj içindeki satır sonu korunur (yalnız «Kullanıcı: » / «BıRAG: » başı böler)."""
    parcalar = re.split(r"\n(?=(?:Kullanıcı|BıRAG): )", state.strip())
    turlar = []
    for p in parcalar:
        rol, _, metin = p.partition(": ")
        if rol not in ROL.values() or not metin.strip():
            raise ValueError("state satırları «Kullanıcı: » ya da «BıRAG: » ile başlamalı")
        turlar.append((rol, metin.strip()))
    return turlar


def state_kur(turlar: list[tuple[str, str]]) -> str:
    return "\n".join(f"{r}: {m.strip()}" for r, m in turlar)


def kirp(turlar: list[tuple[str, str]], say: Callable[[str], int], butce: int) -> tuple[str, int]:
    """Token sayısı bütçeyi aşıyorsa en eski turları atar; tek tur kalırsa metninin BAŞINI kırpar.
    Dönüş: (state, atılan tur sayısı)."""
    turlar = list(turlar)
    atilan = 0
    while len(turlar) > 1 and say(state_kur(turlar)) > butce:
        turlar.pop(0)
        atilan += 1
    if say(state_kur(turlar)) > butce:  # tek, çok uzun tur: sondaki (en yeni) kısmı tut
        r, m = turlar[0]
        while len(m) > 1 and say(state_kur([(r, m)])) > butce:
            m = m[len(m) // 5 or 1:]
        turlar = [(r, "… " + m.lstrip())]
    return state_kur(turlar), atilan


def jsonable(x):
    """predict çıktısındaki numpy / torch sayılarını düz JSON'a çevirir."""
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, (bool, int, float, str)) or x is None:
        return x
    if hasattr(x, "item"):
        return x.item()
    return str(x)
