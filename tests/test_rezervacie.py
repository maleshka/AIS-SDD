# SDD: generované z specification 0.4.0 · contract API-Rezervacie 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Acceptance testy pre spec/stories/features/US-005.feature (SC-005-01 … SC-005-08), BR-019…BR-023, QR-007, QR-009.
TERAZ = 7. 12. 2026; miestnosti WZ-2.40 (6), WZ-1.12 (4), WZ-3.05 (10)."""

import uuid

STUDENT, STUDENT2, VYU = "t-student-1", "t-student-2", "t-vyucujuci-1"
DNES, ZAJTRA = "2026-12-07", "2026-12-08"


def rezervovat(api, token, miestnost="WZ-1.12", datum=ZAJTRA, od=10, do=12, osoby=4, kluc=None):
    return api.volaj("POST", "/api/v1/rezervacie", token,
                     json={"miestnostId": miestnost, "datum": datum, "od": od, "do": do, "pocetOsob": osoby},
                     hlavicky={"Idempotency-Key": kluc or f"kluc-{uuid.uuid4()}"})


def moje(api, token):
    return api.volaj("GET", "/api/v1/rezervacie", token).json()["polozky"]


def obsadene(api, miestnost="WZ-1.12", datum=ZAJTRA):
    return api.volaj("GET", f"/api/v1/miestnosti/{miestnost}/obsadenost?datum={datum}", STUDENT).json()["obsadeneHodiny"]


def test_SC_005_01_student_rezervuje_volnu_miestnost(api):
    assert [m["id"] for m in api.volaj("GET", "/api/v1/miestnosti", STUDENT).json()["polozky"]] == ["WZ-2.40", "WZ-1.12", "WZ-3.05"]
    r = rezervovat(api, STUDENT)
    assert r.status_code == 201 and r.json()["stav"] == "potvrdena"
    assert [x["id"] for x in moje(api, STUDENT)] == [r.json()["id"]]
    assert obsadene(api) == [10, 11]


def test_SC_005_02_obsadeny_cas_nemozno_rezervovat(api):
    rezervovat(api, STUDENT, od=10, do=12)
    r = rezervovat(api, STUDENT2, od=11, do=13, osoby=2)
    assert r.status_code == 409 and r.json()["pravidlo"] == "BR-022"
    assert rezervovat(api, STUDENT2, od=12, do=13, osoby=2).status_code == 201


def test_SC_005_03_viac_osob_ako_kapacita(api):
    r = rezervovat(api, STUDENT, osoby=6)
    assert r.status_code == 422 and r.json()["pravidlo"] == "BR-021"
    assert rezervovat(api, STUDENT, osoby=0).json()["pravidlo"] == "BR-021"


def test_SC_005_04_mimo_casu_alebo_dlhsie_ako_tri_hodiny(api):
    for od, do in ((10, 14), (19, 21), (7, 9), (12, 12)):
        r = rezervovat(api, STUDENT, od=od, do=do)
        assert r.status_code == 422 and r.json()["pravidlo"] == "BR-019", (od, do)
    assert moje(api, STUDENT) == []


def test_SC_005_05_viac_ako_pat_dni_dopredu(api):
    r = rezervovat(api, STUDENT, datum="2026-12-14")
    assert r.status_code == 422 and r.json()["pravidlo"] == "BR-020"
    assert rezervovat(api, STUDENT, datum="2026-12-06").status_code == 422
    assert rezervovat(api, STUDENT, datum="2026-12-11").status_code == 201
    assert rezervovat(api, STUDENT, datum=DNES, od=15, do=16).status_code == 201


def test_SC_005_06_student_zrusi_svoju_rezervaciu(api):
    rid = rezervovat(api, STUDENT).json()["id"]
    assert api.volaj("DELETE", f"/api/v1/rezervacie/{rid}", STUDENT).status_code == 204
    assert moje(api, STUDENT) == [] and obsadene(api) == []


def test_SC_005_07_cudziu_rezervaciu_nemozno_zrusit(api):
    rid = rezervovat(api, STUDENT).json()["id"]
    r = api.volaj("DELETE", f"/api/v1/rezervacie/{rid}", STUDENT2)
    assert r.status_code == 404 and r.json()["pravidlo"] == "BR-023"
    assert [x["id"] for x in moje(api, STUDENT)] == [rid]
    assert moje(api, STUDENT2) == []


def test_SC_005_08_pri_nedostupnom_workzone_sa_rezervacia_nevytvori(api, workzone):
    workzone.nedostupny = True
    r = rezervovat(api, STUDENT)
    assert r.status_code == 503 and "Workzone" in r.json()["title"]
    workzone.nedostupny = False
    assert moje(api, STUDENT) == []


def test_Q_27_opakovana_rezervacia_s_rovnakym_klucom(api):
    a = rezervovat(api, STUDENT, kluc="kluc-rezervacie-1")
    b = rezervovat(api, STUDENT, kluc="kluc-rezervacie-1")
    assert a.status_code == b.status_code == 201 and a.json()["id"] == b.json()["id"]
    assert rezervovat(api, STUDENT, od=14, do=15, kluc="kluc-rezervacie-1").status_code == 409


def test_QR_007_rezervuje_iba_student_a_neznama_miestnost(api):
    assert api.volaj("GET", "/api/v1/rezervacie").status_code == 401
    assert rezervovat(api, VYU).status_code == 403
    assert rezervovat(api, STUDENT, miestnost="WZ-9.99").status_code == 404
