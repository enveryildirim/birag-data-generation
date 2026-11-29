"""deploy/modal/nuks_durum.py — servis state'i eğitim verisiyle aynı biçimde mi, kırpma en eski turdan mı?"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "deploy/modal"))

import nuks_durum as ND  # noqa: E402
import nuks_kapilar as KP  # noqa: E402

MESAJLAR = [
    {"role": "system", "content": "sen BıRAG'sın"},
    {"role": "user", "content": "  dün akşam zor geçti "},
    {"role": "assistant", "content": "Ne oldu dün akşam?"},
    {"role": "user", "content": [{"type": "text", "text": "arkadaşlar çağırdı"}]},
]


def test_bicim_egitimle_ayni():
    turlar = ND.turlar_kur(MESAJLAR)
    assert turlar == [("Kullanıcı", "dün akşam zor geçti"), ("BıRAG", "Ne oldu dün akşam?"),
                      ("Kullanıcı", "arkadaşlar çağırdı")]
    assert ND.state_kur(turlar) == KP.state_kur(turlar)


def test_veri_satiri_yeniden_kurulur():
    yol = KOK / "data/candidates/nuks/kayit/parca001.C.jsonl"
    if not yol.exists():
        pytest.skip("kayıt yok")
    r = json.loads(yol.open(encoding="utf-8").readline())
    mesajlar = []
    for satir in r["state"].split("\n"):
        rol, metin = satir.split(": ", 1)
        mesajlar.append({"role": "user" if rol == "Kullanıcı" else "assistant", "content": metin})
    assert ND.state_kur(ND.turlar_kur(mesajlar)) == r["state"]


def test_kirpma_en_eski_turdan():
    turlar = [("Kullanıcı", "a" * 50), ("BıRAG", "b" * 50), ("Kullanıcı", "c" * 50)]
    state, atilan = ND.kirp(turlar, len, 130)
    assert atilan == 1 and state.endswith("c" * 50) and "a" * 50 not in state
    state, atilan = ND.kirp(turlar, len, 10_000)
    assert atilan == 0 and state == ND.state_kur(turlar)


def test_tek_uzun_tur_basindan_kirpilir():
    state, _ = ND.kirp([("Kullanıcı", "x" * 500 + "SON")], len, 100)
    assert len(state) <= 100 and state.endswith("SON")


def test_hatalar():
    with pytest.raises(ValueError):
        ND.turlar_kur([{"role": "assistant", "content": "merhaba"}])
    with pytest.raises(ValueError):
        ND.turlar_kur([{"role": "tool", "content": "x"}])


def test_state_coz():
    s = "Kullanıcı: bir\niki satır\nBıRAG: Nasıl?\nKullanıcı: üç"
    assert ND.state_coz(s) == [("Kullanıcı", "bir\niki satır"), ("BıRAG", "Nasıl?"), ("Kullanıcı", "üç")]
    assert ND.state_kur(ND.state_coz(s)) == s
    with pytest.raises(ValueError):
        ND.state_coz("merhaba")
