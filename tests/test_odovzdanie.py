# SDD: generované z specification 0.4.0 · contract API-Odovzdanie 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Acceptance testy pre spec/stories/features/US-004.feature (SC-004-01 … SC-004-07), BR-014…BR-018, QR-007…QR-009.
Ukážkové miesta (nahrady.ukazkove_miesta): M1 PDF/ZIP 50 MB otvorené, M2 PDF/SQL/ZIP 20 MB otvorené, M3 PDF uzavreté."""

import base64
import logging
import uuid

STUDENT, STUDENT2, VYU = "t-student-1", "t-student-2", "t-vyucujuci-1"
M1, M2, M3 = (f"8a2d4b63-0000-4000-8000-00000000000{i}" for i in range(1, 4))


def odovzdat(api, token, miesto, nazov="riesenie.pdf", obsah=b"%PDF-1.7 obsah", kluc=None, poznamka=None):
    telo = {"nazovSuboru": nazov, "obsahBase64": base64.b64encode(obsah).decode()}
    if poznamka is not None:
        telo["poznamka"] = poznamka
    return api.volaj("POST", f"/api/v1/miesta-odovzdania/{miesto}/odovzdania", token, json=telo,
                     hlavicky={"Idempotency-Key": kluc or f"kluc-{uuid.uuid4()}"})


def detail(api, token, miesto):
    return api.volaj("GET", f"/api/v1/miesta-odovzdania/{miesto}", token)


def test_SC_004_01_student_odovzda_zadanie(api):
    r = odovzdat(api, STUDENT, M1, poznamka="odkaz na repozitár")
    assert r.status_code == 201
    o = r.json()
    assert o["verzia"] == 1 and o["aktualna"] is True and o["cisloPotvrdenia"]
    zoznam = api.volaj("GET", "/api/v1/miesta-odovzdania", STUDENT).json()["polozky"]
    m1 = next(m for m in zoznam if m["id"] == M1)
    assert m1["aktualneOdovzdanie"]["cisloPotvrdenia"] == o["cisloPotvrdenia"]


def test_BR_018_odovzdania_vidi_iba_autor(api):
    odovzdat(api, STUDENT, M1)
    assert detail(api, STUDENT2, M1).json()["verzie"] == []


def test_SC_004_02_nepovoleny_typ_suboru(api):
    r = odovzdat(api, STUDENT, M1, nazov="riesenie.docx")
    assert r.status_code == 422 and r.json()["pravidlo"] == "BR-015"
    assert "PDF, ZIP" in r.json()["detail"]
    assert odovzdat(api, STUDENT, M2, nazov="schema.sql").status_code == 201


def test_SC_004_03_prilis_velky_subor(api, uis):
    velky = b"x" * (20 * 1024 * 1024 + 1)
    r = odovzdat(api, STUDENT, M2, nazov="dump.zip", obsah=velky)
    assert r.status_code == 422 and r.json()["pravidlo"] == "BR-015"
    assert detail(api, STUDENT, M2).json()["verzie"] == []


def test_BR_015_subor_je_povinny(api):
    r = api.volaj("POST", f"/api/v1/miesta-odovzdania/{M1}/odovzdania", STUDENT, json={"nazovSuboru": "a.pdf"},
                  hlavicky={"Idempotency-Key": "kluc-bez-suboru"})
    assert r.status_code == 422 and "obsahBase64" in r.json()["chybajuceUdaje"]


def test_SC_004_04_po_termine_sa_neda_odovzdat(api):
    r = odovzdat(api, STUDENT, M3)
    assert r.status_code == 409 and r.json()["pravidlo"] == "BR-014"
    assert detail(api, STUDENT, M3).json()["otvorene"] is False


def test_SC_004_05_nova_verzia_nahradi_aktualnu(api):
    prva = odovzdat(api, STUDENT, M1, nazov="v1.pdf").json()
    druha = odovzdat(api, STUDENT, M1, nazov="v2.pdf").json()
    assert druha["verzia"] == 2 and druha["cisloPotvrdenia"] != prva["cisloPotvrdenia"]
    verzie = detail(api, STUDENT, M1).json()["verzie"]
    assert [(v["nazovSuboru"], v["aktualna"]) for v in verzie] == [("v2.pdf", True), ("v1.pdf", False)]


def test_SC_004_06_opakovane_odoslanie_nevytvori_dalsiu_verziu(api):
    a = odovzdat(api, STUDENT, M1, kluc="kluc-odovzdania-1")
    b = odovzdat(api, STUDENT, M1, kluc="kluc-odovzdania-1")
    assert a.json()["cisloPotvrdenia"] == b.json()["cisloPotvrdenia"]
    assert len(detail(api, STUDENT, M1).json()["verzie"]) == 1
    assert odovzdat(api, STUDENT, M1, nazov="ine.pdf", kluc="kluc-odovzdania-1").status_code == 409


def test_SC_004_07_pri_nedostupnom_uis_sa_nic_neodovzda(api, uis):
    uis.nedostupny = True
    assert odovzdat(api, STUDENT, M1).status_code == 503
    uis.nedostupny = False
    assert detail(api, STUDENT, M1).json()["verzie"] == []


def test_QR_007_odovzdava_iba_student(api):
    assert api.volaj("GET", "/api/v1/miesta-odovzdania").status_code == 401
    assert odovzdat(api, VYU, M1).status_code == 403
    assert detail(api, STUDENT, "8a2d4b63-0000-4000-8000-0000000000ff").status_code == 404


def test_QR_008_obsah_suboru_nie_je_v_logu(api, caplog):
    with caplog.at_level(logging.DEBUG):
        odovzdat(api, STUDENT, M1, obsah=b"TAJNY-OBSAH-SUBORU")
    assert "TAJNY-OBSAH-SUBORU" not in caplog.text
