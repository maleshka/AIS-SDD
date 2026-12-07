# SDD: generované z specification 0.4.0 · contract API-Spravy 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Acceptance testy pre spec/stories/features/US-001.feature (SC-001-01 … SC-001-07), BR-008…BR-010, QR-007…QR-009.
Každá odpoveď sa zároveň kontroluje voči approved contractu API-Spravy (conftest)."""

import logging
import uuid

STUDENT, STUDENT2, VYU, VYU2, SO = "t-student-1", "t-student-2", "t-vyucujuci-1", "t-vyucujuci-2", "t-so-1"


def poslat(api, token, komu, text, kluc=None):
    return api.volaj("POST", f"/api/v1/konverzacie/{komu}/spravy", token, json={"text": text},
                     hlavicky={"Idempotency-Key": kluc or f"kluc-{uuid.uuid4()}"})


def spravy(api, token, s_kym):
    return api.volaj("GET", f"/api/v1/konverzacie/{s_kym}/spravy", token)


def test_SC_001_01_student_posle_spravu_vyucujucemu(api):
    r = poslat(api, STUDENT, "vyu-1", "Dobrý deň, kedy máte konzultácie?")
    assert r.status_code == 201
    assert r.json()["odosielatelId"] == "stu-1" and r.json()["prijemcaId"] == "vyu-1"
    assert [s["text"] for s in spravy(api, STUDENT, "vyu-1").json()["polozky"]] == ["Dobrý deň, kedy máte konzultácie?"]


def test_SC_001_02_prazdna_sprava_sa_neodosle(api):
    for text in ("", "   "):
        r = poslat(api, STUDENT, "vyu-1", text)
        assert r.status_code == 422
        assert r.json()["pravidlo"] == "BR-008" and "text" in r.json()["chybajuceUdaje"]
    assert spravy(api, STUDENT, "vyu-1").json()["polozky"] == []


def test_SC_001_03_vyucujuci_odpovie_studentovi(api):
    poslat(api, STUDENT, "vyu-1", "Otázka k zadaniu")
    assert poslat(api, VYU, "stu-1", "Odpoveď vyučujúceho").status_code == 201
    texty = [(s["odosielatelId"], s["text"]) for s in spravy(api, STUDENT, "vyu-1").json()["polozky"]]
    assert texty == [("stu-1", "Otázka k zadaniu"), ("vyu-1", "Odpoveď vyučujúceho")]


def test_SC_001_04_student_nemoze_pisat_inemu_studentovi(api):
    r = poslat(api, STUDENT, "stu-2", "Ahoj")
    assert r.status_code == 403 and r.json()["pravidlo"] == "BR-009"
    assert api.volaj("GET", "/api/v1/konverzacie", STUDENT2).json()["polozky"] == []


def test_BR_009_vyucujuci_nemoze_pisat_vyucujucemu_a_neznamy_ucastnik(api):
    assert poslat(api, VYU, "vyu-2", "Kolega").status_code == 403
    assert poslat(api, STUDENT, "neexistuje", "X").status_code == 404


def test_SC_001_05_opakovane_odoslanie_nevytvori_druhu_spravu(api):
    a = poslat(api, STUDENT, "vyu-1", "Raz", kluc="kluc-spravy-1")
    b = poslat(api, STUDENT, "vyu-1", "Raz", kluc="kluc-spravy-1")
    assert a.status_code == b.status_code == 201 and a.json()["id"] == b.json()["id"]
    assert len(spravy(api, STUDENT, "vyu-1").json()["polozky"]) == 1
    assert poslat(api, STUDENT, "vyu-1", "Iný text", kluc="kluc-spravy-1").status_code == 409


def test_SC_001_06_pri_nedostupnom_uis_sa_sprava_neodosle(api, uis):
    uis.nedostupny = True
    r = poslat(api, STUDENT, "vyu-1", "Správa")
    assert r.status_code == 503
    uis.nedostupny = False
    assert spravy(api, STUDENT, "vyu-1").json()["polozky"] == []


def test_SC_001_07_vyucujuci_nevidi_cudziu_konverzaciu(api):
    poslat(api, STUDENT, "vyu-1", "Súkromná otázka")
    assert api.volaj("GET", "/api/v1/konverzacie", VYU2).json()["polozky"] == []
    moje = api.volaj("GET", "/api/v1/konverzacie", VYU).json()["polozky"]
    assert [(k["ucastnikId"], k["pocetSprav"]) for k in moje] == [("stu-1", 1)]


def test_QR_007_bez_prihlasenia_a_bez_roly(api):
    assert api.volaj("GET", "/api/v1/konverzacie").status_code == 401
    assert api.volaj("GET", "/api/v1/konverzacie", SO).status_code == 403


def test_QR_008_text_spravy_nie_je_v_logu(api, caplog):
    with caplog.at_level(logging.DEBUG):
        poslat(api, STUDENT, "vyu-1", "TAJNY-OBSAH-SPRAVY")
    assert "TAJNY-OBSAH-SPRAVY" not in caplog.text
